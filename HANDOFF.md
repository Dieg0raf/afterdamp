# AFTERDAMP: handoff to the next chat

**Written:** Sunday 27 December 2026, about 15:05. Not a git project, so there is no branch or commit. Everything is in `/Users/diegorafael/Movies/afterdamp`. Updated the same day at 16:52. File states may have moved since: check `work/logs/progress2.txt` first.

## Stopped for the day: Sunday 27 December 2026, 16:52

Diego needed the computer. The render was stopped cleanly between frames, and nothing of ours is running. **Don't start again until Diego says so.**

**Frames: 1,183 of 3,746 done, 2,563 to go.** That is about 8 to 10 hours at 11 to 14 s a frame, plus battery pauses (15% to 25% took about 20 minutes).

| State | Shots (frames done / needed) |
| --- | --- |
| Rendered and checked in motion | a1 186, b2 150, c8 66, d3 138, d4 102, s7 150, s8 96, s9 40, s10 44, y1 180 |
| Part done | c5 31/84 (the last frame, `f_0031.png`, opens whole) |
| No frames yet | c6 144, r2 204, h2 174, k6 150, k7 132, p2 186, m8 132, m9 186, h3 162, b3 114, s11 64, m6 164, m5 144, k8 102, s12 170, k3 132, c7 150 |

**Start the render again** (background command, 7,200,000 ms limit; finished frames are skipped):

`cd /Users/diegorafael/Movies/afterdamp/work; export LOW=15 HIGH=25; for g in "c5" "c6" "r2" "h2" "k6" "k7" "p2" "m8" "m9" "h3" "b3" "s11" "m6" "m5" "k8" "s12" "k3" "c7"; do caffeinate -i ./render_v2.sh ${=g}; done`

**First three things to do tomorrow, once Diego says go:**

1. Check that no other render is running and what the battery is at, then start the line above.
2. When c5 is finished, check it in motion with `venv/bin/python review.py SHOT out.jpg`, one sheet, then each later shot as it lands.
3. Ask Diego what they thought of the two progress videos below, and note any change before a shot it touches is rendered.

**Progress videos for Diego (made 27 December, 17:00):** `so-far-finished-shots.mp4` (48 s, the 10 finished shots) and `so-far-whole-film.mp4` (2:55, stills where a shot isn't rendered). `work/sofar.sh` makes both again from whatever is finished; it uses the processor only, not the graphics chip.

`work/pop.py SHOT FRAME out.jpg` is new: it finds where a jump is and shows that spot in three frames in a row. Use the frame number `review.py` prints as "worst at".

For Diego's list, not a fault: in a1 at frame 90 one car's lights among hundreds change from white to red in a single frame.

**Where things are:** this Mac has everything, so carry on in `~/Movies/afterdamp`. The public repo has the code, notes, narration takes and small data files, in the same folder layout. Its release `progress-2026-12-27` has both progress videos and the two sound mixes. The rendered frames (6.6 GB), downloaded models, Blender and the Python environments are only on this Mac.

## Goal

A very realistic, raw trailer of about three minutes (175.7 s, 4216 frames, 1920x804, 24 fps) on the history of Antioch, California. It is Diego's personal project. It is made only with Blender and code, with a computer-made narrator. Diego rejected the first cut as unrealistic and out of order, so all shots were rebuilt: one near object in focus, one far light, a lot of black.

## Where it stands

**Done and checked in motion:** a1, b2, c8, d3, d4, s7, s8, s9, s10, y1. Soundtrack `work/v_mix.wav` (and `v_mix_novoice.wav`): speech-to-text understood all 19 lines, -16.2 LUFS, peak -3 dB. Nobody has listened to it.

**Part done:** c5, 31 of 84 frames.

**Code ready, no full-quality frames yet:** c6 r2 h2 k6 k7 p2 m8 m9 h3 b3 s11 m6 m5 k8 s12 k3 c7.

**Not started:** outside check of the newest versions, final cut, poster, `source/`, credits rerun, report to Diego.

## The next steps

**Chat 2: render and check the shots** (medium reasoning is enough)

1. Start the render from `work/`, as a background command with a 7,200,000 ms limit, then call `t3_background_wait`. When it stops at two hours, start the same line again. Finished frames are skipped.
   `cd /Users/diegorafael/Movies/afterdamp/work; export LOW=15 HIGH=25; for g in "c5" "c6" "r2" "h2" "k6" "k7" "p2" "m8" "m9" "h3" "b3" "s11" "m6" "m5" "k8" "s12" "k3" "c7"; do caffeinate -i ./render_v2.sh ${=g}; done`
2. As each shot finishes, run `venv/bin/python review.py SHOT out.jpg` and look at one sheet. Look for pops, crawling texture, floating objects and flicker. Watch closely: r2, h2 (the chain moves on the knocks), k6 (ball rolls, lights go out), k3 (red and blue light, lamp flicker), s9 and s11 (gunfire), m6 into m7 (one take), c7 (fire).
3. If a shot has a fault: fix the code, move its frames to `frames_old/`, and put it back in the list. The code loads when a shot starts, so don't edit a module while its shot is rendering.
4. When all shots are in: one fresh Opus 5.6 helper sees a full-quality still of a1, k3, k7, p2, s12, r2, s11 with neutral file names and answers "photo, film or computer-made, and what gives it away?" Every shot has had its two rounds, so fix only what is quick.
5. Update `RESUME.md` and this note. Then hand over to chat 3.

**Chat 3: sound, final cut and report** (high reasoning)

1. Remake `mine-blast.mp4` with `./shotclip.sh`. Check that the sound still fits the changed shots: k7 (now a stethoscope), k3 (now a wheel stop with red and blue light), h2.
2. `venv/bin/python v_credits.py` rewrites `CREDITS.md` from the files each shot opened. Read the result.
3. `./finish.sh` makes master, share and no-voice files, and prints length, flashes, sync and loudness. Then `poster.png` (1920x804) and copies of the scripts into `source/`.
4. Watch the film shot by shot from frames. Fix weak ones. Report to Diego.

Final checks: frame count, 3:00 or less, sound on the key hits, 5 flashes a second or fewer, loudness and peak, clean decode of the master, words understood by `v_listen.py`.

## Decisions

**Diego's:**
- Blender and code only. No AI image or video models. No payments, trials or sign-ups ("No, I do not want to pay for anything").
- "Push it to the max", as realistic as possible, tied to the real Antioch, with narration. The version with the voice is the main film.
- No close-up people. Time only runs forward.
- Several chats for this trailer, each ending in a handoff note; compact at 100,000 to 150,000 tokens; lower reasoning for simple steps such as renders and small fixes (27 December).

**Mine:**
- Shots that failed two outside checks were replaced by simpler ones: a1, r2, h2, k6, m8, k3, k7, p2.
- Each period has its own colour and grain (`TONE` in `work/v_edit.py`), applied when cutting, so changes there need no new render.
- 64 samples a pixel (c7 has 48), chosen by looking at frames.

## Rules that must hold

- Nothing about Diego in the film: no name, voice or story. The narrator never says who they are.
- The shooting on Sycamore and Cavallo is invented and the screen says "This scene is invented." Adults only, in silhouette, from behind or in smoke; nobody who resembles a real victim, suspect or officer. No date, readable side-street name, Cavallo sign, shopping-centre car park or memorial.
- Nobody who reads as under 18 is shot or hurt on screen.
- 2023 police texts: no slurs, no real officers' names or badges. 2008: claims in a lawsuit that was settled and denied. 1876: people driven out, and the attack shown as a crime.
- No real logos, mascots, business signs or police markings. If a source doesn't support a line, cut or reword it (`work/docs/FACTS.md`).
- End card: sources, AI-made dramatisation, street characters invented, 2008 claims denied and settled, 1980 case convicted in 2022.
- The repo `Dieg0raf/afterdamp` (folder `~/Movies/github/afterdamp`) is **public**: Diego wants people to see the progress. So keep private details, real people's names and work matters out of every note here. Always the `Dieg0raf` account, never the work one. Push only when Diego asks: run `work/repo_sync.sh`, then commit and push from that folder. No other posts, artifacts or messages. Nothing goes in `~/Desktop/learning`.
- Leave `after-you`, `cold-start` and `github` in `~/Movies` alone. `work/venv` belongs to AFTER YOU: install nothing in it.
- One graphics job at a time. If the dinosaur film's render (`render.cjs`) is running, leave it alone; `render_v2.sh` waits for it. Don't change power settings or stop Diego's other programs.
- Helpers are Opus 5.6, never Fable. Check their work.
- Leave `BRIEF.md`, `STORY.md` and `NARRATION.md` as they are. Wording changes are logged in `RESUME.md`.
- Nobody here can hear audio. Say what was measured instead.
- Write to Diego in short, plain words, result first, with images by full path.

## Ruled out

- AI picture and video models (Diego said no). Wide, evenly lit scenes and visible faces: every outside check called them computer-made.
- Judging texture from the small test frames: the noise cleaner smears them. Judge from a full-quality frame (`./hq1.sh "module shot frame 64"`), then move that frame out of `frames2/`.
- Running the cloth simulation at high detail: far too slow. The saved result is in `work/cache/drop_*.npz`.

## Still weak

- k8 (goalposts in fog): the ground is dark and doesn't clearly read as grass. The calmer fog was checked on one frame and looks right.
- m5 (mine): one full-quality frame at 15:05 looks good, with clear lantern hooks. The rock at the far right edge is still a little streaky.
- Last outside check, chance computer-made: s7 50%, c5 68, m6 72, k8 78, m5 82, s12 85. The newest k3, k7, p2 and s12 have not been judged by anyone else.

## Open questions

- Does Diego like the voice (`voice-sample.m4a`) and the new shots? Only Diego can say; no answer yet.
- A 60 W or stronger charger would let the render run without pauses. Diego said it will be charged when we get there.

## Read first

1. `RESUME.md`: every shot's history, fixes and commands.
2. `work/v_edl.py`: the cut list, shot lengths and on-screen words.
3. `work/render_v2.sh`: the render, with battery and graphics-chip guards.
4. `work/v_edit.py`: colour, fog and grain per shot.
5. `work/finish.sh` and `work/v_check.py`: final files and checks.
6. `STORY.md` and `BRIEF.md`: only if a scene's meaning is in doubt.

Shell habits: `ls` is an alias (use `/bin/ls`), zsh stops on a pattern with no match, and there is no `timeout` command.
