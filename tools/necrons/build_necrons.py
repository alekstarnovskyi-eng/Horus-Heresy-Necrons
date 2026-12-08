#!/usr/bin/env python3
"""Generate Necrons.json for HH3-Homebrew and hook it into the Horus Heresy 3rd Edition game system.

Usage (from anywhere):  python build_necrons.py <path-to-HH3-Homebrew-repo>
The script is idempotent: ids are derived from names, and the GST patch first removes earlier
Necron detachments / visibility entries before re-adding them.
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from data_weapons import WEAPONS, PAGES as WPAGES, CTAN_POWERS  # noqa: E402
from data_rules import RULES, WARGEAR, TRAITS, ARKANA, REACTIONS, ARMY_RULES, PRIME_ADVANTAGES, SEQUELAE  # noqa: E402
from data_units import UNITS, COMPOSITES, UNDEFINED_ITEMS, WARGEAR_LISTS, DETACHMENTS, HORRORS_OF_OLD_UNITS  # noqa: E402

REPO = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
GST_PATH = REPO / "Horus Heresy 3rd Edition.json"
OUT_PATH = REPO / "Necrons.json"

WARNINGS: list[str] = []


# ----------------------------------------------------------------------------- ids
def hid(seed: str) -> str:
    h = hashlib.sha1(("hh3-necrons:" + seed).encode("utf-8")).hexdigest()[:16]
    return "-".join(h[i:i + 4] for i in range(0, 16, 4))


CAT_ID = hid("catalogue")
PUB_ID = hid("publication")

# ----------------------------------------------------------------------------- core ids
POINTS = "9893-c379-920b-8982"
ASSET_POINTS = "57e3-1031-7d4d-5ae3"
REACTION_POINTS = "c9ba-097e-c47f-ecc2"
AUX_COST = "3e8e-05ee-be52-12d6"
APEX_COST = "159d-855c-533d-f592"
HIGH_COMMAND_CHOICE = "969e-8b5b-1410-cfc6"
PRIME_UNIT = "3fa2-78b1-637f-7fb2"
COMMON_PRIME = "93f7-d7db-d7f0-2146"
ARMY_CONFIG_CAT = "abfa-86ab-1726-077a"
APEX_FROM_HC_CAT = "8a97-1585-93e7-c561"
DETACHMENT_PROFILE = "7c4f-ca47-b489-3125"
DETACHMENT_COMPOSITION = "ec3f-877b-f887-18b2"
SPECIAL_RULES_LIB = "106b-693b-99f2-00c3"

PT_PROFILE = "a76f-8e23-8c3e-166d"
PT_RANGED = "c591-09ed-3e6f-eb2b"
PT_MELEE = "3587-6dcd-005c-c263"
PT_REACTION = "c14c-ecfd-ea65-58c9"
PT_VEHICLE = "2a80-eec8-a736-2fe3"
PT_WARGEAR = "5ec5-e0c3-1701-6f16"
PT_TRAITS = "d5a9-9164-1e30-7a35"
PT_KNIGHT = "f99e-9f4d-2075-5a0a"
PT_GAMBIT = "9b5f-da4e-5739-cbcf"
PT_FORT = "f47c-65e0-5690-738e"


def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


GST_DOC = load(GST_PATH)
GS = GST_DOC["gameSystem"]
PTYPES = {p["id"]: {c["name"]: c["id"] for c in p.get("characteristicTypes", [])} for p in GS["profileTypes"]}
CATS = {c["name"]: c["id"] for c in GS["categoryEntries"]}

SR_LIB = load(REPO / "Special Rules.json")["catalogue"]
LIB_RULES = {r["name"].lower(): r["id"] for r in SR_LIB.get("sharedRules", [])}
GST_RULES = {r["name"].lower(): r["id"] for r in GS.get("sharedRules", [])}

ROLE_CATS = ["High Command", "Command", "Retinue", "Elites", "War-engine", "Troops", "Support", "Transport",
             "Heavy Assault", "Heavy Transport", "Armour", "Recon", "Fast Attack", "Lord of War", "Warlord", "Fortification"]
PRIME_OF = {r: "Prime " + r for r in ["High Command", "Command", "Retinue", "Elites", "War-engine", "Troops", "Support",
                                       "Transport", "Heavy Assault", "Heavy Transport", "Armour", "Recon", "Fast Attack", "Lord of War"]}
FLEX_ROLES = ["Retinue", "Elites", "War-engine", "Troops", "Support", "Transport", "Heavy Assault", "Heavy Transport",
              "Armour", "Recon", "Fast Attack"]

TYPE_CATS = {"Infantry": "Infantry Model Type", "Cavalry": "Cavalry Model Type", "Walker": "Walker Model Type",
             "Paragon": "Paragon Model Type", "Automata": "Automata Model Type", "Vehicle": "Vehicle Model Type",
             "Fortification": "Fortification Model Type"}
SUB_CATS = {"Command": "Command Model Sub-type", "Unique": "Unique Model Sub-Type", "Champion": "Champion Model Sub-Type",
            "Specialist": "Specialist Model Sub-Type", "Sergeant": "Sergeant Model Sub-Type", "Heavy": "Heavy Model Sub-Type",
            "Light": "Light Model Sub-Type", "Skirmish": "Skirmish Model Sub-Type", "Antigrav": "Antigrav Model Sub-Type",
            "Transport": "Transport Model Sub-Type", "Super-Heavy": "Super-heavy Model Sub-Type", "Flyer": "Flyer Model Sub-Type",
            "Stable": "Stable Model Sub-Type", "Emplacement": "Emplacement Model Sub-Type", "Bunker": "Bunker Model Sub-Type",
            "Structure": "Structure Model Sub-Type"}

TRAIT_CATS = ["Necron", "Reanimant", "Canoptek", "Destroyer", "Triarch", "Nemesor", "Phaeron", "[Crypto-Arkana]",
              "Hyperspace Hunter", "Phasing", "Beacon", "Star-God"]


def trait_cat_id(t):
    return hid("cat:trait:" + t)


CTAN_CAT = hid("cat:ctan")
KNIGHT_CAT = hid("cat:knight")


def cost(v):
    return [{"name": "Point(s)", "typeId": POINTS, "value": v}]


def cons(cid, kind, value, scope="parent", **kw):
    c = {"id": cid, "field": "selections", "scope": scope, "shared": True, "type": kind, "value": value}
    c.update(kw)  # may override "shared"
    return c


def roster_has(child_id, n=1, kind="atLeast"):
    return {"childId": child_id, "field": "selections", "includeChildForces": True, "includeChildSelections": True,
            "scope": "roster", "shared": True, "type": kind, "value": n}


def chars(type_id, values: dict):
    names = PTYPES[type_id]
    return [{"name": k, "$text": str(v), "typeId": names[k]} for k, v in values.items()]


# ----------------------------------------------------------------------------- rules
SHARED_RULES = {}       # name -> rule object
RULE_ALIASES = {"aeon breach": "æon breach", "critical hits": "critical hit", "eternity gate": "eternity gate"}


def _canon(name):
    return re.sub(r"\s+", " ", name.strip())


def ensure_codex_rule(key):
    if key not in SHARED_RULES:
        text = RULES[key]
        if key == "Split Fire":
            text = "Special Rule listed on this unit by the codex. Neither the codex nor the HH3 data files define it; use the definition from the Horus Heresy rulebook."
        SHARED_RULES[key] = {"name": key, "id": hid("rule:" + key), "hidden": False, "description": text,
                             "publicationId": PUB_ID}
    return SHARED_RULES[key]["id"]


CODEX_RULE_INDEX = {k.lower(): k for k in RULES}


def rule_link(name, seed):
    """Return an infoLink for a rule written as it appears on a datasheet, e.g. 'Line (1)'."""
    name = _canon(name)
    m = re.match(r"^(.*?)\s*\((.+)\)$", name)
    base, param = (m.group(1), m.group(2)) if m else (name, None)
    lb = base.lower()
    lb = RULE_ALIASES.get(lb, lb)
    candidates = []
    if param is not None:
        candidates.append((f"{lb} (x)", True))
    candidates.append((name.lower(), False))
    candidates.append((lb, param is not None))
    if param is None:
        candidates.append((f"{lb} (x)", False))
    for cand, needs_rename in candidates:
        target = None
        if cand in CODEX_RULE_INDEX:
            target = ensure_codex_rule(CODEX_RULE_INDEX[cand])
        elif cand in LIB_RULES:
            target = LIB_RULES[cand]
        elif cand in GST_RULES:
            target = GST_RULES[cand]
        if target:
            link = {"name": name, "id": hid("rl:" + seed + ":" + name), "hidden": False, "targetId": target, "type": "rule"}
            if needs_rename:
                link["modifiers"] = [{"field": "name", "type": "set", "value": name.replace("Aeon", "Æon") if lb == "æon breach" else name}]
            return link
    # unknown – create a stub so the name still shows
    key = name
    if key not in SHARED_RULES:
        WARNINGS.append(f"Rule without definition, stub created: {name}")
        SHARED_RULES[key] = {"name": key, "id": hid("rule:" + key), "hidden": False,
                             "description": "Referenced by the codex; no definition in the codex or in the HH3 data files."}
    return {"name": name, "id": hid("rl:" + seed + ":" + name), "hidden": False, "targetId": SHARED_RULES[key]["id"], "type": "rule"}


def split_rules(text):
    if not text or text.strip() in ("-", "–"):
        return []
    parts, depth, cur = [], 0, ""
    for ch in text:
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
        if ch == "," and depth == 0:
            parts.append(cur.strip())
            cur = ""
        else:
            cur += ch
    if cur.strip():
        parts.append(cur.strip())
    return [p for p in parts if p]


# ----------------------------------------------------------------------------- profiles
SHARED_PROFILES = []
TRAIT_PROFILE = {}

for t, text in TRAITS.items():
    pid = hid("trait:" + t)
    TRAIT_PROFILE[t] = pid
    SHARED_PROFILES.append({"name": t, "id": pid, "hidden": False, "typeId": PT_TRAITS, "typeName": "Traits",
                            "characteristics": chars(PT_TRAITS, {"Description": text})})
for (name, trig, cst, tgt, proc) in REACTIONS:
    SHARED_PROFILES.append({"name": name, "id": hid("reaction:" + name), "hidden": False, "typeId": PT_REACTION,
                            "typeName": "Reaction",
                            "characteristics": chars(PT_REACTION, {"Summary": "Necron Advanced Reaction", "Trigger": trig,
                                                                   "Cost": cst, "Target": tgt, "Process": proc})})
TRAIT_PROFILE["Stable"] = None  # Stable is a model sub-type in the core rules


def trait_link(t, seed):
    if t not in TRAIT_PROFILE:
        WARNINGS.append(f"Unknown trait {t}")
        return None
    if TRAIT_PROFILE[t] is None:
        return None
    return {"name": t, "id": hid("tl:" + seed + ":" + t), "hidden": False, "targetId": TRAIT_PROFILE[t], "type": "profile"}


def weapon_profile(p, seed):
    kind, pname = p[0], p[1]
    if kind == "R":
        vals = {"R": p[2], "FP": p[3], "RS": p[4], "AP": p[5], "D": p[6], "Special Rules": p[7], "Traits": p[8]}
        tid, tname = PT_RANGED, "Ranged Weapon"
    else:
        vals = {"IM": p[2], "AM": p[3], "SM": p[4], "AP": p[5], "D": p[6], "Special Rules": p[7], "Traits": p[8]}
        tid, tname = PT_MELEE, "Melee Weapon"
    return {"name": pname, "id": hid("wp:" + seed + ":" + pname), "hidden": False, "typeId": tid, "typeName": tname,
            "characteristics": chars(tid, vals)}


def wargear_profile(name, text, seed=""):
    return {"name": name, "id": hid("wg:" + seed + name), "hidden": False, "typeId": PT_WARGEAR, "typeName": "Wargear",
            "characteristics": chars(PT_WARGEAR, {"Summary": "", "Description": text})}


# ----------------------------------------------------------------------------- shared items
SHARED_ENTRIES = []
ITEM_ID = {}


def add_item(name):
    """Create (once) the shared selection entry for a weapon / wargear item and return its id."""
    if name in ITEM_ID:
        return ITEM_ID[name]
    eid = hid("item:" + name)
    ITEM_ID[name] = eid
    entry = {"name": name, "id": eid, "hidden": False, "import": True, "type": "upgrade", "publicationId": PUB_ID}
    if name in COMPOSITES:
        entry["entryLinks"] = []
        for part in COMPOSITES[name]:
            pid = add_item(part)
            entry["entryLinks"].append({"name": part, "id": hid("comp:" + name + ":" + part), "hidden": False, "import": True,
                                        "targetId": pid, "type": "selectionEntry",
                                        "constraints": [cons(hid("comp:" + name + part + "min"), "min", 1),
                                                        cons(hid("comp:" + name + part + "max"), "max", 1)]})
    elif name in WEAPONS:
        entry["page"] = WPAGES[name]
        entry["profiles"] = [weapon_profile(p, name) for p in WEAPONS[name]]
        rl, seen = [], set()
        for p in WEAPONS[name]:
            for r in split_rules(p[7]):
                if r.lower() in seen:
                    continue
                seen.add(r.lower())
                rl.append(rule_link(r, "item:" + name))
        if rl:
            entry["infoLinks"] = rl
        if name in WARGEAR:
            entry["profiles"].append(wargear_profile(name, WARGEAR[name], "w:"))
    elif name in WARGEAR:
        entry["profiles"] = [wargear_profile(name, WARGEAR[name])]
    elif name in UNDEFINED_ITEMS:
        entry["profiles"] = [wargear_profile(name, "Listed as an option in the codex, but no profile or rules are given for it.")]
        WARNINGS.append(f"Item without profile: {name}")
    else:
        raise SystemExit(f"Unknown weapon/wargear item: {name}")
    SHARED_ENTRIES.append(entry)
    return eid


def item_link(name, seed, n_min=None, n_max=None, cost_v=None, display=None, **extra):
    iid = add_item(name)
    link = {"name": display or name, "id": hid("il:" + seed + ":" + (display or name)), "hidden": False, "import": True,
            "targetId": iid, "type": "selectionEntry"}
    cs = []
    # shared=False: count only this link, so two mounts of the same weapon on one model don't collide
    if n_min is not None:
        cs.append(cons(hid("il:" + seed + ":" + (display or name) + ":min"), "min", n_min, shared=False))
    if n_max is not None:
        cs.append(cons(hid("il:" + seed + ":" + (display or name) + ":max"), "max", n_max, shared=False))
    if cs:
        link["constraints"] = cs
    if cost_v:
        link["costs"] = cost(cost_v)
    if display and display != name:
        link["modifiers"] = [{"field": "name", "type": "set", "value": display}]
    link.update(extra)
    return link


# ----------------------------------------------------------------------------- groups: wargear lists & arkana
SHARED_GROUPS = []
GROUP_ID = {}


def make_list_group(name, items):
    gid = hid("list:" + name)
    GROUP_ID[name] = gid
    SHARED_GROUPS.append({"name": name, "id": gid, "hidden": False,
                          "entryLinks": [item_link(i, "list:" + name, n_max=1, cost_v=c) for i, c in items]})


for lname, items in WARGEAR_LISTS.items():
    make_list_group(lname, items)

ARKANA_ENTRY = {}   # arkana -> id of the selectable trait entry (inside the Crypto-Arkana group)

arkana_group = {"name": "Crypto-Arkana", "id": hid("group:crypto-arkana"), "hidden": False,
                "constraints": [cons(hid("ark:min"), "min", 1), cons(hid("ark:max"), "max", 1)], "selectionEntries": []}
for ark, (harb, weps, gear) in ARKANA.items():
    eid = hid("arkana:" + ark)
    ARKANA_ENTRY[ark] = eid
    arkana_group["selectionEntries"].append({
        "name": ark, "id": eid, "hidden": False, "import": True, "type": "upgrade",
        "constraints": [cons(hid("arkana:" + ark + ":max"), "max", 1)],
        "categoryLinks": [{"name": ark, "id": hid("arkcat:" + ark), "primary": False, "targetId": trait_cat_id("[Crypto-Arkana]")}],
        "infoLinks": [trait_link(ark, "arkana:" + ark), rule_link(harb, "arkana:" + ark)]
        + ([trait_link("Phasing", "arkana:" + ark)] if ark in ("Chronomancy", "Geomancy") else []),
    })
SHARED_GROUPS.append(arkana_group)
GROUP_ID["Crypto-Arkana"] = arkana_group["id"]


def has_child(child_id, scope="parent"):
    return {"childId": child_id, "field": "selections", "includeChildSelections": True, "scope": scope, "shared": True,
            "type": "atLeast", "value": 1}


def gated_link(link, child_id, scope="parent"):
    link["hidden"] = True
    link.setdefault("modifiers", []).append({"field": "hidden", "type": "set", "value": False,
                                             "conditions": [has_child(child_id, scope)]})
    return link


techno_group = {"name": "Techno-Arkana", "id": hid("group:techno"), "hidden": False,
                "constraints": [cons(hid("techno:max"), "max", 1)], "entryLinks": []}
for ark, (harb, weps, gear) in ARKANA.items():
    for g, c in gear:
        techno_group["entryLinks"].append(gated_link(item_link(g, "techno:" + ark, n_max=1, cost_v=c), ARKANA_ENTRY[ark]))
SHARED_GROUPS.append(techno_group)
GROUP_ID["Techno-Arkana"] = techno_group["id"]

# Horrors of Old: any Techno-Arkana item for Overlords / Lords
techno_any = {"name": "Crypto-Arkana Wargear (Horrors of Old)", "id": hid("group:techno-any"), "hidden": False,
              "constraints": [cons(hid("technoany:max"), "max", 1)], "entryLinks": []}
for ark, (harb, weps, gear) in ARKANA.items():
    for g, c in gear:
        techno_any["entryLinks"].append(item_link(g, "technoany", n_max=1, cost_v=c))
SHARED_GROUPS.append(techno_any)

# ----------------------------------------------------------------------------- Aeonic Sequelae
SEQ_ID = {name: hid("sequela:" + name) for name in SEQUELAE}
seq_group = {"name": "Aeonic Sequelae", "id": hid("group:sequelae"), "hidden": False, "selectionEntries": []}
for i, (name, text) in enumerate(SEQUELAE.items()):
    seq_group["selectionEntries"].append({"name": name, "id": SEQ_ID[name], "hidden": False, "import": True, "type": "upgrade",
                                          "sortIndex": i + 1, "constraints": [cons(hid("seq:" + name + ":max"), "max", 1)],
                                          "rules": [{"name": name, "id": hid("seqrule:" + name), "hidden": False, "description": text}]})
SHARED_GROUPS.append(seq_group)

NEMESOR_PHAERON = [trait_cat_id("Nemesor"), trait_cat_id("Phaeron")]
seq_container = {
    "name": "Aeonic Sequelae", "id": hid("entry:sequelae"), "hidden": False, "import": True, "type": "upgrade",
    "publicationId": PUB_ID, "page": 93,
    "constraints": [cons(hid("seqc:max"), "max", 1)],
    "rules": [{"name": "Aeonic Sequelae", "id": hid("seqc:rule"), "hidden": False,
               "description": "If an Army contains at least one Unit selected from the Necrons Army List then a single Aeonic Sequela may be selected for that Army, with one additional Aeonic Sequela also available for selection if the Army includes one or more Models with the Nemesor or Phaeron Trait."}],
    "entryLinks": [{"name": "Aeonic Sequelae", "id": hid("seqc:link"), "hidden": False, "import": True, "targetId": seq_group["id"],
                    "type": "selectionEntryGroup",
                    "constraints": [cons(hid("seqc:grpmax"), "max", 1),
                                    cons(hid("seqc:rostermax"), "max", 1, scope="roster", includeChildForces=True, includeChildSelections=True)],
                    "modifiers": [
                        {"field": hid("seqc:grpmax"), "type": "set", "value": 2,
                         "conditionGroups": [{"type": "or", "conditions": [roster_has(c) for c in NEMESOR_PHAERON]}]},
                        {"field": hid("seqc:rostermax"), "type": "set", "value": 2,
                         "conditionGroups": [{"type": "or", "conditions": [roster_has(c) for c in NEMESOR_PHAERON]}]},
                    ]}],
}
SHARED_ENTRIES.append(seq_container)

# ----------------------------------------------------------------------------- Army rules reference
army_rules = {
    "name": "Necron Army Rules", "id": hid("entry:armyrules"), "hidden": False, "import": True, "type": "upgrade",
    "publicationId": PUB_ID, "page": 4, "constraints": [cons(hid("armyrules:max"), "max", 1)],
    "rules": [{"name": n, "id": hid("armyrule:" + n), "hidden": False, "description": t} for n, t in ARMY_RULES.items()],
    "infoLinks": [{"name": n, "id": hid("armyrl:" + n), "hidden": False, "targetId": hid("reaction:" + n), "type": "profile"}
                  for n, *_ in REACTIONS]
    + [trait_link(t, "armyrules") for t in ("Xenos", "Necron", "[Crypto-Arkana]")]
    + [{"name": "Resurrection (X)", "id": hid("armyrl:res"), "hidden": False, "targetId": ensure_codex_rule("Resurrection (X)"), "type": "rule"}],
}
SHARED_ENTRIES.append(army_rules)

# ----------------------------------------------------------------------------- C'Tan powers
ctan_entry = {
    "name": "Powers of the C'Tan", "id": hid("entry:ctanpowers"), "hidden": False, "import": True, "type": "upgrade",
    "publicationId": PUB_ID, "page": 100,
    "profiles": [weapon_profile(p, "ctan") for p in CTAN_POWERS],
    "infoLinks": [rule_link(r, "ctanpowers") for r in sorted({r for p in CTAN_POWERS for r in split_rules(p[7])})],
    "rules": [{"name": "Powers of the C'Tan", "id": hid("ctanrule"), "hidden": False, "description": ARMY_RULES["Powers of the C'Tan"]},
              {"name": "C'Tan Unit Type", "id": hid("ctantype"), "hidden": False, "description": ARMY_RULES["C'Tan Unit Type"]}],
}
SHARED_ENTRIES.append(ctan_entry)

# ----------------------------------------------------------------------------- Prime advantages
prime_group = {"name": "Necron Prime Advantages", "id": hid("group:prime"), "hidden": False,
               "constraints": [cons(hid("prime:max"), "max", 1)], "selectionEntries": []}
for n, t in PRIME_ADVANTAGES.items():
    prime_group["selectionEntries"].append({"name": n, "id": hid("prime:" + n), "hidden": False, "import": True, "type": "upgrade",
                                            "constraints": [cons(hid("prime:" + n + ":max"), "max", 1)],
                                            "rules": [{"name": n, "id": hid("primerule:" + n), "hidden": False, "description": t}]})
SHARED_GROUPS.append(prime_group)


# ----------------------------------------------------------------------------- units
def parse_type(type_str):
    m = re.match(r"^([^(]+?)\s*(?:\((.*)\))?$", type_str.strip())
    base = m.group(1).strip()
    subs = [s.strip() for s in (m.group(2) or "").split(",") if s.strip()]
    return base, subs


def type_categories(type_str, seed):
    base, subs = parse_type(type_str)
    out = []
    if base == "C'Tan":
        out.append(("C'Tan Model Type", CTAN_CAT))
    elif base in TYPE_CATS:
        out.append((TYPE_CATS[base], CATS[TYPE_CATS[base]]))
    for s in subs:
        if s in SUB_CATS:
            out.append((SUB_CATS[s], CATS[SUB_CATS[s]]))
        elif s == "Knight":
            out.append(("Knight Model Sub-Type", KNIGHT_CAT))
        elif s == "Reanimant":
            pass  # printed as a sub-type on Ophydian Destroyers; it is a trait
        else:
            WARNINGS.append(f"Unknown sub-type {s} in {type_str}")
    return [{"name": n, "id": hid("tc:" + seed + n), "primary": False, "targetId": i} for n, i in out]


def model_profile(m, seed, name=None, stats=None, type_str=None):
    name = name or m["name"]
    stats = stats or m["stats"]
    type_str = type_str or m["type"]
    k = m["kind"]
    if k == "inf":
        keys = ["M", "WS", "BS", "S", "T", "W", "I", "A", "LD", "CL", "WP", "IN", "SAV", "INV"]
        vals = {"Type": type_str, **dict(zip(keys, stats))}
        tid, tname = PT_PROFILE, "Profile"
    elif k == "veh":
        keys = ["M", "BS", "Front Armour", "Side Armour", "Rear Armour", "HP", "Transport Capacity"]
        vals = {"Type": type_str, **dict(zip(keys, stats)), "Access Points": m.get("access", "-")}
        tid, tname = PT_VEHICLE, "Vehicle"
    elif k == "fort":
        keys = ["Armour", "HP", "BS", "Transport Capacity"]
        vals = {**dict(zip(keys, stats)), "Type": type_str}
        tid, tname = PT_FORT, "Battlefield fortification"
    elif k == "knight":
        keys = ["M", "WS", "BS", "S", "Front", "Rear", "I", "A", "HP"]
        vals = {"Type": type_str, **dict(zip(keys, stats))}
        tid, tname = PT_KNIGHT, "Knight"
    else:
        raise ValueError(k)
    vals = {kk: ("-" if v in ("–", None) else v) for kk, v in vals.items()}
    prof = {"name": name, "id": hid("mp:" + seed + name), "hidden": False, "typeId": tid, "typeName": tname,
            "characteristics": chars(tid, vals)}
    if k == "inf":
        groups = prime_stat_groups(vals, type_str)
        if groups:
            prof["modifierGroups"] = groups
    return prof


PARAGON_OF_BATTLE = "20cb-4eec-0844-8a97"
COMBAT_VETERANS = "8cf8-9be5-91d6-c96d"
MASTER_SERGEANT = "2c90-1d52-7075-59d3"


def _num(v):
    try:
        return int(str(v).rstrip("*"))
    except ValueError:
        return None


def prime_stat_groups(vals, type_str):
    """Characteristic changes from Prime Advantages, the same way the other catalogues apply them."""
    cid = PTYPES[PT_PROFILE]
    base, subs = parse_type(type_str)

    def in_unit(entry_id):
        return [{"childId": entry_id, "field": "selections", "includeChildSelections": True, "scope": "unit",
                 "shared": True, "type": "atLeast", "value": 1}]

    def inc(stat, n=1):
        return {"field": cid[stat], "type": "increment", "value": n}

    groups = []
    if "Command" in subs:
        groups.append({"comment": "Paragon of Battle", "type": "and", "conditions": in_unit(PARAGON_OF_BATTLE),
                       "modifiers": [inc("WS"), inc("BS"), inc("A")]})
    if "Sergeant" in subs:
        groups.append({"comment": "Master Sergeant", "type": "and", "conditions": in_unit(MASTER_SERGEANT),
                       "modifiers": [inc("WS"), inc("A"), inc("LD"),
                                     {"arg": "Sergeant", "field": cid["Type"], "type": "replace", "value": "Sergeant, Champion"}]})
    vet = [inc(st) for st in ("LD", "CL", "WP", "IN") if (_num(vals.get(st)) or 99) < 10]
    if vet:
        groups.append({"comment": "Combat Veterans (+1, max 10)", "type": "and", "conditions": in_unit(COMBAT_VETERANS),
                       "modifiers": vet})
    if base in ("Infantry", "Cavalry"):
        groups.append({"comment": "Engrammatic Soldiers", "type": "and",
                       "conditions": in_unit(hid("prime:Engrammatic Soldiers")), "modifiers": [inc("CL", 2)]})
    groups += wargear_stat_groups(vals, type_str, cid)
    return groups


def _save(v):
    m = re.match(r"^(\d)\+$", str(v))
    return int(m.group(1)) if m else None


def wargear_stat_groups(vals, type_str, cid):
    """Characteristic changes from wargear. Scope is the unit (as in the other catalogues), so in multi-model
    units the change shows on every model of that profile once any of them carries the item."""
    def has(item_ids, scope="unit"):  # New Recruit ignores scope "model" here; "unit" is what the other catalogues use
        conds = [{"childId": i, "field": "selections", "includeChildSelections": True, "scope": scope, "shared": True,
                  "type": "atLeast", "value": 1} for i in item_ids]
        return {"conditions": conds} if len(conds) == 1 else {"conditionGroups": [{"type": "or", "conditions": conds}]}

    def add_subtype(sub):
        t = str(vals.get("Type", ""))
        if sub in t:
            return []
        if ")" in t:
            return [{"arg": ")", "field": cid["Type"], "type": "replace", "value": f", {sub})"}]
        return [{"arg": t, "field": cid["Type"], "type": "replace", "value": f"{t} ({sub})"}]

    groups = []
    inv = _save(vals.get("INV"))
    # 4+ invulnerable save items
    inv4 = [hid("item:Phase Shifter"), hid("item:phase-shifter-awoken-vaults"), hid("item:Timesplinter Mantle")]
    if inv is None or inv > 4:
        groups.append({"comment": "Phase Shifter / Timesplinter Mantle: 4+ invulnerable save", "type": "and",
                       **has(inv4), "modifiers": [{"field": cid["INV"], "type": "set", "value": "4+"}]})
    ds = []
    if inv is None or inv > 4:
        ds.append({"field": cid["INV"], "type": "set", "value": "4+"})
    ds += add_subtype("Heavy")
    if ds:
        groups.append({"comment": "Dispersion Shield: 4+ invulnerable save, Heavy", "type": "and",
                       **has([hid("item:Dispersion Shield"), hid("item:Hyperphase Sword & Dispersion Shield")]), "modifiers": ds})
    sav = _save(vals.get("SAV"))
    if sav and sav > 3:
        groups.append({"comment": "Shield Vanes: Armour Save +1 step (max 3+)", "type": "and", **has([hid("item:Shield Vanes")]),
                       "modifiers": [{"field": cid["SAV"], "type": "set", "value": f"{sav - 1}+"}]})
    groups.append({"comment": "Arkanic Destroyer Frame: Movement 8", "type": "and", **has([hid("item:Arkanic Destroyer Frame")]),
                   "modifiers": [{"field": cid["M"], "type": "set", "value": 8}]})
    t = str(vals.get("Type", ""))
    cav = [{"field": cid["M"], "type": "set", "value": 12}]
    if t.startswith("Infantry"):
        cav.append({"arg": "Infantry", "field": cid["Type"], "type": "replace", "value": "Cavalry"})
    cav += add_subtype("Antigrav") + [{"arg": ")", "field": cid["Type"], "type": "replace", "value": ", Heavy)"}]
    groups.append({"comment": "Arkanic Destroyer Frame (Lokhust, +10): Cavalry, Antigrav, Heavy, M12", "type": "and",
                   **has([ARKANIC_VARIANT["Lokhust"]]), "modifiers": cav})
    groups.append({"comment": "Arkanic Destroyer Frame (Phase, +15): M10", "type": "and",
                   **has([ARKANIC_VARIANT["Phase"]]), "modifiers": [{"field": cid["M"], "type": "set", "value": 10}]})
    groups.append({"comment": "Canoptek Cloak: Movement 16, Antigrav", "type": "and", **has([hid("item:Canoptek Cloak")]),
                   "modifiers": [{"field": cid["M"], "type": "set", "value": 16}] + add_subtype("Antigrav")})
    if _num(vals.get("BS")) not in (None, 0):
        groups.append({"comment": "Charnel Displays: -1 BS", "type": "and", **has([hid("item:Charnel Displays")], scope="unit"),
                       "modifiers": [{"field": cid["BS"], "type": "decrement", "value": 1}]})
    return groups


def gear_items(m):
    out = []
    for g in m["gear"]:
        if isinstance(g, str):
            out.append((g, 1, None))
        elif len(g) == 2:
            out.append((g[0], g[1], None))
        else:
            out.append((g[0], g[1], g[2]))
    return out


def scope_constraint(link, seed, scope, unit_model_ids, base_max):
    """Apply per-unit limits to an option link: ('max', n) or ('per', n)."""
    if scope in ("each", None, "unit"):
        return
    kind, n = scope
    cid = hid("sc:" + seed)
    if kind == "max":
        link.setdefault("constraints", []).append(cons(cid, "max", n, scope="unit", includeChildSelections=True))
    elif kind == "per":
        link.setdefault("constraints", []).append(cons(cid, "max", 0, scope="unit", includeChildSelections=True))
        link.setdefault("modifiers", []).append({
            "field": cid, "type": "increment", "value": 1,
            "repeats": [{"childId": mid, "field": "selections", "includeChildSelections": False, "repeats": 1, "roundUp": False,
                         "scope": "unit", "shared": True, "value": n} for mid in unit_model_ids[:1]]})


SERVANTS_ROD = "Rod of Covenant"


def build_swap(opt, m, useed, unit_model_ids, gear_count, clears_targets, unit):
    default = opt["default"]
    n = gear_count.get(default, 1)
    gseed = f"{useed}:{m['name']}:swap:{default}"
    gname = opt["name"] or f"{default} may be exchanged for:"
    default_link = item_link(default, gseed, n_max=n, defaultAmount=n)
    links = [default_link]
    collective = opt["scope"] == "unit"
    seen = {default}
    alts = list(opt["alts"])
    for lname in opt["lists"]:
        for it, c in WARGEAR_LISTS[lname]:
            if it not in seen and it not in [a[0] for a in alts]:
                alts.append((it, c))
    inline_nobility = "Nobility Melee Weapons" in opt["lists"]
    for alt in alts:
        it, c = alt[0], alt[1]
        if it in seen:
            continue
        seen.add(it)
        lk = item_link(it, gseed, n_max=n, cost_v=c)
        scope_constraint(lk, gseed + ":" + it, alt[2] if len(alt) > 2 else opt["scope"], unit_model_ids, n)
        links.append(lk)
    if inline_nobility and SERVANTS_ROD not in seen:
        links.append(gated_link(item_link(SERVANTS_ROD, gseed + ":ankh", n_max=n, cost_v=10), SEQ_ID["Servants of the Ankh"], scope="roster"))
        links[-1]["modifiers"][-1]["conditions"][0].update({"includeChildForces": True})
    if collective:
        for lk in links:
            lk["collective"] = True
    g = {"name": gname, "id": hid("grp:" + gseed), "hidden": False, "defaultSelectionEntryId": default_link["id"],
         "constraints": [cons(hid("grp:" + gseed + ":min"), "min", n), cons(hid("grp:" + gseed + ":max"), "max", n)],
         "entryLinks": links}
    # an alternative chosen elsewhere can remove this whole slot (e.g. paired weapons)
    for alt_id in clears_targets.get(default, []):
        for fid in (hid("grp:" + gseed + ":min"), hid("grp:" + gseed + ":max")):
            g.setdefault("modifiers", []).append({"field": fid, "type": "set", "value": 0, "conditions": [has_child(alt_id)]})
    return g, {lk["name"]: lk["targetId"] for lk in links}


def build_model(m, unit, useed, unit_model_ids, base_model):
    mseed = f"{useed}:model:{m['name']}"
    mid = hid("model:" + mseed)
    entry = {"name": m["name"], "id": mid, "hidden": False, "type": "model", "publicationId": PUB_ID, "page": unit["page"],
             "costs": cost(m["cost"]),
             "categoryLinks": type_categories(m["type"], mseed)
             + [{"name": t, "id": hid("mtc:" + mseed + t), "primary": False, "targetId": trait_cat_id(t)} for t in m["traits"] if t in TRAIT_CATS],
             "profiles": [model_profile(dict(m, access=unit.get("access", "-")), mseed)],
             "entryLinks": [], "selectionEntryGroups": [], "selectionEntries": []}
    seq_groups = sequela_stat_groups(m, unit, mseed)
    if seq_groups and m["kind"] == "inf":
        entry["profiles"][0].setdefault("modifierGroups", []).extend(seq_groups)
    for (pn, st, ty) in unit.get("alt_profiles", []):
        entry["profiles"].append(model_profile(m, mseed, pn, st, ty))
    info = [rule_link(r, mseed) for r in m["rules"]] + [x for x in (trait_link(t, mseed) for t in m["traits"]) if x]
    if info:
        entry["infoLinks"] = info
    # model count constraints
    mn_id, mx_id = hid(mseed + ":min"), hid(mseed + ":max")
    mx = m["max"]
    entry["constraints"] = [cons(mn_id, "min", m["min"]), cons(mx_id, "max", mx if not m.get("limit") or m["limit"][0] != "per" else 0)]
    if m.get("limit") and m["limit"][0] == "max":
        entry["constraints"][1]["value"] = m["limit"][1]
    if m.get("limit") and m["limit"][0] == "per":
        entry["modifiers"] = [{"field": mx_id, "type": "increment", "value": 1,
                               "repeats": [{"childId": "model", "field": "selections", "includeChildSelections": False, "repeats": 1,
                                            "roundUp": False, "scope": "parent", "shared": True, "value": m["limit"][1]}]}]
    # Necron Warriors with Dark Harvest
    if unit.get("dark_harvest_extra") and m is base_model:
        entry.setdefault("modifiers", []).append({"field": mx_id, "type": "increment", "value": unit["dark_harvest_extra"],
                                                  "conditions": [roster_has(SEQ_ID["Dark Harvest"])]})
    # gear
    gear = gear_items(m)
    gear_count = {g[0]: g[1] for g in gear}
    opts = [o for o in unit["options"] if isinstance(o, dict) and o.get("kind") != "arkana" and m["name"] in o.get("models", [])]
    swap_defaults = {o["default"] for o in opts if o["kind"] == "swap"}
    # map: item cleared -> ids of alternatives that clear it
    clears_targets = {}
    for o in opts:
        if o["kind"] == "swap":
            for alt, target in o["clears"].items():
                clears_targets.setdefault(target, []).append(hid("item:" + alt))
    is_cryptek = any(isinstance(o, dict) and o.get("kind") == "arkana" for o in unit["options"])
    for idx, (g, cnt, disp) in enumerate(gear):
        if g in swap_defaults or (is_cryptek and idx == 0):
            continue
        lk = item_link(g, mseed + ":gear", n_min=cnt, n_max=cnt, display=disp)
        if g in clears_targets:
            for alt_id in clears_targets[g]:
                for c in lk["constraints"]:
                    lk.setdefault("modifiers", []).append({"field": c["id"], "type": "set", "value": 0, "conditions": [has_child(alt_id)]})
        entry["entryLinks"].append(lk)
    # Cryptek: arkana selection + gated weapon swap
    if any(isinstance(o, dict) and o.get("kind") == "arkana" for o in unit["options"]):
        entry["entryLinks"].append({"name": "Crypto-Arkana", "id": hid(mseed + ":arklink"), "hidden": False, "import": True,
                                    "targetId": GROUP_ID["Crypto-Arkana"], "type": "selectionEntryGroup"})
        default = gear[0][0]
        gseed = mseed + ":arkswap"
        dl = item_link(default, gseed, n_max=1, defaultAmount=1)
        links = [dl]
        for ark, (harb, weps, _g) in ARKANA.items():
            for wname, c in weps:
                links.append(gated_link(item_link(wname, gseed + ark, n_max=1, cost_v=c), ARKANA_ENTRY[ark]))
        entry["selectionEntryGroups"].append({"name": f"{default} may be exchanged for (Crypto-Arkana Weapons List):", "id": hid(gseed),
                                              "hidden": False, "defaultSelectionEntryId": dl["id"],
                                              "constraints": [cons(hid(gseed + "min"), "min", 1), cons(hid(gseed + "max"), "max", 1)],
                                              "entryLinks": links})
        entry["entryLinks"].append({"name": "Techno-Arkana", "id": hid(mseed + ":technolink"), "hidden": False, "import": True,
                                    "targetId": GROUP_ID["Techno-Arkana"], "type": "selectionEntryGroup"})
        gear = gear[1:]
    for o in opts:
        oseed = f"{mseed}:{o['kind']}:{o.get('default') or o.get('list') or o.get('rule') or o['items'][0][0]}"
        if o["kind"] == "swap":
            g, _ = build_swap(o, m, useed, unit_model_ids, gear_count, clears_targets, unit)
            entry["selectionEntryGroups"].append(g)
        elif o["kind"] == "add":
            if o["unit_cost"]:
                continue  # handled at unit level
            links = []
            for it, c in o["items"]:
                lk = item_link(it, oseed, n_max=o["each_max"], cost_v=c)
                scope_constraint(lk, oseed + it, o["scope"], unit_model_ids, 1)
                if o["scope"] == "unit":
                    lk["collective"] = True
                links.append(lk)
            g = {"name": o["name"] or ("Options" if not o["choose_one"] else "May select one of the following:"), "id": hid("grp:" + oseed),
                 "hidden": False, "entryLinks": links}
            if o["choose_one"]:
                g["constraints"] = [cons(hid("grp:" + oseed + ":max"), "max", 1)]
            entry["selectionEntryGroups"].append(g)
        elif o["kind"] == "list":
            entry["entryLinks"].append({"name": o["name"] or f"One item from the {o['list']} List", "id": hid("ll:" + oseed), "hidden": False,
                                        "import": True, "targetId": GROUP_ID[o["list"]], "type": "selectionEntryGroup",
                                        "constraints": [cons(hid("ll:" + oseed + ":max"), "max", o["max"])]})
        elif o["kind"] == "rule":
            # one shared upgrade per unit+rule, linked from every eligible model so unit-wide limits count all of them
            rseed = f"{useed}:ruleup:{o['rule']}"
            rid = hid("ruleup:" + rseed)
            if rid not in ITEM_ID.values():
                e = {"name": o["rule"], "id": rid, "hidden": False, "import": True, "type": "upgrade", "costs": cost(o["cost"]),
                     "infoLinks": [rule_link(o["rule"], rseed)]}
                if o["rule"] == "Dynastic Scion":
                    e["categoryLinks"] = [{"name": "+1 Apex from High Command", "id": hid(rid + "apex"), "primary": False, "targetId": APEX_FROM_HC_CAT}]
                SHARED_ENTRIES.append(e)
                ITEM_ID["__rule__" + rseed] = rid
            lk = {"name": o["rule"], "id": hid("rlk:" + oseed), "hidden": False, "import": True, "targetId": rid, "type": "selectionEntry",
                  "constraints": [cons(hid("rlk:" + oseed + "max"), "max", 1)]}
            if o["scope"] and o["scope"][0] == "max":
                lk["constraints"].append(cons(hid("rlk:" + oseed + "umax"), "max", o["scope"][1], scope="unit", includeChildSelections=True))
            entry["entryLinks"].append(lk)
    # Sequela-dependent per-model options
    is_command = any(s in ("Command",) for s in parse_type(m["type"])[1])
    if "Reanimant" in unit["traits"] and m["kind"] == "inf" and not is_command and parse_type(m["type"])[0] in ("Infantry", "Cavalry"):
        entry["entryLinks"].append(gated_seq_upgrade("Flensing Scarabs", 1, "Dark Harvest", mseed, collective=True, item=True))
    if unit["name"] in ("Necron Overlord", "Necron Lord", "Necron Overlord on Catacomb Command Barge", "Necron Lord on Catacomb Command Barge"):
        lk = {"name": "Crypto-Arkana Wargear (Horrors of Old)", "id": hid(mseed + ":hoo"), "hidden": False, "import": True,
              "targetId": techno_any["id"], "type": "selectionEntryGroup"}
        entry["entryLinks"].append(gated_link(lk, SEQ_ID["Horrors of Old"], scope="roster"))
        entry["entryLinks"][-1]["modifiers"][-1]["conditions"][0]["includeChildForces"] = True
    reachable = set(gear_count)
    for o in opts:
        if o["kind"] == "swap":
            reachable |= {a[0] for a in o["alts"]}
            for ln in o["lists"]:
                reachable |= {i for i, _ in WARGEAR_LISTS[ln]}
    if is_command and reachable & {"Warscythe", "Voidscythe"} and m["kind"] == "inf":
        entry["entryLinks"].append(gated_seq_upgrade("Gauss Blaster", 3, "The Symbiosis", mseed, item=True,
                                                           display="Gauss Blaster (The Symbiosis – Warscythe or Voidscythe only)"))
    if unit.get("nemesor_upgrade"):
        e = gated_seq_upgrade("Nemesor Trait", 15, "Royal Burial Site", mseed)
        e["infoLinks"] = [trait_link("Nemesor", mseed + "nem")]
        e["categoryLinks"] = [{"name": "Nemesor", "id": hid(mseed + "nemcat"), "primary": False, "targetId": trait_cat_id("Nemesor")}]
        entry["selectionEntries"].append(e)
    for k in ("entryLinks", "selectionEntryGroups", "selectionEntries"):
        if not entry[k]:
            del entry[k]
    return entry


def sequela_stat_groups(m, unit, mseed):
    """Characteristic changes from Aeonic Sequelae (Royal Burial Site, Horrors of Old)."""
    cid = PTYPES[PT_PROFILE]
    out = []
    traits = set(unit["traits"]) | set(m.get("traits", []))
    rbs = roster_has(SEQ_ID["Royal Burial Site"])
    # Royal Burial Site: +1 WS for Nemesor models. Anrakyr's profile already includes it.
    if unit["name"] != "Anrakyr the Traveller":
        if "Nemesor" in traits:
            out.append({"comment": "Royal Burial Site: Nemesor +1 WS", "type": "and", "conditions": [rbs],
                        "modifiers": [{"field": cid["WS"], "type": "increment", "value": 1}]})
        elif unit.get("nemesor_upgrade"):
            # the Nemesor upgrade is only offered with Royal Burial Site, so owning it is enough
            out.append({"comment": "Royal Burial Site: Nemesor upgrade +1 WS", "type": "and",
                        "conditions": [{"childId": hid("seqopt:" + mseed + "Nemesor Trait"), "field": "selections",
                                        "includeChildSelections": True, "scope": "unit", "shared": True, "type": "atLeast", "value": 1}],
                        "modifiers": [{"field": cid["WS"], "type": "increment", "value": 1}]})
    # Horrors of Old: Necron Warriors have a 3+ Armour Save
    if unit["name"] == "Necron Warriors":
        out.append({"comment": "Horrors of Old: 3+ Armour Save", "type": "and", "conditions": [roster_has(SEQ_ID["Horrors of Old"])],
                    "modifiers": [{"field": cid["SAV"], "type": "set", "value": "3+"}]})
    return out


def gated_seq_upgrade(name, pts, sequela, seed, collective=False, item=False, display=None):
    eid = hid("seqopt:" + seed + name)
    if item:
        target = add_item(name)
        e = {"name": display or name, "id": eid, "hidden": True, "import": True, "targetId": target, "type": "selectionEntry",
             "constraints": [cons(hid(eid + "max"), "max", 1, shared=False)], "costs": cost(pts)}
    else:
        e = {"name": name, "id": eid, "hidden": True, "import": True, "type": "upgrade", "costs": cost(pts),
             "constraints": [cons(hid(eid + "max"), "max", 1)]}
    if display:
        e["modifiers"] = [{"field": "name", "type": "set", "value": display}]
    if collective:
        e["collective"] = True
    e.setdefault("modifiers", []).append({"field": "hidden", "type": "set", "value": False, "conditions": [roster_has(SEQ_ID[sequela])]})
    e["comment"] = f"Aeonic Sequela: {sequela}"
    return e


ARKANIC_VARIANT = {"Standard": hid("arkanic:standard"), "Lokhust": hid("arkanic:lokhust"), "Phase": hid("arkanic:phase")}


def configure_arkanic_frame():
    fid = add_item("Arkanic Destroyer Frame")
    e = next(x for x in SHARED_ENTRIES if x["id"] == fid)
    e["infoLinks"] = [rule_link("Bulky (3)", "arkanic"), rule_link("Hardwired for Destruction", "arkanic"),
                      trait_link("Destroyer", "arkanic")]
    e["categoryLinks"] = [{"name": "Destroyer", "id": hid("arkanic:destroyercat"), "primary": False, "targetId": trait_cat_id("Destroyer")}]

    def variant(key, name, pts, info=()):
        v = {"name": name, "id": ARKANIC_VARIANT[key], "hidden": False, "import": True, "type": "upgrade",
             "constraints": [cons(hid("arkanic:" + key + ":max"), "max", 1)]}
        if pts:
            v["costs"] = cost(pts)
        if info:
            v["infoLinks"] = list(info)
        return v
    e["selectionEntryGroups"] = [{
        "name": "Frame configuration", "id": hid("arkanic:group"), "hidden": False,
        "defaultSelectionEntryId": ARKANIC_VARIANT["Standard"],
        "constraints": [cons(hid("arkanic:group:min"), "min", 1), cons(hid("arkanic:group:max"), "max", 1)],
        "selectionEntries": [
            variant("Standard", "Standard frame: Movement 8", 0),
            variant("Lokhust", "Lokhust frame: Cavalry (Antigrav, Heavy), Movement 12", 10),
            variant("Phase", "Phase frame: Deep Strike, Phase Motion, Phasing, Movement 10", 15,
                    [rule_link("Deep Strike", "arkanic:phase"), rule_link("Phase Motion", "arkanic:phase"), trait_link("Phasing", "arkanic:phase")]),
        ]}]
    e["selectionEntryGroups"][0]["selectionEntries"][0]["defaultAmount"] = 1


configure_arkanic_frame()

UNIT_ENTRY_ID = {}
ROOT_LINKS = []


INTERCEPTOR_TRAIT = "eb97-548b-dc3a-38a7"  # Traits library


def _unit_is(u, *names):
    return u["name"] in names


def sequela_rule_changes(u, info, useed):
    """Show/hide rule links depending on the Aeonic Sequelae chosen for the army.
    Returns new (hidden-by-default) links; existing links in `info` get 'hide' modifiers in place."""
    traits = set(u["traits"]).union(*[set(m.get("traits", [])) for m in u["models"]])
    vehicle = any(m["kind"] in ("veh", "knight") for m in u["models"])
    flyer = any("Flyer" in m["type"] for m in u["models"])
    command = u["role"] in ("High Command", "Command", "Warlord")
    changes = []  # (sequela, "gain"/"lose", rule-or-trait name)

    def vanguard_up(seq, new_val):
        cur = next((r for r in u["rules"] if r.startswith("Vanguard (")), None)
        if cur:
            changes.append((seq, "lose", cur))
        changes.append((seq, "gain", f"Vanguard ({new_val})"))

    if vehicle or _unit_is(u, "Annihilation Barge"):
        if not any(r.startswith("Vanguard (") for r in u["rules"]):
            changes.append(("Awoken Vaults", "gain", "Vanguard (1)"))
    if _unit_is(u, "Macrocyte Warriors", "Cryptothralls", "Hierotek Circle"):
        changes.append(("Canoptek Forge", "gain", "Line (1)"))
    if "Canoptek" in traits and not any(r.startswith("Ever-Living") for r in u["rules"]):
        changes.append(("Canoptek Forge", "gain", "Ever-Living (6+)"))
    if "Destroyer" in traits:
        cur = next((r for r in u["rules"] if r.startswith("Vanguard (")), None)
        if cur:
            vanguard_up("Cult of Annihilation", int(re.search(r"\d+", cur).group()) + 1)
    if flyer:
        changes.append(("Forsaken Voidfarers", "gain-trait", "Interceptor"))
    if _unit_is(u, "Necron Warriors"):
        changes.append(("Horrors of Old", "lose", "Endless Legions"))
    if command and "Hyperspace Hunter" not in traits:
        changes.append(("Hypercrypt Legion", "gain-trait", "Hyperspace Hunter"))
    if _unit_is(u, "Flayed Ones"):
        changes.append(("Mark of the Flayer", "lose", "Heedless"))
    if "Triarch" in traits and not any(r.startswith("Vanguard (") for r in u["rules"]):
        changes.append(("Servants of the Ankh", "gain", "Vanguard (2)"))
    if _unit_is(u, "Canoptek Spyders", "Canoptek Reanimators"):
        changes += [("Slumbering Tombs", "lose", r) for r in u["rules"] if r.startswith("Support Unit")]
        changes.append(("Slumbering Tombs", "gain", "Line (1)"))
    if _unit_is(u, "Canoptek Scarabs"):
        changes += [("Slumbering Tombs", "lose", "Expendable (3)"), ("Slumbering Tombs", "lose", "Heedless"),
                    ("Slumbering Tombs", "gain", "Line (3)")]
    if _unit_is(u, "Canoptek Wraiths", "Canoptek Tomb Sentinel", "Canoptek Tomb Stalker"):
        vanguard_up("Slumbering Tombs", 2)
    if _unit_is(u, "Necron Warriors", "Immortals"):
        changes += [("Slumbering Tombs", "lose", "Line (1)"), ("Slumbering Tombs", "gain", "Support Unit (3)")]

    new_links = []
    by_name = {}
    for lk in info:
        by_name.setdefault(lk["name"], []).append(lk)
    for seq, kind, name in changes:
        cond = roster_has(SEQ_ID[seq])
        if kind == "lose":
            for lk in by_name.get(name, []):
                lk.setdefault("modifiers", []).append({"comment": f"{seq}: loses {name}", "field": "hidden", "type": "set",
                                                       "value": True, "conditions": [cond]})
            continue
        if kind == "gain":
            lk = rule_link(name, useed + ":seq:" + seq)
        elif name == "Interceptor":
            lk = {"name": name, "id": hid("tl:" + useed + ":seq:" + seq + name), "hidden": False, "targetId": INTERCEPTOR_TRAIT, "type": "profile"}
        else:
            lk = trait_link(name, useed + ":seq:" + seq)
        lk["id"] = hid("seqlink:" + useed + seq + name)
        lk["hidden"] = True
        lk.setdefault("modifiers", []).append({"comment": f"{seq}: gains {name}", "field": "hidden", "type": "set", "value": False,
                                               "conditions": [cond]})
        new_links.append(lk)
    return new_links


def build_unit(u):
    useed = "unit:" + u["name"]
    uid = hid(useed)
    UNIT_ENTRY_ID[u["name"]] = uid
    models = u["models"]
    base_model = models[0]
    # unit cost: printed cost minus the per-model cost of the models included in the base composition
    ucost = u["pts"] - base_model["min"] * base_model["cost"]
    for m in models[1:]:
        if m["min"] and m["cost"] and not m.get("replaces"):
            ucost -= m["min"] * m["cost"]
    if ucost < 0:
        WARNINGS.append(f"Negative unit cost for {u['name']}")
    model_ids = [hid("model:" + f"{useed}:model:{m['name']}") for m in models]
    entry = {"name": u["name"], "id": uid, "hidden": False, "import": True, "type": "unit", "publicationId": PUB_ID, "page": u["page"],
             "costs": cost(ucost),
             "categoryLinks": [{"name": t, "id": hid("utc:" + useed + t), "primary": False, "targetId": trait_cat_id(t)}
                               for t in sorted(set(u["traits"]) | ({"[Crypto-Arkana]"} if set(u["traits"]) & set(ARKANA) else set())) if t in TRAIT_CATS],
             "selectionEntries": [build_model(m, u, useed, model_ids, base_model) for m in models],
             "entryLinks": [], "selectionEntryGroups": []}
    # replacement models reduce the base model's min/max
    for m, mid in zip(models, model_ids):
        if m.get("replaces"):
            base = next(x for x in entry["selectionEntries"] if x["name"] == m["replaces"])
            for c in base["constraints"]:
                base.setdefault("modifiers", []).append({
                    "field": c["id"], "type": "decrement", "value": 1,
                    "repeats": [{"childId": mid, "field": "selections", "includeChildSelections": False, "repeats": 1, "roundUp": False,
                                 "scope": "parent", "shared": True, "value": 1}]})
    info = [rule_link(r, useed) for r in u["rules"]] + [x for x in (trait_link(t, useed) for t in u["traits"]) if x]
    info += sequela_rule_changes(u, info, useed)
    if info:
        entry["infoLinks"] = info
    if u["note"]:
        entry["comment"] = u["note"]
    # Prime Unit (not for Warlord / Lord of War / Fortification)
    if u["role"] not in ("Warlord", "Lord of War", "Fortification"):
        entry["entryLinks"].append({"name": "Prime Unit", "id": hid(useed + ":prime"), "hidden": False, "import": True, "targetId": PRIME_UNIT,
                                    "type": "selectionEntry",
                                    "entryLinks": [{"name": "Common Prime Benefits", "id": hid(useed + ":primecommon"), "hidden": False, "import": True,
                                                    "targetId": COMMON_PRIME, "type": "selectionEntryGroup"},
                                                   {"name": "Necron Prime Advantages", "id": hid(useed + ":primenec"), "hidden": False, "import": True,
                                                    "targetId": prime_group["id"], "type": "selectionEntryGroup"}]})
    if u["role"] == "High Command":
        entry["entryLinks"].append({"name": "High Command Detachment Choice", "id": hid(useed + ":hcchoice"), "hidden": False, "import": True,
                                    "targetId": HIGH_COMMAND_CHOICE, "type": "selectionEntryGroup"})
    if u.get("ctan"):
        entry["entryLinks"].append({"name": "Powers of the C'Tan", "id": hid(useed + ":ctan"), "hidden": False, "import": True,
                                    "targetId": ctan_entry["id"], "type": "selectionEntry",
                                    "constraints": [cons(hid(useed + ":ctanmin"), "min", 1), cons(hid(useed + ":ctanmax"), "max", 1)]})
    # unit-level purchases (per-unit costs)
    for o in u["options"]:
        if isinstance(o, dict) and o.get("kind") == "add" and o["unit_cost"]:
            for it, c in o["items"]:
                entry["entryLinks"].append(item_link(it, useed + ":unitopt", n_max=1, cost_v=c, display=f"{it} (whole unit)"))
    # Sequela upgrades at unit level
    reanimant, destroyer = "Reanimant" in u["traits"], "Destroyer" in u["traits"]
    command_role = u["role"] in ("High Command", "Command", "Warlord")
    if reanimant and not command_role:
        e = gated_seq_upgrade("Hyperspace Hunter Trait", 30, "Hypercrypt Legion", useed)
        e["infoLinks"] = [trait_link("Hyperspace Hunter", useed + "hh")]
        entry["selectionEntries"].append(e)
        if not any(r.startswith("Fear") for r in u["rules"]):
            entry["entryLinks"].append(gated_seq_upgrade("Charnel Displays", 10, "Mark of the Flayer", useed, item=True,
                                                               display="Charnel Displays (whole unit)"))
    if destroyer and not command_role:
        entry["entryLinks"].append(gated_seq_upgrade("Plasmacyte", 10, "Cult of Annihilation", useed, item=True))
    if u.get("awoken_phase_shifter"):
        # one dedicated shared upgrade, so the "one per army" limit counts only this Sequela option
        av_id = hid("item:phase-shifter-awoken-vaults")
        if av_id not in {x["id"] for x in SHARED_ENTRIES}:
            SHARED_ENTRIES.append({"name": "Phase Shifter (Awoken Vaults)", "id": av_id, "hidden": False, "import": True, "type": "upgrade",
                                   "publicationId": PUB_ID, "page": 93,
                                   "profiles": [wargear_profile("Phase Shifter", WARGEAR["Phase Shifter"], "awoken:")],
                                   "infoLinks": [trait_link("Phasing", "awoken")]})
        lk = {"name": "Phase Shifter (Awoken Vaults)", "id": hid(useed + ":avlink"), "hidden": True, "import": True, "targetId": av_id,
              "type": "selectionEntry", "costs": cost(40), "comment": "Aeonic Sequela: Awoken Vaults",
              "constraints": [cons(hid(useed + ":avmax"), "max", 1, shared=False),
                              cons(hid(useed + ":avroster"), "max", 1, scope="roster", includeChildForces=True, includeChildSelections=True)],
              "modifiers": [{"field": "hidden", "type": "set", "value": False, "conditions": [roster_has(SEQ_ID["Awoken Vaults"])]}]}
        entry["entryLinks"].append(lk)
    if u.get("requires_sequela"):
        entry.setdefault("modifiers", []).append({"field": "error", "type": "add",
                                                  "value": f"{u['name']} requires the {u['requires_sequela']} Aeonic Sequela.",
                                                  "conditions": [roster_has(SEQ_ID[u["requires_sequela"]], 1, "lessThan")]})
    for k in ("entryLinks", "selectionEntryGroups"):
        if not entry[k]:
            del entry[k]
    SHARED_ENTRIES.append(entry)

    # root link with battlefield role
    role = u["role"]
    link = {"name": u["name"], "id": hid("root:" + u["name"]), "hidden": False, "import": True, "targetId": uid, "type": "selectionEntry",
            "categoryLinks": [{"name": role, "id": hid("rootcat:" + u["name"]), "primary": True, "targetId": CATS[role]}]}
    cs, mods = [], []
    if u["unique"]:
        cs.append(cons(hid("root:" + u["name"] + ":unique"), "max", 1, scope="roster", includeChildForces=True, includeChildSelections=True))
    if u.get("zero_one"):
        cid = hid("root:" + u["name"] + ":01")
        cs.append(cons(cid, "max", 1, scope="roster", includeChildForces=True, includeChildSelections=True))
        mods.append({"field": cid, "type": "set", "value": -1, "conditions": [roster_has(SEQ_ID["The Symbiosis"])]})
    if u["name"] not in HORRORS_OF_OLD_UNITS:
        mods.append({"comment": "Horrors of Old: limited unit selection", "field": "hidden", "type": "set", "value": True,
                     "conditions": [roster_has(SEQ_ID["Horrors of Old"])]})
    if cs:
        link["constraints"] = cs
    if mods:
        link["modifiers"] = mods
    ROOT_LINKS.append((u, link))


for u in UNITS:
    build_unit(u)

# Army configuration root links
ROOT_EXTRA = [
    {"name": "Aeonic Sequelae", "id": hid("root:sequelae"), "hidden": False, "import": True, "targetId": seq_container["id"],
     "type": "selectionEntry", "categoryLinks": [{"name": "Army Configuration", "id": hid("rootcat:seq"), "primary": True, "targetId": ARMY_CONFIG_CAT}]},
    {"name": "Necron Army Rules", "id": hid("root:armyrules"), "hidden": False, "import": True, "targetId": army_rules["id"],
     "type": "selectionEntry", "categoryLinks": [{"name": "Army Configuration", "id": hid("rootcat:ar"), "primary": True, "targetId": ARMY_CONFIG_CAT}]},
]

# ----------------------------------------------------------------------------- catalogue
category_entries = [{"name": t, "id": trait_cat_id(t), "hidden": False} for t in TRAIT_CATS]
category_entries += [{"name": "C'Tan Model Type", "id": CTAN_CAT, "hidden": False},
                     {"name": "Knight Model Sub-Type (Necron)", "id": KNIGHT_CAT, "hidden": False}]

old_rev = 0
if OUT_PATH.exists():
    try:
        old_rev = int(load(OUT_PATH)["catalogue"].get("revision", 0))
    except Exception:
        old_rev = 0

catalogue = {
    "name": "Necrons (Xenologica)",
    "id": CAT_ID,
    "authorName": "IvRom201 / generated from Codex Xenologica – Necrons v1.5",
    "battleScribeVersion": 2.03,
    "gameSystemId": GS["id"],
    "gameSystemRevision": int(GS["revision"]) + 1,
    "library": False,
    "revision": old_rev + 1,
    "type": "catalogue",
    "xmlns": "http://www.battlescribe.net/schema/catalogueSchema",
    "publications": [{"id": PUB_ID, "name": "Codex Xenologica – Necrons (HH3) v1.5", "shortName": "Xenologica Necrons"}],
    "categoryEntries": category_entries,
    "catalogueLinks": [{"name": "Special Rules", "id": hid("catlink:sr"), "targetId": SPECIAL_RULES_LIB, "type": "catalogue", "importRootEntries": False},
                       {"name": "Traits", "id": hid("catlink:traits"), "targetId": "df17-7a05-0826-6e22", "type": "catalogue", "importRootEntries": False}],
    "entryLinks": [lk for _, lk in ROOT_LINKS] + ROOT_EXTRA,
    "sharedSelectionEntries": SHARED_ENTRIES,
    "sharedSelectionEntryGroups": SHARED_GROUPS,
    "sharedRules": sorted(SHARED_RULES.values(), key=lambda r: r["name"]),
    "sharedProfiles": SHARED_PROFILES,
}

# ----------------------------------------------------------------------------- GST patch
def walk(o):
    if isinstance(o, dict):
        yield o
        for v in o.values():
            yield from walk(v)
    elif isinstance(o, list):
        for v in o:
            yield from walk(v)


def faction_pair():
    return {"comment": "Necrons", "type": "and", "conditions": [
        {"childId": CAT_ID, "field": "selections", "scope": "primary-catalogue", "shared": True, "type": "instanceOf", "value": 1},
        {"childId": CAT_ID, "field": "selections", "scope": "parent", "shared": True, "type": "instanceOf", "value": 1}]}


def patch_visibility(gs):
    n = 0
    for d in walk(gs):
        if d.get("field") == "hidden" and d.get("value") is False and str(d.get("comment", "")).startswith("Visible to all factions"):
            if any(x.get("childId") == CAT_ID for x in walk(d)):
                continue
            cgs = d.setdefault("conditionGroups", [])
            orr = next((g for g in cgs if g.get("type") == "or"), None)
            if orr is None:
                orr = {"type": "or", "conditionGroups": []}
                cgs.append(orr)
            orr.setdefault("conditionGroups", []).append(faction_pair())
            n += 1
    return n


def slot(force, cat_name, mx):
    return {"name": cat_name, "id": hid(f"{force}:slot:{cat_name}"), "hidden": False, "targetId": CATS[cat_name],
            "constraints": [{"id": hid(f"{force}:slot:{cat_name}:max"), "field": "selections", "scope": "parent", "shared": True,
                             "type": "max", "value": mx}]}


def _logistical_benefits():
    cp = next(x for x in GS["sharedSelectionEntryGroups"] if x["id"] == COMMON_PRIME)
    lb = next(e for e in cp["selectionEntries"] if e["name"] == "Logistical Benefit")
    return {e["name"]: e["id"] for e in lb["selectionEntryGroups"][0]["selectionEntries"]}


LOGISTICAL_BENEFIT = _logistical_benefits()
DYNASTIC_ADVISORS = hid("prime:Dynastic Advisors")


def add_dynastic_advisors(command_link):
    mods = command_link.setdefault("modifiers", [])
    if any(m.get("comment") == "Necron Dynastic Advisors" for m in mods):
        return
    mods.append({"comment": "Necron Dynastic Advisors", "field": command_link["constraints"][0]["id"], "type": "increment", "value": 2,
                 "conditions": [{"childId": DYNASTIC_ADVISORS, "field": "selections", "includeChildSelections": True, "scope": "force",
                                 "shared": True, "type": "atLeast", "value": 1}]})


def make_force(name, kind, slots, description, requirement, sort_index):
    fname = f"{kind} - {name} (Necrons)"
    fixed, prime, flex, flex_prime = {}, {}, 0, 0
    for role, count, pc in slots:
        if role == "Flexible":
            flex += count
            flex_prime += pc
        else:
            fixed[role] = fixed.get(role, 0) + count
            if pc:
                prime[role] = prime.get(role, 0) + pc
    links = []
    total = sum(c for _, c, _ in slots)
    for role in ROLE_CATS:
        if role in ("Warlord", "Lord of War", "Fortification", "High Command"):
            continue
        mx = fixed.get(role, 0) + (flex if role in FLEX_ROLES else 0)
        if mx or role in fixed:
            links.append(slot(fname, role, mx))
        if role in PRIME_OF:
            pmx = prime.get(role, 0) + (flex_prime if role in FLEX_ROLES else 0)
            links.append(slot(fname, PRIME_OF[role], pmx))
    # Logistical Benefit (Common Prime Benefit): +1 slot of the chosen role, as in the core detachments
    have = {l["name"]: l for l in links}
    for lb_name, lb_id in LOGISTICAL_BENEFIT.items():
        role = lb_name.replace("LB - ", "")
        if role not in have:
            have[role] = slot(fname, role, 0)
            links.append(have[role])
        have[role].setdefault("modifiers", []).append({
            "field": have[role]["constraints"][0]["id"], "type": "increment", "value": 1,
            "conditions": [{"childId": lb_id, "field": "selections", "includeChildSelections": True, "scope": "force",
                            "shared": True, "type": "equalTo", "value": 1}]})
    # Dynastic Advisors (Necron Prime Advantage): +2 Command slots in a detachment with a Command Prime slot
    if "Command" in have and prime.get("Command"):
        add_dynastic_advisors(have["Command"])
    vis = {"comment": "Necrons only", "field": "hidden", "type": "set", "value": False, "conditionGroups": [faction_pair()]}
    if requirement:
        rk, rv = requirement
        if rk == "sequela":
            vis["conditions"] = [roster_has(SEQ_ID[rv])]
        elif rk == "trait_command":
            vis["conditions"] = [roster_has(trait_cat_id(rv))]
    mods = [vis]
    if flex:
        mods.append({"field": "error", "type": "add", "value": f"{name}: no more than {total} units may be selected (Flexible Slot).",
                     "conditions": [{"childId": "unit", "field": "selections", "scope": "force", "shared": True, "type": "greaterThan",
                                     "value": total, "includeChildSelections": False}]})
    comp = ", ".join(f"{c} {'Flexible' if r == 'Flexible' else r}{f' ({pc} Prime)' if pc else ''}" for r, c, pc in slots)
    return {
        "name": fname, "id": hid("force:" + name), "hidden": True, "sortIndex": sort_index,
        "categoryLinks": links,
        "costs": [{"name": "Point(s)", "typeId": POINTS, "value": 0}, {"name": "Asset Point(s)", "typeId": ASSET_POINTS, "value": 0},
                  {"name": "Reaction Point(s)", "typeId": REACTION_POINTS, "value": 0},
                  {"name": "Auxiliary Detachment(s)", "typeId": AUX_COST, "value": 1 if kind == "Auxiliary" else 0},
                  {"name": "Apex Detachment(s)", "typeId": APEX_COST, "value": 1 if kind == "Apex" else 0}],
        "modifiers": mods,
        "profiles": [{"name": fname, "id": hid("forceprofile:" + name), "hidden": False, "typeId": DETACHMENT_PROFILE,
                      "typeName": "Detachment Description",
                      "characteristics": [{"name": "Detachment Composition", "$text": comp + "\n" + description, "typeId": DETACHMENT_COMPOSITION}]}],
    }


def unit_traits(u):
    t = set(u["traits"])
    for m in u["models"]:
        t |= set(m.get("traits", []))
    if t & set(ARKANA):
        t.add("[Crypto-Arkana]")
    return t


def apply_restrictions(force_ids):
    """Hide catalogue root entries that a Necron detachment does not allow."""
    n = 0
    for name, kind, slots, desc, req, restr in DETACHMENTS:
        fid = force_ids[name]
        for rtype, role, val in restr:
            for u, link in ROOT_LINKS:
                urole = u["role"]
                if role and urole != role:
                    continue
                if rtype == "trait":
                    ok = val in unit_traits(u)
                else:
                    ok = u["name"] in val
                if ok:
                    continue
                link.setdefault("modifiers", []).append({
                    "comment": f"Necron detachment restriction: {name}", "field": "hidden", "type": "set", "value": True,
                    "conditions": [{"childId": fid, "field": "forces", "includeChildForces": False, "includeChildSelections": False,
                                    "scope": "ancestor", "shared": True, "type": "instanceOf", "value": 1}]})
                n += 1
    return n


def patch_gst():
    gs = GS
    # remove earlier Necron forces
    crusade = next(f for f in gs["forceEntries"] if f["name"] == "Crusade Force Organization Chart")
    children = crusade.setdefault("forceEntries", [])
    children[:] = [f for f in children if not f.get("name", "").endswith("(Necrons)")]
    vis = patch_visibility(gs)
    primary = next(f for f in children if f["name"] == "Crusade Primary Detachment")
    add_dynastic_advisors(next(c for c in primary["categoryLinks"] if c["name"] == "Command"))
    force_ids = {}
    for i, (name, kind, slots, desc, req, restr) in enumerate(DETACHMENTS):
        f = make_force(name, kind, slots, desc, req, 120 + i)
        children.append(f)
        force_ids[name] = f["id"]
    restr = apply_restrictions(force_ids)
    gs["revision"] = int(gs["revision"]) + 1
    return vis, len(force_ids), restr


def validate(doc, label):
    ids = {}
    for d in walk(doc):
        i = d.get("id")
        if not i or not isinstance(i, str):
            continue
        if i in ids:
            raise SystemExit(f"Duplicate id {i} in {label}: {ids[i]} / {d.get('name')}")
        ids[i] = d.get("name")
    return len(ids)


def main():
    vis, forces, restr = patch_gst()
    catalogue["gameSystemRevision"] = int(GS["revision"])
    out = {"catalogue": catalogue}
    n_cat = validate(out, "Necrons.json")
    n_gst = validate(GST_DOC, GST_PATH.name)
    OUT_PATH.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    GST_PATH.write_text(json.dumps(GST_DOC, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Necrons.json written: {len(UNITS)} units, {len(SHARED_ENTRIES)} shared entries, {len(SHARED_RULES)} rules, {n_cat} ids")
    print(f"GST patched: visibility modifiers {vis}, detachments {forces}, restriction modifiers {restr}, ids {n_gst}")
    for w in sorted(set(WARNINGS)):
        print("WARN", w)


if __name__ == "__main__":
    main()
