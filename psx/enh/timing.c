/* B3: chain feedback. The original already says TOO FAST!, FAST!, SLOW!, TOO SLOW! or a word of praise, but
   - pressing the button of the link before ends the chain without a word: now it says SAME BUTTON!;
   - the five colors run from cyan over green to lime, so a miss looks like a success: early is now blue, late is gold.
   The rules and the timing are untouched. */
#include "common.h"
#include "gpu.h"
#include "scratch.h"
#include "psx/enh/config.h"

typedef struct { /* one floating label, D_800F1BAC_t */
    char unk0[8];
    u_char kind;
    u_char unk9;
    u_char unkA;
    u_char age;
    short result;
    char text[9];
} Label;

#define SAME_BUTTON 5
#define STATE (*(u_char**)0x800F19CC)
#define PREVIOUS_BUTTON STATE[11268]

extern int func_80078828(int button); /* may this button chain now? */
extern int renderBattleAbilityTimingResult(int result);
extern void renderBattleAbilityTimingLabel(int x, int y, Label* label);
extern int vs_battle_renderTextRawColor(char const* text, int xy, int color, u_long* before);

/* replaces the check of the pressed button in func_80078AB4 */
int enhChainAllowed(int button)
{
    int allowed = func_80078828(button);

    if (ENH_CHAIN_TEXT && !allowed && PREVIOUS_BUTTON == button) {
        PREVIOUS_BUTTON = 0; /* ask again as if it were the first link */
        if (func_80078828(button)) {
            renderBattleAbilityTimingResult(SAME_BUTTON);
        }
        PREVIOUS_BUTTON = button;
    }
    return allowed;
}

/* replaces the call that draws the label */
void enhTimingLabel(int x, int y, Label* label)
{
    static char* words[] = { "$TOO   FAST!", "$FAST!", "", "$SLOW!", "$TOO   SLOW!", "$SAME   BUTTON!" };
    static int colors[] = { vs_getRGB888(24, 80, 176), vs_getRGB888(48, 112, 176), 0, vs_getRGB888(160, 128, 16),
        vs_getRGB888(176, 112, 0), vs_getRGB888(176, 32, 32) };
    static u_char slide[] = { 64, 16, 4, 1 }; /* as the original */
    int result = label->result;

    if (!ENH_CHAIN_TEXT || result == 2) {
        renderBattleAbilityTimingLabel(x, y, label);
        return;
    }
    if (label->age < 4) {
        x -= slide[label->age];
    } else if (label->age >= 42) {
        x -= slide[45 - label->age];
    }
    if (result == SAME_BUTTON) {
        x += 10; /* the text is centered; keep the long one off the edge of a TV picture */
    }
    vs_battle_renderTextRawColor(words[result], vs_getXY_2(x, y), colors[result], vs_scratch.depthOt - 16);
}
