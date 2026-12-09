import json
import shutil
from pathlib import Path

from agentbench.report import to_markdown

p = Path("results/results.json")
d = json.loads(p.read_text(encoding="utf-8"))
logs = Path("results/logs")
logs.mkdir(parents=True, exist_ok=True)

for e in d["episodes"]:
    src = Path(e["log"])
    if not src.is_file():
        src = Path("runs") / e["task"] / e["condition"] / "log.jsonl"
    dst = logs / f"{e['task']}__{e['condition']}.jsonl"
    shutil.copyfile(src, dst)
    e["log"] = str(dst).replace("\\", "/")

p.write_text(json.dumps(d, indent=2, ensure_ascii=False), encoding="utf-8")
Path("results/results.md").write_text(to_markdown(d), encoding="utf-8")
print("logs:", len(list(logs.iterdir())))
print("absolute:", sum(1 for e in d["episodes"] if ":\\" in e["log"]))
