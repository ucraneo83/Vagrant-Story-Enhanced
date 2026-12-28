/* C3: the workshop shows what a combination makes while the second item is being chosen. The original shows it only after both are
   picked. The result comes from the game's own combine functions (MENUC); differences are against the item already chosen.
   Hold L1 for the highlighted item's own numbers. edit_data.py redirects the calls. */
#include "common.h"
#include "psx/enh/config.h"
#include "src/SLUS_010.40/gameState.h"
#include "src/SLUS_010.40/inventory.h"
#include "src/SLUS_010.40/pad.h"
#include <libetc.h>

/* MENUC, in memory whenever this runs */
#define combineBlades ((void (*)(vs_InventoryBlade*, vs_InventoryBlade*, vs_InventoryBlade*, void*))0x8010B2B4)
#define combineShields ((void (*)(vs_InventoryArmor*, vs_InventoryArmor*, vs_InventoryArmor*, void*))0x8010B598)
#define combineArmor ((void (*)(vs_InventoryArmor*, vs_InventoryArmor*, vs_InventoryArmor*, void*))0x8010B80C)
#define setShieldUi ((void (*)(vs_InventoryShield*))0x801087E4)
#define TABLES (*(void**)0x8010BB58)
#define MATERIALS ((u_char*)0x8010BB30)[*(u_char*)0x8010BC80] /* what this workshop can work */
#define bladePair ((u_char*)0x8010BD10)
#define shieldPair ((u_char*)0x8010BD44)
#define armorPair ((u_char*)0x8010BD7C)
#define BLADE_SLOT *(u_char*)0x8010BC61
#define SHIELD_SLOT *(u_char*)0x8010BC6D
#define ARMOR_SLOT *(u_char*)0x8010BC79
#define shieldBuf ((vs_InventoryShield*)0x8010BD14)

extern vs_InventoryBlade* vs_mainMenu_blades;
extern short vs_mainMenu_equipmentStats[64];
extern short vs_mainMenu_strIntAgi[8];
extern char vs_mainMenu_equipmentSubtype;
extern u_char vs_mainMenu_currentStatusViewItem;
extern char* vs_battle_stringBuf; /* a pointer to the buffer */
extern void vs_mainMenu_resetStats(void);
extern void vs_mainMenu_setStatsFromBlade(int);
extern void vs_mainMenu_setStatsFromArmor(int);
extern void vs_mainMenu_setStrIntAgi(int, int, int, int);
extern void vs_mainMenu_setRangeRisk(int, int, int, int);
extern void vs_mainMenu_setDpPp(int, int, int, int);
extern void vs_mainMenu_updateStatPage(int);
extern void vs_mainMenu_setBladeRow(vs_InventoryBlade*, char**, int*, void*);
extern void vs_mainMenu_setShieldRowFromInventory(vs_InventoryShield*, char**, int*, void*);
extern void vs_mainMenu_setArmorRowFromInventory(vs_InventoryArmor*, char**, int*, void*);
extern void vs_mainmenu_setInformationMessage(char*);
extern void vs_main_bzero(void*, int);
extern void enhCompareRaw(signed char*, signed char*, signed char*, int, int);

#define END 0xE7
#define NEWLINE 0xE8

static u_char text[100] = { 0x1B, 0x28, 0x36, 0x38, 0x2F, 0x37, 0x9E, 0x8F }; /* "Result: " */
#define PREFIX 8
static int textReady = 0;

/* "Result: Khopesh", then the material line of the item's own description */
static void describe(char** row)
{
    u_char* to = text + PREFIX;
    u_char* from = (u_char*)row[0];
    u_char* line = (u_char*)row[1];

    while (*from != END && to < text + 40) {
        *to++ = *from++;
    }
    for (from = line; *from != END; ++from) {
        if (*from == NEWLINE) {
            line = from + 1;
        }
    }
    *to++ = NEWLINE;
    while (*line != END && to < text + 95) {
        *to++ = *line++;
    }
    *to = END;
    textReady = 1;
}

/* the item already chosen for the other place, or 0 to show the highlighted item as the original does */
static int partner(u_char* pair, int slot, int material)
{
    if (!ENH_CRAFT || (vs_main_buttonsState & PADL1) || !(MATERIALS >> material & 1)) {
        return 0;
    }
    return pair[2 - slot];
}

void enhCraftBlade(int index)
{
    vs_InventoryBlade* all = vs_main_inventory.blades - 1;
    vs_InventoryBlade result;
    vs_InventoryBlade* with;
    char* row[2];
    int type;
    int slot = BLADE_SLOT;
    int other = partner(bladePair, slot, all[index].material);

    if (other != 0) {
        with = &all[other];
        vs_main_bzero(&result, sizeof result);
        combineBlades(slot == 1 ? &all[index] : with, slot == 1 ? with : &all[index], &result, TABLES);
        if (result.id != 0) {
            vs_InventoryBlade* list = vs_mainMenu_blades;
            vs_mainMenu_setBladeRow(&result, row, &type, vs_battle_stringBuf);
            describe(row);
            vs_mainMenu_blades = &result;
            vs_mainMenu_setStatsFromBlade(1);
            vs_mainMenu_blades = list;
            vs_mainMenu_currentStatusViewItem = index;
            enhCompareRaw(with->classes, with->affinities, &with->strength, with->range.range, with->cost);
            return;
        }
    }
    vs_mainMenu_setStatsFromBlade(index);
}

void enhCraftShield(vs_InventoryShield* shield)
{
    vs_InventoryShield* all = vs_main_inventory.shields - 1;
    vs_InventoryShield result;
    vs_InventoryShield* with;
    char* row[2];
    int type;
    int slot = SHIELD_SLOT;
    int other = partner(shieldPair, slot, shield->base.material);

    if (other != 0) {
        with = &all[other];
        vs_main_bzero(&result, sizeof result);
        combineShields(slot == 1 ? &shield->base : &with->base, slot == 1 ? &with->base : &shield->base,
            &result.base, TABLES);
        if (result.base.id != 0) {
            vs_mainMenu_setShieldRowFromInventory(&result, row, &type, vs_battle_stringBuf);
            describe(row);
            setShieldUi(&result);
            enhCompareRaw(with->base.classes, with->base.affinities, &with->base.strength, 0, 0);
            return;
        }
    }
    setShieldUi(shield);
}

void enhCraftArmor(int index)
{
    vs_InventoryArmor* all = vs_main_inventory.armor - 1;
    vs_InventoryArmor result;
    vs_InventoryArmor* with;
    char* row[2];
    int type;
    int i;
    int slot = ARMOR_SLOT;
    int other = partner(armorPair, slot, all[index].material);

    if (other != 0) {
        with = &all[other];
        vs_main_bzero(&result, sizeof result);
        combineArmor(slot == 1 ? &all[index] : with, slot == 1 ? with : &all[index], &result, TABLES);
        if (result.id != 0) {
            result.limb = 0;
            vs_mainMenu_setArmorRowFromInventory(&result, row, &type, vs_battle_stringBuf);
            describe(row);
            /* same numbers as the original's final preview */
            vs_mainMenu_resetStats();
            for (i = 0; i < 16; ++i) {
                vs_mainMenu_equipmentStats[i] = result.classes[i & 7];
                vs_mainMenu_equipmentStats[16 + i] = result.affinities[i & 7];
            }
            for (i = 0; i < 4; ++i) {
                vs_mainMenu_equipmentStats[32 + i] = result.types[i];
            }
            vs_mainMenu_setDpPp(result.currentDp, result.maxDp, 0, 0);
            vs_mainMenu_setStrIntAgi(result.strength, result.intelligence, result.agility, 1);
            vs_mainMenu_equipmentSubtype = 16;
            vs_mainMenu_currentStatusViewItem = index;
            vs_mainMenu_updateStatPage(7);
            enhCompareRaw(with->classes, with->affinities, &with->strength, 0, 0);
            return;
        }
    }
    vs_mainMenu_setStatsFromArmor(index);
}

/* the information box under the list */
void enhCraftText(char* message)
{
    vs_mainmenu_setInformationMessage(textReady ? (char*)text : message);
    textReady = 0;
}

/* The final preview, once both are picked: same differences, against the first item */
void enhBladeResult(int range, int risk, int a, int known)
{
    vs_InventoryBlade* with = &vs_main_inventory.blades[bladePair[0] - 1];

    vs_mainMenu_setRangeRisk(range, risk, a, known);
    if (ENH_CRAFT && bladePair[0] != 0 && bladePair[1] != 0) {
        enhCompareRaw(with->classes, with->affinities, &with->strength, with->range.range, with->cost);
    }
}

void enhShieldResult(vs_InventoryShield* shield)
{
    vs_InventoryArmor* with = &vs_main_inventory.shields[shieldPair[0] - 1].base;

    setShieldUi(shield);
    if (ENH_CRAFT && shield == shieldBuf && shieldPair[0] != 0 && shieldPair[1] != 0) {
        enhCompareRaw(with->classes, with->affinities, &with->strength, 0, 0);
    }
}

void enhArmorResult(int strength, int intelligence, int agility, int known)
{
    vs_InventoryArmor* with = &vs_main_inventory.armor[armorPair[0] - 1];

    vs_mainMenu_setStrIntAgi(strength, intelligence, agility, known);
    if (ENH_CRAFT && armorPair[0] != 0 && armorPair[1] != 0) {
        enhCompareRaw(with->classes, with->affinities, &with->strength, 0, 0);
    }
}
