/* B1: says why a hit is weak, on the targeting screen. Wraps the vs_battle_printf call at 0x800C6464, which prints
   "BODY HP 5/100%". A hint is added when defense cancels the hit, that is, when the damage floor steps in. The cause is
   found by asking the game's own damage function what the hit would do without each one. Text uses the game's letter codes. */
#include "psx/enh/config.h"
#include "src/SLUS_010.40/actions.h"
#include "src/BATTLE/BATTLE.PRG/actor.h"
#include "src/BATTLE/BATTLE.PRG/hitEntity.h"
#include "src/BATTLE/BATTLE.PRG/58578.h"
#include "src/BATTLE/BATTLE.PRG/battleUi.h"

extern void vs_main_bzero(void*, int);
extern short getPhysicalAttackDamageWithStatusModifiers(
    vs_Action*, HitEntity*, HitEntity*, int, int);
extern short getMagicAttackDamage(vs_Action*, HitEntity*, HitEntity*, int, int);
extern Actor* vs_battle_actors[];
extern u_short vs_battle_statusStrings[];
extern PrintfArgs vs_battle_printfArgs;
extern int enhRaw, enhAttack, enhType, enhAffinity;

#define STATE (*(D_800EB9B8_t**)0x800EB9B8)
#define BATTLE (*(u_char**)0x800F19CC)
#define END 0xE7

/* "HP <damage>/<chance>%" with the game's print codes, then room for the hint */
static u_char line[48] = { 0x11, 0x19, 0x8F, 0xFE, 0, 0xA1, 0xFE, 1, 0x94, 0x8F, 0x8F };
#define PREFIX 11
static u_char resists[] = { 0x1B, 0x0E, 0x1C, 0x12, 0x1C, 0x1D, 0x1C, 0x8F, END };
static u_char immune[] = { 0x12, 0x16, 0x16, 0x1E, 0x17, 0x0E, 0x8F, 0x1D, 0x18, 0x8F, END };
static u_char worn[] = { 0x20, 0x18, 0x1B, 0x17, 0x8F, 0x20, 0x0E, 0x0A, 0x19, 0x18, 0x17, END };
static u_char tough[] = { 0x1D, 0x18, 0x1E, 0x10, 0x11, END };

static u_char* put(u_char* to, u_char* from)
{
    while (*from != END && *from != 0xA1) { /* type names end in a slash */
        *to++ = *from++;
    }
    *to = END;
    return to;
}

/* attack minus defense for this hit, before any floor */
static int probe(vs_Action* action, HitEntity* source, HitEntity* target)
{
    if (action->hitParams[0].statCalculator == 3) {
        getMagicAttackDamage(action, source, target, 0, 0);
    } else {
        getPhysicalAttackDamageWithStatusModifiers(action, source, target, 0, 0);
    }
    return enhRaw;
}

static int describe(D_800F19CC_t5* entry)
{
    HitEntity source;
    HitEntity target;
    vs_Action* action = &vs_main_actions[*(u_short*)(BATTLE + 8)];
    int calculator = action->hitParams[0].statCalculator;
    vs_ActorStats* us;
    vs_ActorStats* them;
    vs_UiEquipment_limb* limb;
    short *a1, *a2, *a3, *t1;
    short k1, k2, k3, k4, k5;
    u_short* t2;
    char* t3;
    int raw, attack, type, affinity, byAffinity, byType, byWear;
    u_char* to = line + PREFIX;

    /* only Ashley aiming an attack or a damage spell at an actor */
    if (BATTLE[12] != 0 || entry->effect != 0x3A || (calculator != 2 && calculator != 3 && calculator != 25)
        || entry->unk9 == 0 || entry->unk9 >= 16 || vs_battle_actors[entry->unk9] == NULL
        || vs_battle_actors[entry->unk9]->stats == NULL) {
        return 0;
    }
    us = vs_battle_actors[0]->stats;
    them = vs_battle_actors[entry->unk9]->stats;
    vs_main_bzero(&source, sizeof source);
    vs_main_bzero(&target, sizeof target);
    target.unk0.hit.targetActor = entry->unk9;
    target.unk0.hit.targetLimb = entry->unkA < 0 ? them->unk36 : entry->unkA;
    if ((u_int)target.unk0.hit.targetLimb >= 6) {
        return 0;
    }
    limb = &them->limbs[target.unk0.hit.targetLimb];

    raw = probe(action, &source, &target);
    attack = enhAttack;
    type = enhType;
    affinity = enhAffinity;
    if (raw >= attack * ENH_FLOOR_PERCENT / 100) {
        return 0;
    }

    if (limb->affinities[affinity] >= ENH_IMMUNE_AT
        || (type != 0 && limb->types[type] >= ENH_IMMUNE_AT)) {
        to = put(to, immune);
        byAffinity = limb->affinities[affinity] >= ENH_IMMUNE_AT;
        byType = !byAffinity;
    } else {
        /* the same hit with one cause taken away; everything is put back right after */
        a1 = &limb->affinities[affinity];
        a2 = &limb->armor.classAffinityCurrent.affinity[0][affinity];
        a3 = &them->shield.classAffinityCurrent.affinity[0][affinity];
        k1 = *a1, k2 = *a2, k3 = *a3;
        if (k1 > 0) *a1 = 0;
        if (k2 > 0) *a2 = 0;
        if (k3 > 0) *a3 = 0;
        byAffinity = probe(action, &source, &target) - raw;
        *a1 = k1, *a2 = k2, *a3 = k3;

        t1 = &limb->types[type];
        t2 = &limb->armor.types[type];
        t3 = &them->shield.types[type];
        k4 = *t1, k5 = *t2, k3 = *t3;
        if (k4 > 0) *t1 = 0;
        if (k5 > 0) *t2 = 0;
        if (k3 > 0) *t3 = 0;
        byType = type != 0 ? probe(action, &source, &target) - raw : 0; /* many spells have no type */
        *t1 = k4, *t2 = k5, *t3 = k3;

        k1 = us->weapon.currentDp;
        us->weapon.currentDp = us->weapon.maxDp;
        byWear = probe(action, &source, &target) - raw;
        us->weapon.currentDp = k1;

        attack = attack * ENH_HINT_MIN_CUT / 100;
        if (byWear >= attack && byWear > byAffinity && byWear > byType) {
            put(to, worn);
            return 1;
        }
        if (byAffinity < attack && byType < attack) {
            put(to, tough);
            return 1;
        }
        byAffinity = byAffinity >= byType;
        to = put(to, resists);
    }
    put(to, (u_char*)&vs_battle_statusStrings[vs_battle_statusStrings[byAffinity ? 44 + affinity : 40 + type]]);
    return 1;
}

char* enhTargetText(char* dest, char* src)
{
    D_800F19CC_t5* entry = &STATE->unk40[STATE->unk2D];

    if (ENH_HINT && describe(entry)) {
        vs_battle_printfArgs.strings[1] = (char*)line; /* the "HP ..." part */
    }
    return vs_battle_printf(dest, src);
}
