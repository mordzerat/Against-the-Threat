"""Audit Screen, Aegis and Overridden fits against a local Starsector installation (Python 3.10+)."""

import argparse
import csv
import json
import re
from collections import Counter
from functools import lru_cache
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DEM = {"dragon", "dragonpod", "gazer", "gazerpod", "gorgon", "gorgonpod", "hydra"}
# Stock fits use no skills or S-mods. Built-in hullmods cost no OP.
LIMITS = {
    "FRIGATE": ("cost_frigate", 10),
    "DESTROYER": ("cost_dest", 20),
    "CRUISER": ("cost_cruiser", 30),
    "CAPITAL_SHIP": ("cost_capital", 50),
}
FLEXIBLE = {
    "HYBRID": {"BALLISTIC", "ENERGY"},
    "COMPOSITE": {"BALLISTIC", "MISSILE"},
    "SYNERGY": {"ENERGY", "MISSILE"},
    "UNIVERSAL": {"BALLISTIC", "ENERGY", "MISSILE"},
}


def require(ok, problem):
    if not ok:
        raise ValueError(problem)


def unique(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, f"duplicate key {key}")
        result[key] = value
    return result


def read(path):
    return json.loads(path.read_bytes(), object_pairs_hook=unique)


def table(path):
    with path.open(encoding="cp1252", newline="") as stream:
        return unique((r["id"], r) for r in csv.DictReader(stream)
                      if r["id"] and not r["id"].startswith("#"))


def fields(path):
    # Stock data uses # comments, trailing commas and unquoted enum values.
    return re.sub(r"#.*", "", path.read_text(encoding="cp1252"))


@lru_cache(None)
def weapon_spec(core, wid):
    text = fields(core / "weapons" / f"{wid}.wpn")
    values = dict(re.findall(r'^\s*"(id|size|type)"\s*:\s*"(\w+)"', text, re.M))
    require(values["id"] == wid, f"{wid}.wpn ID mismatch")
    return values["type"], values["size"]


def available(core, data, group, key, items):
    # Merge explicit IDs and faction tags for the League's autofit pool.
    rel = "world/factions/persean_league.faction"
    section = re.search(rf'"{group}"\s*:\s*\{{([^}}]*)\}}', fields(core / rel))
    require(section, f"missing {group} in {rel}")
    extra = read(data / rel).get(group, {})

    def entries(name):
        values = re.search(rf'"{name}"\s*:\s*\[([^\]]*)\]', section[1])
        return set(re.findall(r'"(\w+)"', values[1])) | set(extra.get(name, []))

    ids, tags = entries(key), entries("tags")
    return ids | {k for k, row in items.items() if tags.intersection(map(str.strip, row["tags"].split(",")))}


def can_override(spec, fitted=()):
    # Match data/hullmods/SafetyOverrides.java, including its check for built-in Flux Shunt.
    mods = set(spec.get("builtInMods", [])) | set(fitted)
    return (spec["hullSize"] != "CAPITAL_SHIP" and "fluxshunt" not in mods
            and ("civgrade" not in mods or "militarized_subsystems" in mods))


def check_variant(core, v, spec, row, weapons, wings, mods, pool):
    cost, limit = LIMITS[spec["hullSize"]]
    vents, caps = v["fluxVents"], v["fluxCapacitors"]
    require(all(type(n) is int and 0 <= n <= limit for n in (vents, caps)), f"flux allocation outside 0..{limit}")
    require(not v.get("permaMods") and not v.get("sMods"), "unexpected permanent upgrades")
    builtins = spec.get("builtInMods", [])
    installed = builtins + v["hullMods"]
    require(len(set(installed)) == len(installed), "duplicate hullmod")
    require(set(installed) <= mods.keys(), f"unknown hullmods {set(installed) - mods.keys()}")
    require(set(v["hullMods"]) <= pool["mods"], f"League lacks {set(v['hullMods']) - pool['mods']}")
    require("safetyoverrides" not in builtins, "Safety Overrides must be removable")
    if v["displayName"] == "Overridden":
        require("safetyoverrides" in v["hullMods"], "missing Safety Overrides")
        require(can_override(spec, v["hullMods"]), "incompatible with Safety Overrides")
    else:
        require("safetyoverrides" not in installed, "Safety Overrides belongs only on Overridden fits")
    op = vents + caps + sum(int(mods[m][cost]) for m in v["hullMods"])

    slots = unique((s["id"], s) for s in spec["weaponSlots"])
    mounts = {k for k, s in slots.items() if s["type"] != "LAUNCH_BAY"}
    air = v.get("wings", [])
    require(len(air) == len(slots) - len(mounts) == int(row["fighter bays"] or 0), "wing/bay mismatch")
    require(set(air) <= pool["wings"], f"League lacks {set(air) - pool['wings']}")
    op += sum(int(wings[w]["op cost"]) for w in air)

    groups = v["weaponGroups"]
    require(1 <= len(groups) <= 7, f"expected 1 to 7 weapon groups, got {len(groups)}")
    for g in groups:
        require(g["weapons"] and g["mode"] in {"LINKED", "ALTERNATING"}
                and type(g["autofire"]) is bool, "invalid weapon group")
    fitted = unique(pair for g in groups for pair in g["weapons"].items())
    require(fitted.keys() == mounts, f"unfilled or extra mounts {mounts ^ fitted.keys()}")
    require(set(fitted.values()) <= pool["weapons"], f"League lacks {set(fitted.values()) - pool['weapons']}")
    missiles = Counter()
    reloadable = False
    for sid, wid in fitted.items():
        slot = slots[sid]
        kind, size = weapon_spec(core, wid)
        fits = kind in FLEXIBLE.get(slot["type"], {slot["type"]})
        require(fits and size == slot["size"], f"{wid} in {sid} expected {slot['size']} {slot['type']}")
        op += int(weapons[wid]["OPs"])
        if kind == "MISSILE":
            missiles[wid] += 1
            # MissileAutoloader.isAffected excludes flexible mounts and self-replenishing weapons.
            weapon = weapons[wid]
            tags = {tag.strip() for tag in weapon["tags"].split(",")}
            if (slot["type"] == "MISSILE" and size == "SMALL" and float(weapon["ammo"] or 0) > 0
                    and float(weapon["ammo/sec"] or 0) <= 0 and "no_reload" not in tags):
                reloadable = True
    require("missile_autoloader" not in installed or reloadable, "autoloader has no eligible small missile")
    for i, g in enumerate(groups, 1):
        kinds = set(g["weapons"].values())
        require(not kinds.intersection(missiles) or len(kinds) == 1, f"mixed missile group {i}: {sorted(kinds)}")
        if v["displayName"] == "Aegis" and kinds & {"dragon", "dragonpod"}:
            require("missleracks" in installed, "Dragonfire requires Expanded Missile Racks")
            require(not g["autofire"], f"Dragonfire group {i} requires manual control")
    budget = int(row["ordnance points"])
    require(op <= budget, f"spent {op} of {budget} OP")
    return op, budget, missiles


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("core", type=Path, help="Path to starsector-core")
    parser.add_argument("--mod", type=Path, default=ROOT, help="Mod root, including an extracted release")
    parser.add_argument("--details", action="store_true", help="Show OP and launchers for each variant")
    args = parser.parse_args()
    core, data = args.core / "data", args.mod / "data"
    ships = table(data / "hulls/ship_data.csv")
    systems = table(core / "shipsystems/ship_systems.csv")
    weapons = table(core / "weapons/weapon_data.csv")
    wings = table(core / "hulls/wing_data.csv")
    mods = table(core / "hullmods/hull_mods.csv") | table(data / "hullmods/hull_mods.csv")
    pool = {
        "weapons": available(core, data, "knownWeapons", "weapons", weapons),
        "wings": available(core, data, "knownFighters", "fighters", wings),
        "mods": available(core, data, "knownHullMods", "hullMods", mods),
    }
    specs = {hid: read(data / "hulls" / f"{hid}.ship") for hid in ships}
    expected = {hid + suffix for hid in ships for suffix in ("_Screen", "_Aegis")}
    expected.update(hid + "_Overridden" for hid, spec in specs.items() if can_override(spec))
    files = sorted((data / "variants").rglob("*.variant"))
    require(len(ships) == 30 and len(expected) == 70, "expected 30 ships, 10 eligible for Safety Overrides")
    require(len(files) == len(expected) and {p.stem for p in files} == expected,
            f"expected {len(expected)} stock fits, mismatches: {sorted(expected ^ {p.stem for p in files})}")
    missiles, hulls, variants = Counter(), set(), set()
    for path in files:
        try:
            v = read(path)
            hid = v["hullId"]
            spec, row = specs[hid], ships[hid]
            require(spec["hullId"] == hid == path.parent.name and v["variantId"] == path.stem
                    and path.stem == hid + "_" + v["displayName"] and v["goalVariant"] is True, "ID or goal mismatch")
            codex = hid + ("_Aegis" if hid == "platt_goshawk" else "_Screen")
            require(row["codex variant id"] == codex, f"codex does not reference {codex}")
            require(row["system id"] in systems, f"unknown system {row['system id']}")
            used, budget, launchers = check_variant(core, v, spec, row, weapons, wings, mods, pool)
            if path.stem == "platt_goshawk_Aegis":
                slot = {s["id"]: s for s in spec["weaponSlots"]}["WS 003"]
                require((slot["size"], slot["type"], slot["mount"]) == ("MEDIUM", "COMPOSITE", "HARDPOINT"),
                        "Goshawk needs the starboard medium composite hardpoint")
                require(any(g["weapons"] == {"WS 003": "dragon"} for g in v["weaponGroups"])
                        and launchers == {"dragon": 1, "gazer": 1, "gorgon": 1},
                        "expected Dragonfire on WS 003 plus one Gazer and one Gorgon")
                require(row["system id"] == "fastmissileracks" and v["wings"] == ["claw_wing"],
                        "expected Fast Missile Racks and a Claw wing")
            if v["displayName"] in {"Aegis", "Overridden"}:
                require(launchers.keys() & DEM, "missing League DEM launcher")
        except (ValueError, KeyError, OSError, TypeError) as exc:
            raise SystemExit(f"{path.stem} failed: {exc}") from exc
        if args.details:
            print(f"{path.stem:28} {used:3}/{budget:3} OP   " + " ".join(launchers.elements()))
        missiles.update(launchers)
        if launchers.keys() & DEM:
            hulls.add(hid)
            variants.add(path.stem)
    print(f"PASS {len(files)} fits on {len(ships)} ships. DEM on {len(hulls)} hulls, "
          f"{len(variants)} fits, {sum(missiles[k] for k in DEM)}/{missiles.total()} missile mounts.")
    print("  ".join(f"{k} {missiles[k]}" for k in sorted(DEM)))


if __name__ == "__main__":
    main()
