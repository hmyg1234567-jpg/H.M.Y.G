# H.M.Y.G — QA Status Tracker

Branch session work: branch `arena/ae4cd046-h-m-y-g` (GitHub repo `hmyg1234567-jpg/H.M.Y.G`).

## Approved (19) — in `HMYG_APPROVED_MODS_ARCHIVE_V2.zip` (Google Drive, per master prompt)
disguise 5.0.0, electricity 1.1.0, elevator 5.0.0, emergency 5.0.0, farm 6.0.0, food 2.0.0,
football 5.0.0, furniture 2.1.1, garage_door 5.1.0, gas 1.0.0, hitman 4.2.0, micro 5.3.1,
produce 1.0.0, robotdog 4.0.0, rocket_jetpack 3.1.0, tactical_backpack 4.3.0,
vein_timber 3.0.0 (#45), wardrobe 2.1.0, water 1.1.0.
Skipped/deleted by user: #44 hmyg_vein_magnet (do not reinstall).

## In progress (this session)
| # | Mod | Version | Status | Evidence |
|---|-----|---------|--------|----------|
| 46 | hmyg_waystone_pad | 3.0.0 | ✅ APPROVED by user (no code change) | `work/46_waystone/REPORT_46_waystone_pad.html` |
| 47 | hmyg_world_farms | 3.0.1 (fixed) | PASS — awaiting user approval | `work/47_world_farms/REPORT_47_world_farms.html` |

## Remaining queue (in order)
47 hmyg_world_farms 3.0.0 · 48 problem_recorder 3.0.0 · 49 steves_past_beacons 3.0.0 ·
50 steves_past_clean_world 3.0.0 · 51 steves_past_journal 3.0.0 · 52 steves_past_relics 3.0.0 ·
53 steves_past_structures 3.0.0 · 54 steves_past_witnesses 3.0.0 ·
Final: combined compatibility run of all approved mods in Forge 1.16.5 + max-compression ZIP (level 9) + Drive upload + final report.

## Environment method (fresh sandbox, no Xvfb client)
- Java 8u181 + Forge 1.16.5-36.2.22 dedicated server obtained via GitHub (codeload) / npm mirrors;
  official download hosts (Adoptium/Mojang/Forge maven/apt) are blocked in this sandbox.
- Runtime QA = dedicated server boot + temporary harness mod (deleted after test).
- Client-only render code verified statically (SRG refs vs patched runtime jars); no in-game screenshots/video fabricated.
- Reusable tools: `work/46_waystone/qa/verify_refs.py`, `check_assets.py`, `run_server_qa.sh`, harness source pattern.
