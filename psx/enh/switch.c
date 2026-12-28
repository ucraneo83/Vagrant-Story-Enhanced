/* C1: quick weapon switch in the L2 shortcut ring. Two calls in the main loop's ring state are redirected here:
   0x8007A028, every frame while L2 is held, and 0x8007A0B8, when it is let go. The ring opens only while Ashley is idle.
   The swap follows the equip menu (MENU3 equipWeaponMenu and loadObjectData, MAINMENU func_800FA2CC) step by step. */
#include "common.h"
#include "psx/enh/config.h"
#include "src/SLUS_010.40/main.h"
#include "src/SLUS_010.40/pad.h"
#include <libetc.h>
#include "src/SLUS_010.40/inventory.h"
#include "src/SLUS_010.40/gameState.h"
#include "src/BATTLE/BATTLE.PRG/146C.h"
#include "src/BATTLE/BATTLE.PRG/30DB0.h"
#include "src/BATTLE/BATTLE.PRG/40564.h"
#include "src/BATTLE/BATTLE.PRG/44F14.h"
#include "src/BATTLE/BATTLE.PRG/actor.h"
#include "src/BATTLE/BATTLE.PRG/5BF94.h"
#include "src/BATTLE/BATTLE.PRG/battleUi.h"
#include "src/BATTLE/BATTLE.PRG/battleUnk.h"
#include "src/BATTLE/BATTLE.PRG/entity.h"
#include "src/BATTLE/BATTLE.PRG/objectData.h"

extern void func_800C9F88(void); /* stock: keep the ring on screen */
extern void func_80073554(void); /* stock: leave the ring */
extern int func_800CABE0(int);
extern u_short vs_battle_statusStrings[];

#define ITEMS_LOCKED 7 /* vsMenuLockItems: carrying a cube, hanging */
#define END 0xE7
#define SPACE 0x8F
#define SLASH 0xA1
#define WAIT_FRAMES 600

static int chosen = 0;         /* weapon slot 1-8 shown in the box, 0 = none */
static int putAwayShield = 0;  /* shield slot taken off by a two-handed weapon */
static int putAwayShieldId = 0;
static u_char box[80];

static int usable(int slot)
{
    vs_InventoryWeapon* weapon = &vs_main_inventory.weapons[slot - 1];
    return weapon->blade != 0 && weapon->grip != 0;
}

static u_char* copyText(u_char* to, u_char* from, int limit)
{
    while (*from != END && *from != SLASH && limit > 1) {
        if (*from >= 0xEC) { /* control code with one parameter, e.g. spacing */
            *to++ = *from++;
            --limit;
        }
        *to++ = *from++;
        --limit;
    }
    return to;
}

static u_char* code(int index)
{
    return (u_char*)&vs_battle_statusStrings[vs_battle_statusStrings[index]];
}

/* "<name>" and below "<type>/<affinity>  <n>/<of>" */
static void show(void)
{
    vs_InventoryWeapon* weapon = &vs_main_inventory.weapons[chosen - 1];
    vs_InventoryBlade* blade = &vs_main_inventory.blades[weapon->blade - 1];
    u_char* to = box;
    int affinity = 0;
    int best = 0;
    int place = 0;
    int count = 0;
    int i, j;

    for (i = 0; i < 7; ++i) {
        int value = blade->affinities[i];
        for (j = 0; j < 3; ++j) {
            if (weapon->gems[j] != 0) {
                value += vs_main_inventory.gems[weapon->gems[j] - 1].affinities[i];
            }
        }
        if (best < value) {
            best = value;
            affinity = i;
        }
    }
    for (i = 1; i <= 8; ++i) {
        if (usable(i)) {
            ++count;
            if (i <= chosen) {
                ++place;
            }
        }
    }

    *to++ = 0xF8, *to++ = 0; /* all at once */
    *to++ = 0xFB, *to++ = 4; /* same font and place as the targeting text */
    to = copyText(to, (u_char*)weapon->name, 24);
    *to++ = 0xE8; /* new line */
    *to++ = 0xFB, *to++ = 4;
    to = copyText(to, code(40 + blade->damageType), 8);
    *to++ = SLASH;
    to = copyText(to, code(44 + affinity), 8);
    *to++ = SPACE, *to++ = SPACE, *to++ = SPACE;
    *to++ = place;
    *to++ = SLASH;
    *to++ = count;
    *to = END;
    vs_battle_setTextBox(7, (char*)box);
}

void enhRingHeld(void)
{
    int step = 0;
    int from = vs_battle_characterState->stats->weapon.index;
    int i, tries;

    func_800C9F88();
    if (!ENH_SWITCH) {
        return;
    }
    if (vs_main_buttonsPressed.all & PADR1) {
        step = 1;
    } else if (vs_main_buttonsPressed.all & PADL1) {
        step = 7;
    }

    if (vs_main_buttonsPressed.all
        & (PADRup | PADRdown | PADRleft | PADRright | PADLup | PADLdown | PADLleft
            | PADLright)) { /* a stock shortcut: forget the choice, the menu needs the box */
        if (chosen != 0) {
            chosen = 0;
            vs_battle_textBoxes[7].state = 0;
        }
        return;
    }
    if (step == 0) {
        if (chosen != 0) {
            show();
        }
        return;
    }
    if (func_800CABE0(0) & ITEMS_LOCKED) {
        vs_battle_playInvalidSfx();
        return;
    }

    if (chosen != 0) {
        from = chosen;
    }
    i = from != 0 ? from : step == 1 ? 8 : 1;
    for (tries = 0; tries < 8; ++tries) {
        i = (i - 1 + step) % 8 + 1;
        if (usable(i)) {
            break;
        }
    }

    if (!usable(i) || i == from) { /* nothing else to choose */
        vs_battle_playInvalidSfx();
        return;
    }
    if (chosen == 0) {
        vs_battle_initInformationTextBox(0);
    }
    chosen = i;
    vs_battle_playMenuChangeSfx();
    show();
}

/* weapons and shields share the model loader; shields have model ids from 96 */
static void queueModel(int modelId, int material)
{
    vs_ObjectData object;

    if (modelId == 0) {
        return;
    }
    object.dataType = 3;
    object.index = modelId >= 96;
    object.modelId = modelId;
    object.unk4 = vs_battle_characterState->unk48[object.index];
    object.actorId = 0;
    object.unk11 = 240 + object.index;
    object.material = material;
    vs_battle_populateDataSlot(&object);
}

static int twoHanded(int category) { return category == 8 || (category >= 3 && (category & 1)); }

/* func_800FA2CC of the main menu: put Ashley in the idle pose of the new weapon class */
static void refresh(void)
{
    D_800F4538_t* ashley = D_800F4538[0];
    u_short* frames;
    int animation = 1;
    int i;

    for (i = 0; i < 2; ++i) {
        vs_WepModels* model = vs_battle_wepModels[i];
        if (model != NULL) {
            if (ashley->unk0.weaponDrawn) {
                model->unk11 = 0x40;
                model->unk8_4 = 1;
            } else {
                model->unk11 = 0;
            }
        }
    }
    func_8009E634(ashley);
    if (ashley->unk0.weaponDrawn) {
        animation = 101;
    }
    ashley->animationId = animation;
    ashley->unk5AC_20 = 0;
    ashley->unk187C = func_800AD494(ashley, animation, &frames);
    ashley->unk6E3 = D_800F49DC;
    ashley->unk5BC = *frames;
    func_800AD008(ashley, &ashley->unkC54);
    func_800AFA28(ashley, &ashley->unkC54, 1);
    vs_main_memcpy(&ashley->unk704, &ashley->unkC54, sizeof ashley->unk704);
    ashley->unkC54.unk540 = 0;
    ashley->unk6E0 = 0;
    ashley->unk5CD = 0;
    ashley->unk5CC = 0;
}

static void equip(int slot)
{
    vs_ActorStats* stats = vs_battle_characterState->stats;
    vs_InventoryWeapon* weapon = &vs_main_inventory.weapons[slot - 1];
    vs_InventoryBlade* blade = &vs_main_inventory.blades[weapon->blade - 1];
    vs_InventoryShield* shield = NULL;
    int category = blade->category;
    int i;

    /* wear and Phantom Points go back to the inventory first, as when the menu opens */
    if (stats->weapon.index != 0) {
        vs_battle_copyUiWeaponStats(
            &vs_main_inventory.weapons[stats->weapon.index - 1], &stats->weapon);
    }
    if (stats->shield.index != 0) {
        vs_battle_copyUiShieldStats(
            &vs_main_inventory.shields[stats->shield.index - 1], &stats->shield);
    }

    vs_battle_equipWeapon(NULL);
    for (i = 0; i < 8; ++i) {
        vs_main_inventory.weapons[i].isEquipped = 0;
    }
    weapon->isEquipped = 1;

    if (twoHanded(category)) {
        if (stats->shield.index != 0) {
            putAwayShield = stats->shield.index;
            putAwayShieldId = stats->shield.base.id;
        }
        vs_battle_equipShield(NULL);
        for (i = 0; i < 8; ++i) {
            vs_main_inventory.shields[i].isEquipped = 0;
        }
    } else if (putAwayShield != 0) {
        if (stats->shield.index == 0
            && vs_main_inventory.shields[putAwayShield - 1].base.id == putAwayShieldId) {
            shield = &vs_main_inventory.shields[putAwayShield - 1];
            shield->isEquipped = 1;
            vs_battle_equipShield(shield);
        }
        putAwayShield = 0;
    }
    vs_battle_equipWeapon(weapon);

    if (category != D_800F4538[0]->unk5B1) {
        vs_ObjectData animations;
        func_8009CC20(0, 0);
        animations.dataType = 7;
        animations.index = 0;
        animations.modelId = category;
        animations.actorId = 0;
        vs_battle_populateDataSlot(&animations);
    }
    func_8009AA84(0);
    if (twoHanded(category)) {
        func_8009AA84(1);
    }
    queueModel(blade->wepId, blade->material);
    if (shield != NULL) {
        queueModel(shield->base.wepId, shield->base.material);
    }
    /* the picture holds until everything is in, so a half-changed Ashley is never drawn */
    for (i = 0; i < WAIT_FRAMES && vs_battle_processObjectDataQueue() != 0; ++i) {
        vs_main_gametimeUpdate(0);
    }
    refresh();
}

void enhRingReleased(void)
{
    if (chosen != 0) {
        vs_battle_dismissTextBox(7);
        if (chosen != vs_battle_characterState->stats->weapon.index && usable(chosen)) {
            vs_battle_playMenuSelectSfx();
            equip(chosen);
        }
        chosen = 0;
    }
    func_80073554();
}
