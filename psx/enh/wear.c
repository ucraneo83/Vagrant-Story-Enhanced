/* A5: slower weapon wear. Wraps the one adjustDpPp call (0x80084C6C); wear equals damage dealt. */
#include "psx/enh/config.h"
#include "src/SLUS_010.40/actions.h"
#include "src/BATTLE/BATTLE.PRG/actor.h"

extern void adjustDpPp(vs_Action*, vs_ActorStats*, vs_ActorStats*, int);

static int wearCarry = 0; /* hundredths saved but not yet given */

void enhAdjustDp(
    vs_Action* action, vs_ActorStats* source, vs_ActorStats* target, int amount)
{
    int before = source->weapon.currentDp;

    adjustDpPp(action, source, target, amount);

    if (source->unk957 == 0 && action->type != actionTypeSpell && amount > 0) {
        int saved;
        int after;

        wearCarry += amount * ENH_WEAR_CUT;
        saved = wearCarry / 100;
        wearCarry -= saved * 100;
        after = before - amount + saved;
        source->weapon.currentDp = after < 0 ? 0 : after;
    }
}
