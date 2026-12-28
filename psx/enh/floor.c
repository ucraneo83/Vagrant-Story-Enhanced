/* A1 damage floor and A4 Break Art power. Replaces one call inside getPhysicalAttackDamage (see floor.s). */
#include "psx/enh/config.h"
#include "src/SLUS_010.40/actions.h"
#include "src/BATTLE/BATTLE.PRG/actor.h"

extern short func_8007FE5C(vs_Action*, short, vs_ActorStats*, vs_ActorStats*); /* stock gem step */

/* last hit as computed, before the floor; the weak-hit hint (hint.c) reads it */
int enhRaw, enhAttack, enhType, enhAffinity;

static u_char artPower[40] = { ENH_ART_POWER };

short enhPhysicalFloor(vs_Action* action, int value, vs_ActorStats* source,
    vs_ActorStats* target, int attack, int limb, int type, int affinity, int hit)
{
    /* unk957 is the actor slot; 0 is Ashley */
    if (source->unk957 == 0 && target->unk957 != 0) {
        u_int art = action->id - actions_daggerArt1;

        if (art < 40 && hit == 0) {
            int stock = 10 + action->hitParams[0].statFactor;
            int stronger = attack * (10 + artPower[art]) / stock;
            value += stronger - attack;
            attack = stronger;
        }
        enhRaw = value;
        enhAttack = attack;
        enhType = type;
        enhAffinity = affinity;
        if (target->limbs[limb].types[type] < ENH_IMMUNE_AT
            && target->limbs[limb].affinities[affinity] < ENH_IMMUNE_AT) {
            int least = attack * ENH_FLOOR_PERCENT / 100;
            if (value < least) {
                value = least;
            }
        }
    }
    return func_8007FE5C(action, value, source, target);
}

/* A6: the same place in getMagicAttackDamage. With the floor at 0 it only notes the numbers for the hint. */
short enhMagicFloor(vs_Action* action, int value, vs_ActorStats* source,
    vs_ActorStats* target, int attack, int limb, int type, int affinity)
{
    enhRaw = value;
    enhAttack = attack;
    enhType = type;
    enhAffinity = affinity;
    if (ENH_MAGIC_FLOOR_PERCENT != 0 && source->unk957 == 0 && target->unk957 != 0
        && (type == 0 || target->limbs[limb].types[type] < ENH_IMMUNE_AT)
        && target->limbs[limb].affinities[affinity] < ENH_IMMUNE_AT) {
        int least = attack * ENH_MAGIC_FLOOR_PERCENT / 100;
        if (value < least) {
            value = least;
        }
    }
    return func_8007FE5C(action, value, source, target);
}
