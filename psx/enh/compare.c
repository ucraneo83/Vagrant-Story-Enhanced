/* C2: comparison in the equip lists. The four calls that load the highlighted item's numbers (MENU3) come here, and so do the two
   calls that draw the EQP column (MAINMENU); edit_data.py redirects them. The difference column of the class and affinity pages is
   the game's own (used by the status screen for buffs): entries 48-62 are what to compare with, entry 63 turns it on. */
#include "common.h"
#include "psx/enh/config.h"
#include "src/BATTLE/BATTLE.PRG/146C.h"
#include "src/BATTLE/BATTLE.PRG/actor.h"

extern void vs_mainMenu_setStatsFromWeapon(int);
extern void vs_mainMenu_setStatsFromShield(int);
extern void vs_mainMenu_setStatsFromArmor(int);
extern int vs_mainMenu_renderIntColor(int value, int xy, int color, u_long* before);
extern void vs_mainMenu_renderIntColorDefault(int value, int xy, u_long* before);
extern int vs_mainMenu_renderIntWithThreshold(int value, int xy, int threshold, u_long* before);
extern short vs_mainMenu_equipmentStats[64];
extern short vs_mainMenu_strIntAgi[8];

#define populateUiAccessory ((void (*)(int))0x80106BB4) /* MENU3, in memory whenever this runs */
#define ARMOR_PART (*(u_char*)0x801096A2) /* MENU3 equipArmorMenu bodyPart: 1-6 */
#define BETTER 0x804020 /* the game's colors for raised and lowered values */
#define WORSE 0x204080
#define SAME 0x808080

/* Entry 63 holds this mark while the numbers on screen are compared with something. Every function that shows another item
   clears it: most through vs_mainMenu_resetStats, the blade and grip ones through enhPlainItem below. */
#define MARK 0x5E11
#define comparing (vs_mainMenu_equipmentStats[63] == MARK && vs_mainMenu_equipmentSubtype != 0)

extern char vs_mainMenu_equipmentSubtype;
extern char vs_mainMenu_enabledStatPages;
extern void vs_mainMenu_setStrIntAgi(int, int, int, int);

static short worn[5];     /* STR, INT, AGL, range, RISK of the item to compare with */
static short shown[2];    /* range and RISK of the highlighted one come with the drawing calls */

static void compare(int differs, vs_ClassAffinityCurrent* with, int strength, int intelligence, int agility)
{
    int i;

    if (!ENH_COMPARE || !differs) {
        vs_mainMenu_equipmentStats[63] = 0;
        return;
    }
    for (i = 0; i < 7; ++i) {
        vs_mainMenu_equipmentStats[48 + i] = with->class[0][i];
        vs_mainMenu_equipmentStats[56 + i] = with->affinity[0][i];
    }
    vs_mainMenu_equipmentStats[63] = MARK;
    worn[0] = strength, worn[1] = intelligence, worn[2] = agility;
}

void enhListWeapon(int index)
{
    vs_UiWeapon* weapon = &vs_battle_characterState->stats->weapon;

    vs_mainMenu_setStatsFromWeapon(index);
    worn[3] = weapon->blade.id != 0 ? weapon->range.range : 0;
    worn[4] = weapon->blade.id != 0 ? weapon->risk : 0;
    compare(index != 0 && index != weapon->index, &weapon->classAffinityCurrent, weapon->currentStr,
        weapon->currentInt, weapon->currentAgility);
}

void enhListShield(int index)
{
    vs_UiShield* shield = &vs_battle_characterState->stats->shield;

    vs_mainMenu_setStatsFromShield(index);
    compare(index != 0 && index != shield->index, &shield->classAffinityCurrent, shield->currentStr,
        shield->currentInt, shield->currentAgility);
}

void enhListArmor(int index)
{
    int part = ARMOR_PART - 1; /* the body part whose list is open */
    vs_UiArmor* armor;

    vs_mainMenu_setStatsFromArmor(index);
    if ((u_int)part >= 6) {
        return;
    }
    armor = &vs_battle_characterState->stats->limbs[part].armor;
    compare(index != 0 && index != armor->index, &armor->classAffinityCurrent, armor->currentStr,
        armor->currentInt, armor->currentAgility);
}

void enhListAccessory(int index)
{
    vs_UiAccessory* accessory = &vs_battle_characterState->stats->accessory;
    vs_ClassAffinityCurrent with;
    int i;

    populateUiAccessory(index);
    for (i = 0; i < 7; ++i) {
        with.class[0][i] = accessory->classes[i];
        with.affinity[0][i] = accessory->affinities[i];
    }
    compare(index != 0 && index != accessory->index, &with, accessory->currentStr,
        accessory->currentInt, accessory->currentAgility);
}

/* RANGE and RISK in the EQP column: rows at y 136 and 146 */
void enhDrawRangeRisk(int value, int xy, u_long* before)
{
    int row = (xy >> 16) >= 146;
    int item = shown[row];
    int difference;

    if (!comparing) {
        vs_mainMenu_renderIntColorDefault(value, xy, before);
        return;
    }
    difference = item - worn[3 + row];
    if (row) {
        difference = -difference; /* less RISK is better */
    }
    vs_mainMenu_renderIntColor(
        value, xy, difference > 0 ? BETTER : difference < 0 ? WORSE : SAME, before);
}

/* the ORG column is drawn right before: remember the item's own number */
void enhNoteRangeRisk(int value, int xy, u_long* before)
{
    shown[(xy >> 16) >= 146] = value;
    vs_mainMenu_renderIntColorDefault(value, xy, before);
}

/* STR, INT, AGL in the EQP column: rows at y 156, 166, 176 */
void enhDrawTotal(int value, int xy, int threshold, u_long* before)
{
    int row = ((xy >> 16) - 156) / 10;

    if (comparing && (u_int)row < 3) {
        int difference = vs_mainMenu_strIntAgi[row] - worn[row];
        vs_mainMenu_renderIntColor(
            value, xy, difference > 0 ? BETTER : difference < 0 ? WORSE : SAME, before);
        return;
    }
    vs_mainMenu_renderIntWithThreshold(value, xy, threshold, before);
}

/* blades and grips are shown without clearing what was there before */
void enhPlainItem(int strength, int intelligence, int agility, int known)
{
    vs_mainMenu_equipmentStats[63] = 0;
    vs_mainMenu_setStrIntAgi(strength, intelligence, agility, known);
}

/* the difference column needs all three pages (7) in the original; a blade has two */
int enhPages(void)
{
    return vs_mainMenu_equipmentStats[63] == MARK ? 7 : vs_mainMenu_enabledStatPages;
}

/* for craft.c: compare with an item of the inventory */
void enhCompareRaw(signed char* classes, signed char* affinities, signed char* strIntAgl, int range, int risk)
{
    int i;

    for (i = 0; i < 7; ++i) {
        vs_mainMenu_equipmentStats[48 + i] = classes[i];
        vs_mainMenu_equipmentStats[56 + i] = affinities[i];
    }
    vs_mainMenu_equipmentStats[63] = MARK;
    for (i = 0; i < 3; ++i) {
        worn[i] = strIntAgl[i];
    }
    worn[3] = range, worn[4] = risk;
}
