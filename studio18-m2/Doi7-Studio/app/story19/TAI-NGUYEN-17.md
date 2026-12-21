# Avalon-17 resources in the 100-stage story game

Goal (SP Boss, 2026-12-21): use 100% of the old Avalon resources. This ledger tracks each one.
Who does what: Claude wires the engine and framework. Đội Studio supplies content through keyed jobs. Every new job runs on the stub/oracle harness first, then on SPBoss.

| Old resource | What it holds | Status | Next step | Owner |
|---|---|---|---|---|
| art/units.png | 26 unit frames: Cai, 12 monster families, NPCs, chest, bell | IN, sprites + skeleton | done | Claude |
| art/boss.png | 10 royal boss frames | IN, skeleton with royal halo | done | Claude |
| art/fields.png | 4 painted field cells | IN, one per chapter | done | Claude |
| art/cover.png | cover painting | IN, menu background | done | Claude |
| THE-GIOI.json maps | 100 maps: hp, damage, speed, seed | IN, per-stage difficulty | done | Claude |
| THE-GIOI.json design | G06Rig/S06Rig rig tuning | IN, read by the skeleton | done | Claude |
| src/rig.js + pose.js + draw.js | cutout skeleton: walk, wind-up, strike, recoil, death | IN (phase 1) | crews come from team picks | Claude + H10/N11/B12/G06/S06 |
| motion crews (TEAM17 G06/S06/H10/N11/B12) | scarf/stance/follow, gait/glow/cast, regalia/poise/finish, trail/mark/banner, stride/flap/windup | defaults | team job "crew": pick from the Avalon-17 value lists | H10, N11, B12, G06, S06 |
| art/gear.png + src/bag.js + bag.css | 20 relics and materials, item art, lore, bag screen | TODO phase 2 | add a bag to the story game; item lore is a team job | Claude + G04/S04 |
| src/skills.js | kit, forge, 20 relic weapons, spells, combos, boss counters | TODO phase 2 | the smith uses the forge; relics drop on stage clears | Claude |
| src/loot.js | first-kill drops: XP orb 12%, herb 5% | TODO phase 2 | drops on monster kills | Claude |
| 132 seals per map | seal positions per stage | TODO phase 3 | seals in hunting grounds as an optional goal | Claude |
| src/story.js | saga, finale names, last words | TODO phase 3 | ending after chapter 10 | Claude + G05/S05 |
| src/language.js + world_en.js | vi/en dictionary and switch | TODO phase 3 | language button in the menu | Claude + D13 |
| src/view.js audio (tone, chime) | bell sounds | TODO phase 3 | sounds on hit, chime, boss down | Claude |
| src/base.js, G03.js, S03.js | revive timer, boss phase rule, cadence, upgrade cost | TODO phase 3 | reuse in core where they fit | Claude |
