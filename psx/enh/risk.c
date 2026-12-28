/* A2: slower RISK build-up. Wraps the one getActionCost call that really pays (0x800862E4). */
#include "psx/enh/config.h"
#include "src/SLUS_010.40/actions.h"
#include "src/BATTLE/BATTLE.PRG/actor.h"

extern int enhActionCost(u_int actionId, vs_ActorStats* stats, int updateStat);

static int riskCarry = 0; /* hundredths of a point saved but not yet given: costs are too small to round */

int enhPayActionCost(u_int actionId, vs_ActorStats* stats, int updateStat)
{
    int before = stats->risk;
    int result = enhActionCost(actionId, stats, updateStat);

    /* only Ashley (slot 0), and only when the price was RISK */
    if (updateStat != 0 && stats->unk957 == 0
        && ((result >> 16) & 0xFF) == actionTypeAbility) {
        /* base price without the chain surcharge that starts at the 10th hit */
        int base = vs_main_actions[actionId].type == actionTypeBaseAttack
                     ? (u_char)stats->weapon.risk
                     : vs_main_actions[actionId].cost;
        int saved;
        int after;

        riskCarry += base * ENH_RISK_CUT;
        saved = riskCarry / 100;
        riskCarry -= saved * 100;
        after = before + (result & 0xFFFF) - saved;
        stats->risk = after > 100 ? 100 : after;
    }
    return result;
}
