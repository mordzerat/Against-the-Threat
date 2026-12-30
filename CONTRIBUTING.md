# Contributing to Against the Threat

Bug reports, ideas, writing, artwork, loadouts and code are welcome. For a larger change, open an issue first so other contributors can coordinate with you.

## Before your first change

1. Read the [contributor agreement](CONTRIBUTOR-AGREEMENT.md). It transfers rights in your contribution to the project owner permanently. You receive credit and may keep using your own work.
2. If you agree, copy the example in [CONTRIBUTORS.md](CONTRIBUTORS.md) into the **Signed** section and fill in your name, GitHub account and date. Keep the agreement wording intact. Submit the line from your own account in your first pull request. It serves as your signature.
3. Check that the **Signature** job passes. It checks the contributor list in your pull request and on `main`.

## Report a bug

Include your Starsector and mod versions, other enabled mods, steps to reproduce, expected behavior and what happened. For combat issues, name the hull, fit, opposing fleet and whether a player or the AI flew the ship. For a crash, include the relevant lines of `starsector-core/starsector.log` after removing personal paths and identifying information.

## Check a change

Use the [installation instructions](README.md#installation) with a separate profile. This build targets Starsector 0.98.5a-RC10 and loads directly from the repository folder.

- For a hull or loadout change, check Screen and Aegis in refit, plus Overridden on ships eligible for Safety Overrides. Verify weapon groups, ordnance points, fighter bays and equipment availability.
- Fly the affected ship and watch the AI use it. Check firing arcs, engine positions, collisions and fighter launch paths where applicable.
- For a campaign change, check League availability and save and reload a disposable campaign.
- For balance changes, record both fleets, deployment points and results. Distinguish offline simulations from tests in Starsector.

### Loadout and campaign checks

With Python 3.10 or newer and JDK 17 on your path, run these commands from the root of a source checkout. Substitute the path to your own game installation.

```powershell
python -B tests/check_fits.py "C:\Program Files (x86)\Fractal Softworks\Starsector\starsector-core" --details
python -B tests/check_campaign.py "C:\Program Files (x86)\Fractal Softworks\Starsector\starsector-core"
```

The first check verifies mounts, weapon groups, OP budgets, wings and the League’s equipment pool. The second checks fleet roles, then uses the game’s military market and blueprint classes with simulated campaign state to verify purchase permissions, blueprint eligibility and learning. Confirm actual stock rotation and production in a separate campaign.

## Submit a pull request

Keep the change focused. Describe what changes for the player, the checks you ran and any remaining test gaps. Include before and after images for visible changes.

Name third-party material with its source and license. Identify work produced by AI tools. Reference installed game and mod resources instead of adding their files. Leave out credentials, local paths, saves, logs and personal settings.

Submit code through a pull request so the contributor agreement check can run. Use issues and comments for discussion.
