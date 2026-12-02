"""Run or audit the versioned grounding experiment using Python's stdlib only."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import platform
import subprocess
import sys
import time
import urllib.request
from uuid import uuid4

from grounding import VERSION, PROMPTS, CONTRACT, load_cases, messages, score

ROOT = Path(__file__).resolve().parent
FILES = ("grounding.py", "grounding_cases.json", "eval_grounding.py", "requirements.txt")
SETTINGS = {"temperature": 0, "num_predict": 512, "num_ctx": 4096}


def now():
    return datetime.now(timezone.utc).isoformat()


def hash_file(path):
    # Git's Windows checkout may use CRLF. Audit logical source across platforms.
    source = Path(path).read_text(encoding="utf-8-sig")
    return hashlib.sha256(source.encode("utf-8")).hexdigest()


def git_info():
    def command(*args):
        try:
            return subprocess.check_output(
                ["git", *args], cwd=ROOT, text=True, stderr=subprocess.DEVNULL
            ).strip()
        except (OSError, subprocess.CalledProcessError):
            return None
    return {"head": command("rev-parse", "HEAD"), "status": command("status", "--porcelain")}


def atomic_save(path, data):
    temp = path.with_suffix(".tmp")
    with temp.open("w", encoding="utf-8", newline="\n") as f:
        json.dump(data, f, ensure_ascii=False, indent=2, allow_nan=False)
        f.write("\n")
        f.flush()
        os.fsync(f.fileno())
    os.replace(temp, path)


def schedule(cases, repeats):
    result = []
    for trial in range(1, repeats + 1):
        for i, case in enumerate(cases):
            order = ("basic", "grounded") if (trial + i) % 2 else ("grounded", "basic")
            for config in order:
                result.append({"trial": trial, "case_id": case["id"], "configuration": config})
    return result


def request_for(case, config, trial, model):
    return {
        "model": model, "messages": messages(case, config), "stream": False,
        "think": False, "format": "json", "keep_alive": "5m",
        "options": {**SETTINGS, "seed": 1700 + trial},
    }


def summarize(records):
    result = {}
    for config in PROMPTS:
        rows = [r for r in records if r["configuration"] == config]
        result[config] = {
            "recorded": len(rows),
            "invocation_errors": sum(r["status"] == "error" for r in rows),
            "output_errors": sum(bool((r.get("checks") or {}).get("error")) for r in rows),
            **{key: sum(bool((r.get("checks") or {}).get(key)) for r in rows)
               for key in ("schema", "policy_correct", "citation_ids_valid",
                           "quotes_verbatim", "support_coverage", "full_pass")},
        }
    return result


class OllamaAPI:
    def __init__(self, host, timeout):
        self.host = host.rstrip("/")
        self.timeout = timeout

    def __call__(self, path, payload=None):
        data = None if payload is None else json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(self.host + path, data=data,
                                     headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=self.timeout) as response:
            return json.load(response)


def model_identity(api, model):
    names = {model, model + ":latest"} if ":" not in model else {model}
    matches = [m for m in api("/api/tags")["models"] if m.get("name") in names]
    if len(matches) != 1 or not matches[0].get("digest"):
        raise ValueError("Requested model with digest not found; install it before running.")
    return matches[0]


def run_suite(path, api, model, repeats=3, transport="ollama_http", timeout=180):
    cases = load_cases()
    report = {
        "schema_version": 1, "protocol": VERSION, "transport": transport,
        "endpoint": getattr(api, "host", None),
        "created_at": now(), "finished_at": None, "status": "running",
        "model": model, "model_before": None, "model_after": None,
        "model_identity_stable": False, "ollama_version": None,
        "repeats": repeats, "cases": cases, "prompts": PROMPTS, "contract": CONTRACT,
        "generation_settings": SETTINGS, "request_timeout_seconds": timeout,
        "environment": {"python": sys.version, "platform": platform.platform(), "git": git_info()},
        "source_hash_policy": "UTF-8 text, BOM removed, universal newlines normalized to LF",
        "source_sha256": {p: hash_file(ROOT / p) for p in FILES},
        "schedule": schedule(cases, repeats), "records": [], "summary": {},
    }
    atomic_save(path, report)
    try:
        report["ollama_version"] = api("/api/version")
        report["model_before"] = model_identity(api, model)
        atomic_save(path, report)
        for item in report["schedule"]:
            case = next(c for c in cases if c["id"] == item["case_id"])
            request = request_for(case, item["configuration"], item["trial"], model)
            record = {**item, "started_at": now(), "finished_at": None,
                      "request": request, "status": "running", "response": None,
                      "checks": None, "error": None, "wall_seconds": None}
            report["records"].append(record)
            atomic_save(path, report)  # Save attempted call before sending it.
            print(f"Trial {item['trial']} | {item['case_id']} | {item['configuration']}", flush=True)
            started = time.perf_counter()
            try:
                response = api("/api/chat", request)
                record["response"] = response  # Preserve raw server fields, including timing.
                if response.get("model") not in {model, report["model_before"]["name"]}:
                    raise ValueError("Returned model name differs from requested model")
                raw = response["message"]["content"]
                if not isinstance(raw, str):
                    raise ValueError("Non-text model content")
                record["checks"] = score(case, raw, response.get("done"), response.get("done_reason"))
                record["status"] = "completed"
            except Exception as exc:
                record["status"] = "error"
                record["error"] = {"type": type(exc).__name__, "message": str(exc)}
            record["wall_seconds"] = time.perf_counter() - started
            record["finished_at"] = now()
            report["summary"] = summarize(report["records"])
            atomic_save(path, report)
            checks = record["checks"] or {}
            print(f"  full_pass={checks.get('full_pass', False)} error={record['error'] or checks.get('error')}", flush=True)
        report["model_after"] = model_identity(api, model)
        report["model_identity_stable"] = report["model_before"]["digest"] == report["model_after"]["digest"]
        report["status"] = "complete" if report["model_identity_stable"] else "invalid_model_change"
    except KeyboardInterrupt:
        report["status"] = "interrupted"
    except Exception as exc:
        report["status"] = "setup_or_finalization_error"
        report["error"] = {"type": type(exc).__name__, "message": str(exc)}
    finally:
        report["finished_at"] = now()
        report["summary"] = summarize(report["records"])
        atomic_save(path, report)
    return report


def audit_report(path):
    report = json.loads(Path(path).read_text(encoding="utf-8-sig"))
    if report["schema_version"] != 1 or report["protocol"] != VERSION:
        raise ValueError("Unsupported report version")
    if report["cases"] != load_cases() or report["prompts"] != PROMPTS or report["contract"] != CONTRACT:
        raise ValueError("Cases or prompts differ from current frozen protocol")
    if type(report["repeats"]) is not int or report["repeats"] < 1:
        raise ValueError("Invalid trial count")
    if report["generation_settings"] != SETTINGS:
        raise ValueError("Generation settings mismatch")
    if report.get("source_hash_policy") != "UTF-8 text, BOM removed, universal newlines normalized to LF":
        raise ValueError("Unsupported source hash policy")
    for file in FILES:
        if report["source_sha256"].get(file) != hash_file(ROOT / file):
            raise ValueError(f"Source hash mismatch: {file}")
    expected_schedule = schedule(report["cases"], report["repeats"])
    if report["schedule"] != expected_schedule:
        raise ValueError("Schedule mismatch")
    if len(report["records"]) > len(expected_schedule):
        raise ValueError("Extra records")
    for i, row in enumerate(report["records"]):
        if {k: row[k] for k in expected_schedule[i]} != expected_schedule[i]:
            raise ValueError("Record order or identity mismatch")
        case = next(c for c in report["cases"] if c["id"] == row["case_id"])
        if row["request"] != request_for(case, row["configuration"], row["trial"], report["model"]):
            raise ValueError("Saved model request differs from protocol")
        if row["status"] == "completed":
            response = row["response"]
            if response.get("model") not in {report["model"], report["model_before"]["name"]}:
                raise ValueError("Returned model name mismatch")
            expected = score(case, response["message"]["content"], response.get("done"), response.get("done_reason"))
            if row["checks"] != expected or row["error"] is not None:
                raise ValueError("Saved score differs from recomputed score")
        elif (row["status"] not in {"error", "running"} or row["checks"] is not None
              or (row["status"] == "error" and not row["error"])):
            raise ValueError("Invalid invocation state")
    if report["summary"] != summarize(report["records"]):
        raise ValueError("Summary mismatch")
    complete = (report["status"] == "complete" and len(report["records"]) == len(expected_schedule)
                and all(r["status"] in {"completed", "error"} for r in report["records"]))
    stable = bool(report.get("model_before") and report.get("model_after")
                  and report["model_before"].get("digest")
                  and report["model_before"]["digest"] == report["model_after"].get("digest"))
    if report["model_identity_stable"] != stable:
        raise ValueError("Model identity flag mismatch")
    if report["status"] == "complete" and not (complete and stable):
        raise ValueError("Invalid completion claim")
    return {"consistent": True, "complete": complete, "model_identity_stable": stable,
            "transport": report["transport"], "summary": report["summary"]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--audit", type=Path)
    parser.add_argument("--model", default="qwen3.5:4b")
    parser.add_argument("--host", default="http://localhost:11434")
    parser.add_argument("--repeats", type=int, default=3)
    parser.add_argument("--timeout", type=float, default=180)
    args = parser.parse_args()
    if args.audit:
        result = audit_report(args.audit)
        print(json.dumps(result, indent=2))
        return 0 if result["complete"] else 2
    if args.repeats < 1 or args.timeout <= 0:
        parser.error("repeats and timeout must be positive")
    run_id = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ") + "-" + uuid4().hex[:8]
    path = ROOT / "results" / run_id / "report.json"
    path.parent.mkdir(parents=True, exist_ok=False)
    print(f"Report: {path}", flush=True)
    report = run_suite(path, OllamaAPI(args.host, args.timeout), args.model, args.repeats, timeout=args.timeout)
    print(json.dumps(report["summary"], indent=2))
    print(f"Status: {report['status']}\nReport: {path}")
    if report["status"] != "complete":
        return 2
    return 0 if all(s["full_pass"] == len(load_cases()) * args.repeats for s in report["summary"].values()) else 1


if __name__ == "__main__":
    raise SystemExit(main())
