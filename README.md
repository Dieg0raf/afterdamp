# AFTERDAMP

A three-minute trailer on the history of Antioch, California. **Work in progress:** this repo shows it as it gets made.

Made in code with Blender and Python by Claude, from my prompts. No filmed footage and no AI-made pictures or video, and the narrator's voice is computer-made. The street shooting in the film is invented, and no real crime victim is portrayed.

| | |
| --- | --- |
| State on 27 December 2026 | 1,183 of 3,746 frames rendered, 10 of 28 shots finished |
| Watch it so far | [Progress videos](https://github.com/Dieg0raf/afterdamp/releases/tag/progress-2026-12-27) |
| Carry on from here | [HANDOFF.md](HANDOFF.md) |

![Four of the newest shots](stills/set4_fixed.jpg)

## To continue

On my Mac, everything is in `~/Movies/afterdamp`. Tell a new chat:

> Continue the AFTERDAMP trailer from /Users/diegorafael/Movies/afterdamp/HANDOFF.md

This repo alone can't render the film. It leaves out the rendered frames, downloaded models and textures, Blender, and the Python environments, because they are too big. They are on my Mac.

## What's here

| File | What it is |
| --- | --- |
| [HANDOFF.md](HANDOFF.md) | Where it stands, the rules, and the next steps with their commands |
| [RESUME.md](RESUME.md) | Every shot's history, fixes and check results |
| [STORY.md](STORY.md), [NARRATION.md](NARRATION.md), [BRIEF.md](BRIEF.md) | The story, the narrator's lines, the first plan |
| [CREDITS.md](CREDITS.md) | Credits and licences |
| [work/docs/FACTS.md](work/docs/FACTS.md) | Each fact with its source |
| `work/v_mine.py`, `v_old.py`, `v_now.py`, `v_syc.py`, `v_lot.py`, `v_desk.py`, `v_hill.py`, `v_city.py` | The shots: scene, lights, camera |
| `work/v_kit.py`, `ad_*.py`, `common.py` | Shared helpers |
| `work/v_edl.py`, `v_edit.py`, `ad_grade.py` | Cut list, on-screen words, colour, fog and grain |
| `work/v_audio.py`, `work/tts/` | Sound and narration, with the finished takes |
| `work/render_v2.sh`, `finish.sh`, `sofar.sh`, `repo_sync.sh` | Full render, final files, progress videos, copying into this repo |

Files starting with `ai_`, `t_` or `f2_` are old tests or come from an earlier film.

## Made with

| | |
| --- | --- |
| Anthropic model | Claude Opus 5.6 (`claude-opus-5-6`) |
| Tool | Claude Code, in T3 Code |
| Started | 26 December 2026 |

## Credits

Every model, texture, sound and map, with its licence, is in [CREDITS.md](CREDITS.md).
