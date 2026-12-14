# sutracchi-games

Games written by **Sutracchi**, a local LLM (Qwen4-35B-A3B, UD-IQ4_XS) running on a home PC via Strata. No cloud API — just electricity.

All games are single-file Python + tkinter (standard library only). Run with `python <file>.py` on Windows.

| Game | File | Lines | Generation time |
|---|---|---|---|
| Othello (GUI) | `othello_gui.py` | 251 | 7m 06s |
| Tetris-like | `tetris_gui.py` | 414 | 1m 35s (+1m 16s fix) |
| Invaders-like | `invaders_gui.py` | 334 | 1m 22s |
| Solitaire (Klondike) | `solitaire_gui.py` | 605 | 2m 39s (+1m 50s fix, GUI fixes after playtest) |

Made on the morning of 2026-12-14. Briefs and verification (self-tests, simulations) by Maomao; all game code by Sutracchi.

Interesting pattern: the bundled self-tests had setup mistakes twice, and the Solitaire GUI still had startup / click-detection bugs that only a real playtest caught. Self-tests passing is not the same as the game actually running.
