# A3: Wider Chain Window (build 0.3)

_2026-12-22. Code: `psx/enh/chain.S`; values: `ENH_CHAIN_TABLE` in `psx/enh/config.h`._

## How it works in the original (`func_80078AB4`)
- A press counts only AFTER the target moment, up to a limit. Pressing early fails, however close.
- The limit starts at 8 on Normal and 10 on Easy (state flag 1 = difficulty, 1 = Normal), loses 1 every 3 links, minimum 2.
- The timer moves by 2, so odd limits are worth no more than the even one below. One step = 1/30 s.
- Ashley's defense abilities use the same limits (+4 against enemy actions with id 54 and up, which include spells).

## Rule
Only Ashley's own chains. The limit is looked up in a table, because a plain +15% rounds away on Normal's first links.

Steps of 1/30 s by links already made:

| Links | 0-2 | 3-5 | 6-8 | 9-11 | 12-14 | 15-17 | 18-20 | 21+ | Total over 27 links |
|---|---|---|---|---|---|---|---|---|---|
| Normal, stock | 4 | 3 | 3 | 2 | 2 | 1 | 1 | 1 | |
| Normal, 0.3 | 5 | 4 | 3 | 3 | 2 | 1 | 1 | 1 | +17% |
| Easy, stock | 5 | 4 | 4 | 3 | 3 | 2 | 2 | 1 | |
| Easy, 0.3 | 5 | 5 | 5 | 4 | 3 | 3 | 2 | 1 | +16% |

The on-screen "!" cue is timed from the same value, so it stays up longer to match.

## Evidence
| Test | Result |
|---|---|
| Game's own code: every chain length 0-40, every press moment, both difficulties, attack and defense (`tests/test_chain.py`) | 20,992 of 20,992 correct |
| Same test on the stock program (control) | fails, as it should |
| Floor and RISK tests on the same build | 1,500 of 1,500 and 3,364 of 3,364 |
| In game on Normal, always pressing late (`tests/scene_window.lua`) | below |

| Pressing late by | Stock chain breaks at link | 0.3 breaks at link |
|---|---|---|
| 6 | none up to 9 | none up to 9 |
| 8 | 3 | 6 |
| 10 | 0 | 3 |

## Not tested
Easy mode in game (only through the code test), normal progress, other emulators, real hardware.
