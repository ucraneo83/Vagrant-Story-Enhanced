/* A4: Ashley pays separate Break Art prices; the shared price byte, which enemies and their AI read, stays stock.
   Ashley's price sits in the last byte of the action's name field (unused, after the terminator); see edit_data.py. */
#include "psx/enh/config.h"
#include "src/SLUS_010.40/actions.h"
#include "src/BATTLE/BATTLE.PRG/actor.h"

extern int getActionCost(u_int actionId, vs_ActorStats* stats, int updateStat);

int enhActionCost(u_int actionId, vs_ActorStats* stats, int updateStat)
{
    vs_Action* action = &vs_main_actions[actionId];
    u_char stock = action->cost;
    int result;

    if (actionId - actions_daggerArt1 < 40 && stats->unk957 == 0) {
        action->cost = action->name[23];
    }
    result = getActionCost(actionId, stats, updateStat);
    action->cost = stock;
    return result;
}
