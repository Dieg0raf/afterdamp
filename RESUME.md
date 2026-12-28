# AFTERDAMP: where things are

**Version 2, 27 Dec 2026.** Diego rejected the first cut on realism and on story order. This version is Blender and code only, objects and places instead of people, oldest to newest, with a narrator. Story: `STORY.md`. Narration: `NARRATION.md`.

| What | Where |
| --- | --- |
| Shots, on-screen words, narration, timing | `work/v_edl.py` (the one list everything reads) |
| Scenes | `work/v_old.py` (river, 1851, 1876 town), `v_mine.py`, `v_now.py` (1980 to 2023), `v_syc.py` (2024, today). Shared: `v_kit.py`, `v_land.py`. They reuse the older `ad_*.py` |
| Real place data | `work/geo/`: elevation (`dem.npz`), aerial photo (`town.jpg`), river (`water.png`) |
| Voice | `work/tts/` |
| Facts and sources | `work/docs/FACTS.md` |
| First cut, rejected | `preview-rough.mp4` and `stills/` |

## Rules for this Mac
- Render only on a charger, with the battery guard. On battery, stop at 30%.
- One graphics job at a time. AI picture and video tools are not used; what was downloaded for them is in `work/dl/ai` and `work/venv_ai`, `work/venv_img`, untouched.

## State
Updated 27 Dec 2026, about 14:20.

- **Every shot has been looked at and fixed** from sample frames. **Rough full cut with sound:** `preview-v2.mp4` (older, wobbles).
- **Quality: 1920x804, 64 samples (c7 at 48). Measured 7 to 19 s a frame.** 3746 frames is about 11 to 13 hours in all.
- **Full render running** into `frames2/`, in blocks of up to 2 hours; run `render_v2.sh` again to go on. Finished and reviewed: b2 c8 d3 d4 s10 y1. Rendering again with fixes: a1 k3 m6 (with m7) m9 c7 s11. Then the rest.
- **Story check** (fresh helper, 51 frames in order): every chapter and the meaning of "afterdamp" understood. Its wording fixes are in.
- **Outside check of 12 finished stills:** best to worst d4 s10 b2 d3 c8 k3 s11 a1 m9 m7. Changed because of it:
  - m6 and m7 are now one take: a hanging lamp in focus, the blast far behind it, then the fire arrives (`m7` reads frames 73 to 164 of `m6`; `ALIAS` in `v_edl.py`). The old wide blast is in `v_mine_wide.py`, frames in `frames_old/m7_wide`.
  - m9 and the near ground in the mine use scanned stones. s11: the body lies flat, and the shot is shorter (64 frames; s12 is 170).
  - Cars have clear coat and dirty plates. a1: lamps vary in size and brightness. k3: one lit door instead of three alike.
  - Earlier versions of these frames are in `frames_old/`.
- **Second outside check** (9 stills, how sure it was that they are computer-made): d4 55%, y1 75, m7 78, m9 82, s11 88 to 92, m6 90, c7 97. For scale, a frame of AFTER YOU got 97. What changed because of it:
  - Lamp flames (`wick2` in `v_kit.py`) are a flat-wick tongue instead of a round icon; m6 has a thin haze and dark solid metal; mine ground and stones are duller, with less dust.
  - **c7 is a new shot:** low over the water behind two old dock posts and reeds, which are sharp; the burning row is out of focus and runs out of the top of the frame. Flame cards now fade on every side (`firemat`), so no straight cut edges.
  - **s7, s8, s9, s11 use a wide-open lens** (f/1.4). s11 is sharp on the moving car and the fall behind it is soft; s7 and s9 are sharp on the road by the lens.
  - `fire` in `ad_grade.py` is warmer (gold, not pink).
- **Third outside check, set A** (10 stills, answer key in `work/cache/set6_key.json`): b3 65%, s11 74, k3 75, s7 80, c7 83, c5 88, k7 92, r2 93, h2 94, m5 96. Fixed after it, seen in test frames, not yet judged again:
  - Mine: rock and wood darker and greyer, less haze, ties partly buried. Road by the lens (`nearroad` in `v_syc.py`): stones, cracks, chipped paint, leaves. Cars mirror cloud and branches (`overhead`); the moving car has no front plate.
  - c7: a loose rope end instead of a taut rope, roof flames start inside the roofs, firelight on the posts. c5: domed glass with a window in it. b3: hand-written, bowed card with old tape. h2 and k7: far less haze. r2: matte earth, half-buried stones, coals and ash. k3: round chipped lamp base, pipes, vents and roof units on the school.
- **Third outside check, set B:** s9 70%, b2 78, a1 82, k8 85, c6 86, s12 90, p2 92, k6 93, m8 95 (old version), h3 97. Fixed after it, seen in test frames, not yet judged again:
  - a1: lamps, ground and water are separated at cut time (`dark_between` in `v_edit.py`), with lamp reflections below one smooth shoreline (`shoreline`, moves under 1 px a frame). k8: real towers and uneven, partly dead lamps. h3: softer lens, basketball grain. k6: maple floor, things left behind. s12: the phone lies on real road. p2: worn table, plainer lock screen. c6: copper pot in focus. s9: street lamp by the lens.
  - `drift` in `v_edit.py`: slow, patchy fog added at cut time to eleven shots.
  - b2: only the light's hard right edge is left.
- `work/one.sh "module shot frame" ...` makes quick test frames and pauses the big render meanwhile; `gt.py` grades them; `mkset.py` writes frames as the film shows them, without words.
  - Old versions of the code are in `work/cache/*_before*.py`, old frames in `frames_old/`.
- **Second round on the fixed shots, set Q** (11 full-quality stills, key in `work/cache/round2_key.json`): s7 65%, c5 75, m6 78, k8 80, k7 82, p2 85, s12 88, m5 90, k6 93, r2 94, h2 95. The helper said s7, m6 and c5 would pass in a moving film. Because of it:
  - **Three shots replaced with simpler ones** (failed twice): r2 is now low over the water behind sharp tules, with a soft boat and a far fire; h2 is a front door lock and chain with torchlight behind pebbled glass (`frontdoor` in `v_now.py`; the chain shivers on the knocks in `v_audio.py`); k6 is a dark gym with one open door and a new ball (`ball`). Test frames: `stills/r2_new.png`, `h2_new.png`, `k6_new.png`.
  - Fixed: thinner phones, a real impact crack, grey road stones (`gritmat`), visible lamp arms (`cobra` in `ad_syc.py`), straighter mine timbers.
  - Set P: s9 65%, c7 70, k3 78, b2 80, b3 80, s11 82, m9 85, c6 85, h3 88, m8 92, a1 93 computer-made.
- **After set P (27 Dec afternoon):**
  - a1 failed twice, so it is a new shot: old fence post and barbed wire near the lens, the real city behind it. Two steps: `v_hill.py` (Blender, clear background) and `v_city.py` (real lamp positions from OpenStreetMap drawn as lens discs, seen from the hill near the old mines). Run both with `a1_make.sh`. DONE, 186 frames, no pops.
  - m8 failed twice, so it is a new shot: a dropped pick in focus, four lamps dying behind it.
  - Lamp flames are glowing gas now, not a solid shape (`wick2` in `v_kit.py`).
  - h3: worn sign (`v_sign.py`), no blue window, steadier fog. s11: windscreen shows dull cloud, no stripes. b3: tape goes over the edge onto the box, card curls. k3: bays full length, wheel stops centred, no gaps between buildings. c6: pot and basket lie flat, clothes come from a cloth simulation (`v_drop.py`, saved in `cache/drop_*.npz`).
  - Grain is about 40% weaker in all shots (`grain()` in `ad_grade.py`).
- **Set 3 (27 Dec 14:40, key in `work/cache/round3_key.txt`), chance computer-made:** c6 45%, m8 52, m9 58, k6 62, h3 66, h2 68, b3 72, a1 74, s11 77, r2 80, k3 88. Changed after it (seen in test frames only):
  - r2: reeds bend, real drooping seed heads, smaller fire. m8: the pick lies on the stones. m9: pointed flame, lamp top just visible. h2: worn paint, bigger glass pebbles. k6: bigger pebbles on the ball, floor contact in frame. s11: the fallen figure lies at an angle, so limbs show. b3: folded card with fibres, covers the strap end. h3: uneven dirt, worn post. a1: oats darker, stems thicker.
  - k3 is a new shot (`v_lot.py`): a broken concrete wheel stop in focus, one lamp and slow red and blue light far behind. The old wide view is still in `ad_school.py`.
  - b2: the car's light lies along the road deck now, done at cutting time (`foglight` in `v_edit.py`).
  - Each era has its own colour, black level and grain (`TONE` in `v_edit.py`), also at cutting time.
- **Set 4 (27 Dec 15:00, key in `work/cache/round4_key.txt`), chance computer-made:** s7 50%, c5 68, m6 72, k8 78, m5 82, s12 85, p2 90, k7 93, k3 95. Changed after it (seen in test frames only, not judged again):
  - k7 is a new shot (`v_desk.py`): a stethoscope on a worn school desk at first light. p2 has a new low camera along the table edge, with the same worn wood (`varnish`). Both replace versions that failed twice.
  - k3 (`v_lot.py`): darker, dull breaks in the concrete, no cut in the lamp's beam. s12: thinner cracks across the whole screen (`v_kit.py`).
  - Not changed, still open: k8 ground doesn't read as grass and the fog is blotchy; m5 side rock looks smeared in tests and the lantern brackets are hair-thin.
  - Code before this round: `work/cache/*_b4.py`; single frames from before: `work/frames_old/round2`.
- `work/hq1.sh` renders single full-quality frames into `frames2/`; `work/finish.sh` makes the final files; `work/v_check.py file.mp4` checks length, decoding, flashes and sound timing.
- Colour, all in `ad_grade.py` and `v_edit.py`: mine lamps are gold; the blast (`fire_rush`) is soft, spills light and shimmers; the sunrise has its own look, `gold`.
- Flames (`firemat` in `ad_kit.py`) skip the round puffs of the first second and no longer loop back to them. The falling figure in s11 is pressed 4.5 cm down so it lies on the road (`sink` in `ground_fix`).
- `mine-blast.mp4` is m6 and m7 with sound.
- Battery: on the 30 W charger the render drains it slowly. It pauses at 15% and goes on at 25%, about 20 minutes each time.
- `work/review.py SHOT out.jpg` makes a sheet of a finished shot and checks for pops; `work/strip.py SHOT first last step out.jpg` shows frames one by one; `work/shotclip.sh SHOT out.mp4` cuts one shot with its words and sound.
- **Soundtrack** rebuilt for the new lengths: all 19 lines understood by speech-to-text, voice 5 to 14 dB above the bed, -16.2 LUFS, peak -3 dB. Nobody has listened to it.
- **Still to do:** review each shot as it finishes, one more outside check of the changed shots, final cut, share copy, no-voice copy, poster, `source/`, credits (`v_credits.py`).

## Wording that differs from STORY.md and NARRATION.md
Screen: "Settlers choose a name for their town: Antioch." / "leave by 3 p.m." / "The next night, Chinatown is burned down." + "The city apologized in 2021." / the mine line names Nortonville / "No arrest for 37 years. A man was convicted in 2022." / "Settled in 2011. The city denied wrongdoing." / "Bay Miwok homeland, since time immemorial."
Voice: "From up here, it's only lights." / "This is Bay Miwok land." / "the Chinese people who lived here" / "Miners have a word for it." / "The mines closed. A hundred years went by. Then, in 1980, a killing by the river." / "Black renters said" / "The city settled, and denied it."
Reason each time: the source supports the new wording and not the old one, or a first-time viewer got lost.

## How to carry on

| Step | Command, inside `work/` |
| --- | --- |
| Sample frames of every shot | `caffeinate -i ./quick_v2.sh 24 28 1440x604` (into `prev3/`) |
| Quick film with sound | `./cut_v2.sh rough v_mix.wav ../preview-v2.mp4` |
| Full render | `caffeinate -i ./render_v2.sh` (into `frames2/`, progress in `logs/progress2.txt`) |
| Final film | `./cut_v2.sh final v_mix.wav ../afterdamp-master.mp4` |
| One test frame | `./st.sh v_mine m9 mine 40 spp40 1440x604` |

Render scripts wait for the battery (`LOW` 15% stop, `HIGH` 25% go) and for a free graphics chip, and can be stopped and started at any time.
