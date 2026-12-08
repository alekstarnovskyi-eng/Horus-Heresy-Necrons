"""Static checks for the generated Necrons data: every reference resolves, every modifier field exists."""
import json
import sys
from pathlib import Path

repo = Path(sys.argv[1])
docs = {p.name: json.loads(p.read_text(encoding="utf-8")) for p in repo.glob("*.json")}
all_ids = {}
for fn, d in docs.items():
    def walk(o):
        if isinstance(o, dict):
            if isinstance(o.get("id"), str):
                all_ids.setdefault(o["id"], fn)
            for v in o.values():
                walk(v)
        elif isinstance(o, list):
            for x in o:
                walk(x)
    walk(d)

KEYWORDS = {"model", "unit", "upgrade", "any", "force", "roster", "primary-catalogue", "self", "parent", "ancestor"}
CORE_FIELDS = {"hidden", "name", "category", "error", "warning", "selections", "page", "annotation", "defaultAmount"}
problems = []


def check(doc, label):
    def walk(o, ctx):
        if isinstance(o, dict):
            consids = {c["id"] for c in o.get("constraints", []) if "id" in c}
            ctx2 = ctx | consids
            for e in o.get("selectionEntries", []):
                if "targetId" in e:
                    problems.append(f"{label}: link placed in selectionEntries ({e.get('name')})")
            if "targetId" in o and o["targetId"] not in all_ids:
                problems.append(f"{label}: unresolved targetId {o['targetId']} ({o.get('name')})")
            if "childId" in o and o["childId"] not in KEYWORDS and o["childId"] not in all_ids:
                problems.append(f"{label}: unresolved childId {o['childId']}")
            if "defaultSelectionEntryId" in o:
                ids = [x["id"] for x in o.get("entryLinks", []) + o.get("selectionEntries", [])]
                if o["defaultSelectionEntryId"] not in ids:
                    problems.append(f"{label}: bad defaultSelectionEntryId in {o.get('name')}")
            for m in o.get("modifiers", []):
                f = m.get("field")
                if f in CORE_FIELDS:
                    continue
                if f not in ctx2 and f not in all_ids:
                    problems.append(f"{label}: modifier field {f} not found near {o.get('name')}")
            for k, v in o.items():
                walk(v, ctx2)
        elif isinstance(o, list):
            for x in o:
                walk(x, ctx)
    walk(doc, frozenset())


check(docs["Necrons.json"], "Necrons")
check(docs["Horus Heresy 3rd Edition.json"], "GST")
print(f"{len(problems)} problems")
for p in problems[:50]:
    print(" ", p)
