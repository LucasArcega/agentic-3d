"""Print recent build and validation events as Markdown for review, without editing session notes."""
import argparse
import json
import re
import subprocess
from collections import deque

from build import ROOT


def report(project, last):
    if not re.fullmatch(r"[\w-]+", project) or last < 1:
        raise ValueError("expected a project slug and a positive count")
    for kind in ("assets", "validate"):
        file = ROOT / "build" / kind / project / "history.jsonl"
        if not file.exists():
            continue
        with file.open(encoding="utf8") as stream:
            for line in deque(stream, maxlen=last):
                event = json.loads(line)
                print("###", kind, event.get("run_id", event.get("time")), "OK" if event["ok"] else "FAIL")
                if kind == "assets":
                    for step in event["log"]:
                        print(f"- {step['seconds']}s · {step.get('exit', '?')} ·", subprocess.list2cmdline(step["command"]))
                else:
                    print(f"- {event['seconds']}s ·", event["artifacts"]["report"])
                    print("- Metrics", json.dumps(event["metrics"], ensure_ascii=False))
                    for cmd in event["commands"]:
                        print("-", subprocess.list2cmdline(cmd))
                    for error in event["errors"]:
                        print("-", error)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project")
    parser.add_argument("--last", type=int, default=1)
    args = parser.parse_args()
    report(args.project, args.last)
