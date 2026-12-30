"""Run with Python 3.10+ and a JDK 17+ against a local Starsector installation."""

import argparse
import csv
import json
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WELCOMING = {"platt_galene", "platt_pheron", "platt_ravelin", "platt_xiphos"}
FRIENDLY = {"platt_akontion", "platt_goshawk", "platt_ithaca"}


def read(path):
    return json.loads(path.read_bytes())


def records(data):
    factions = data / "world/factions"
    with (data / "hulls/ship_data.csv").open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))
    ids = {row["id"] for row in rows}
    known = read(factions / "persean_league.faction")["knownShips"]["hulls"]
    assert len(ids) == len(rows) == len(known) == 30 and ids == set(known)
    assert WELCOMING | FRIENDLY <= ids
    specs = {hid: read(data / "hulls" / (hid + ".ship")) for hid in ids}
    fits = {hid: ["Screen", "Aegis"] for hid in ids}
    for hid, spec in specs.items():
        mods = spec.get("builtInMods", [])
        if (spec["hullSize"] != "CAPITAL_SHIP" and "fluxshunt" not in mods
                and ("civgrade" not in mods or "militarized_subsystems" in mods)):
            fits[hid].append("Overridden")
    expected = {hid + "_" + name for hid, names in fits.items() for name in names}
    files = [p.stem for p in (data / "variants").rglob("*.variant")]
    assert len(files) == len(expected) == 70 and set(files) == expected, "expected 30 Screen, 30 Aegis and 10 Overridden"
    roles = read(factions / "default_ship_roles.json")
    used = [vid for group in roles.values() for vid in group]
    assert len(used) == len(expected) and set(used) == expected, "expected one role per fit"
    assert all(weight > 0 for group in roles.values() for weight in group.values())
    for row in rows:
        hid = row["id"]
        spec = specs[hid]
        assert spec["hullId"] == hid and None not in row, hid
        assert {t.strip() for t in row["tags"].split(",")} == {"rare_bp", "req_military"}, hid
        assert row["codex variant id"] == hid + ("_Aegis" if hid == "platt_goshawk" else "_Screen"), hid
        # The Goshawk's single flight deck supports a combat cruiser.
        carrier = "CARRIER" in {hint.strip() for hint in row["hints"].split(",")}
        assert carrier == (int(row["fighter bays"] or 0) > 0 and hid != "platt_goshawk"), hid
        role = {"DESTROYER": "carrierSmall" if carrier else "combatMedium",
                "CRUISER": "carrierMedium" if carrier else "combatLarge",
                "CAPITAL_SHIP": "carrierLarge" if carrier else "combatCapital"}[spec["hullSize"]]
        for fit in fits[hid]:
            vid = hid + "_" + fit
            variant = read(data / "variants" / hid / (vid + ".variant"))
            assert variant["variantId"] == vid and variant["hullId"] == hid, vid
            assert variant["goalVariant"] is True and variant["displayName"] == fit, vid
            assert vid in roles[role], f"{vid} should use {role}"
        rep = "WELCOMING" if hid in WELCOMING else "FRIENDLY" if hid in FRIENDLY else "COOPERATIVE"
        yield "\t".join((hid, spec["hullSize"], row["fleet pts"], row["tags"], row["rarity"] or "1", rep))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("core", type=Path, help="Path to starsector-core")
    parser.add_argument("--mod", type=Path, default=ROOT, help="Mod root, including an extracted release")
    parser.add_argument("--java", default="java", help="JDK java executable")
    args = parser.parse_args()
    core = args.core.resolve()
    faction = (core / "data/world/factions/persean_league.faction").read_text(encoding="cp1252")
    assert re.search(r'"offersCommissions"\s*:\s*true', faction)
    pools = {"blueprints", "blueprints_low", "blueprints_guaranteed", "ship_bp"}
    with (core / "data/campaign/procgen/drop_groups.csv").open(encoding="cp1252", newline="") as stream:
        filters = {r["group"]: r["commodity"].split(":", 1)[1] for r in csv.DictReader(stream)
                   if r["group"] in pools and r["commodity"].startswith("item_ship_bp:")
                   and "rare_bp" in r["commodity"] and float(r["freq"]) > 0}
    assert filters.keys() == pools
    payload = "\n".join(records(args.mod / "data")) + "\n"
    subprocess.run([args.java, "-Xmx256m", "-Djava.awt.headless=true", "-cp", str(core / "*"),
                    "tests/CampaignAccess.java", *filters.values()],
                   input=payload, cwd=ROOT, text=True, check=True)


if __name__ == "__main__":
    main()
