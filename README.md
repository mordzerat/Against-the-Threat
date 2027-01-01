# Against the Threat

**[Download v1.2.2 (ZIP)](https://github.com/mordzerat/Against-the-Threat/releases/download/v1.2.2/Against-the-Threat-v1.2.2.zip)** · [Release notes](https://github.com/mordzerat/Against-the-Threat/releases/tag/v1.2.2)

**[Starsector 0.98.5a-RC10](https://fractalsoftworks.com/) · Standalone · No required mods**

**Against the Threat** adds **30 non-phase ships and 70 stock loadouts** to the Persean League. Put a Ravelin alongside your flagship to intercept missiles, send an Akontion’s salvo over the front line or bring a Talos siege titan into station range.

The League built its older midline fleet to fight the Hegemony. Then its captains met the Threat and watched the enemy build replacements while the battle was still underway. The yards needed escorts to hold back the swarm and strike ships to reach its source. In this mod’s story, the League has already made contact. You can find the ships before you encounter the Threat yourself.

## Recommended companions

For a broader **Persean League** campaign, enable both companions alongside Against the Threat. Each of the three mods works on its own or in any combination.

- **[Persean League Additions](https://github.com/mordzerat/Persean-League-Additions/releases)** is the other program the yards launched after first contact. It adds ten specialist ships and fifteen missions. Try a Ravelin escorting the Culverin while the battleship turns to line up its keel gun.
- **[Navies of the Persean League](https://github.com/mordzerat/Navies-of-the-Persean-League/releases)** gives nine regional commands their own patrol names, doctrines and ship preferences. Madeira favors the Goshawk and Ravelin, while Salamanca favors the Xiphos. Look for new patrols and hail their captains to learn whose colors they fly. They share League standing and use existing patrol routes.

## Installation

**v1.2.2** works with the in-game Version Checker in [LunaLib](https://github.com/Lukas22041/LunaLib), which tells you when an update is out. LunaLib is optional. All 30 ships, 70 loadouts and gameplay effects are unchanged from v1.2.0. If you are updating from v1.2.0 or older, replace the old folder so Starsector cannot also load the previous loose script.

1. Close Starsector and back up your saves. Download the mod ZIP from the [latest release](https://github.com/mordzerat/Against-the-Threat/releases/latest).
2. If updating, move the previous mod folder out of `mods` first to avoid leaving obsolete files behind. Extract `PL_AgainstTheThreat` into Starsector’s `mods` directory. Check that `mods/PL_AgainstTheThreat/mod_info.json` exists.
3. Enable **Against the Threat** in the launcher. Install each optional companion in its own folder and enable it separately.

**Updating from v1, v1.1.0 or v1.1.1** preserves all 29 earlier hull IDs and 67 loadout IDs. Keep your save backup and [previous release](https://github.com/mordzerat/Against-the-Threat/releases) until you’ve checked your fleet. Keep the mod enabled for saves that use its ships.

## Getting the ships

All 30 ships can serve in League fleets. To **buy one**, take a Persean League commission and visit a League military market. Stock rotates. Your standing with the League determines which ships you can buy.

| Minimum standing | Ships |
| --- | --- |
| Welcoming | Galene, Pheron, Ravelin, Xiphos |
| Friendly | Akontion, Goshawk, Ithaca |
| Cooperative | The other 23 ships, including every capital |

To **build one without a commission**, look for its individual blueprint in the Sector’s rare blueprint pool while exploring. Learn the blueprint and order the ship through colony production.

## Choosing a loadout

**The Goshawk** joins the fleet in v1.2.0. This patrol cruiser costs 15 deployment points (DP) and carries one fighter wing on its port flight deck. The medium composite hardpoint to starboard takes a ballistic weapon or a missile launcher. The Aegis fit pairs a Claw wing with four Dragonfires, eight Gorgons and twelve Gazers. Use **Fast Missile Racks** after firing to bring the launchers back into action sooner.

Every ship has **Screen** and **Aegis** fits. Ten also have **Overridden**.

- **Screen** protects the fleet with point defense and overlapping fields of fire.
- **Aegis** pairs supporting guns with the League’s **directed energy munitions (DEMs)**. These missiles fire beams near the target. Smaller ships use Gorgons and Gazers to harass escorts. Heavier ships can launch Hydras around a target’s flanks or hit it with Dragonfire torpedoes.
- **Overridden** uses [Safety Overrides](https://starsector.wiki.gg/wiki/Safety_Overrides) for short, close-range engagements. It doubles flux dissipation and keeps the engine boost active under fire. Gun range and peak performance time drop, and the ship cannot vent manually. Hardened Subsystems helps extend the attack window. Expect higher crew losses and double crew pay.

Overridden is available on **Akontion, Antaion, Galene, Goshawk, Halcyon, Ithaca, Myrina, Pheron, Ravelin and Xiphos**. Capital ships and the Leonidas cruiser with its built-in Flux Shunt cannot mount Safety Overrides.

On the 19 Aegis fits that carry Dragonfire, the torpedoes have a separate manual firing group and Expanded Missile Racks. Keep the target’s shields under pressure with kinetic fire, then launch as its flux climbs.

The **Galene** and **Halcyon** Aegis fits use a Defensive Targeting Array. Their fighters stay close to intercept incoming missiles and hostile wings. Choose Screen on these two carriers if you want to send their fighters farther afield.

**League Impact Baffles** are built into the Ravelin, Pheron, Myrina, Antaion, Akontion and Leonidas. Their shields take 25% less kinetic damage and their armor and hull take 15% less missile damage. Watch out for beams, which deal 12% more damage to these shields.

## Persean League fleet

[![All 30 Persean League ships at the same scale, grouped by class and labeled with their names and deployment costs.](Promotional/persean-league-preview.jpg)](Promotional/persean-league.png)

[Open the full-size sprite sheet](Promotional/persean-league.png) (PNG, 3,696 × 3,640) to compare all four destroyers, seven cruisers and nineteen capital ships at game scale.

## Other factions

This release adds ships only to the **Persean League**. Ships for the Hegemony, Tri-Tachyon, Sindrian Diktat, Luddic Church, Luddic Path, Independents and Pirates are still in development.

<details>
<summary>Tri-Tachyon art preview · five designs in progress</summary>

Crescent, Manta, Lance, Halo and Fork are sprite studies. They are not playable in v1.2.2.

[![Five Tri-Tachyon ship designs with their new engine banks](Promotional/tri-tachyon-studies.png)](Promotional/tri-tachyon-studies.png)

</details>

## Contributing

The ZIP includes the compiled hullmod and its source under `src/`. To rebuild, put JDK 17 on your PATH and run `python build.py "/path/to/starsector-core"` with Python 3.10 or newer from the mod folder. Use the game directory containing `starfarer.api.jar`. The script rebuilds the JAR and writes the install ZIP and its SHA-256 checksum to `release/`.

For bug reports, balance feedback and testing instructions, see the [contribution guide](CONTRIBUTING.md). Before your first pull request, read the [contributor agreement](CONTRIBUTOR-AGREEMENT.md) and follow the signing instructions in the [contributor list](CONTRIBUTORS.md).

## Credits and license

Copyright (C) 2026 mordzerat.

Against the Threat is an unofficial Starsector mod. The ship artwork incorporates elements from Starsector. Starsector and its assets belong to Fractal Softworks.

Against the Threat is distributed under the [GNU Affero General Public License, version 3](LICENSE). See [NOTICE.md](NOTICE.md) for the additional terms and permission to distribute the mod in combination with Starsector.
