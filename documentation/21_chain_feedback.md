# B3: Chain Feedback (build 0.12)

_2026-12-22. Code: `psx/enh/timing.c`; setting `ENH_CHAIN_TEXT`._

**What the original already has:** TOO FAST!, FAST!, SLOW!, TOO SLOW!, eight words of praise for a hit, "n CHAINS", and the "!" cue (can be turned
off in the options). So early and late were never missing. Two things were:
1. **Pressing the button of the link before ends the chain without a word**, even with perfect timing. The rule itself is original.
2. The five colors run from cyan over green to lime, so a miss looks much like a success.

**What 0.12 does**
- `SAME BUTTON!` in red, only when the press would have counted with another button before it (the game's own check is asked again).
- Early = blue, late = gold, success stays green. Words, place and animation are the original ones.
- Rules and timing are untouched. The same applies to defense abilities, which use the same function.

## Evidence
| Test | Result |
|---|---|
| Random fight states through the game's own code (`tests/test_timing.py`): decisions identical to stock, message exactly when due | 2,500 of 2,500 (two seeds) |
| The same test on the stock program | fails, as it should |
| In game (`scene_timing.lua`, `scene_samebutton.lua`): too early, early, good, late, same button | filmed, all right; silent in 0.11 |
| Nine-link chain (`scene_chain.lua`), crafting preview, all proofs, disc check | correct |

## Limits
- TOO SLOW! uses the same code but did not come up in the filmed presses; defense abilities were checked in the code test only.
Space: 9,936 bytes used, 6,144 left.
