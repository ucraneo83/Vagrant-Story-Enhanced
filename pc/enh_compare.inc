/* Vagrant Story Enhanced: comparison in the original-style equip lists (setting enh_compare) and, for enh_craft.inc, in the workshop. Included by
 * MAINMENU's C48.c. The rules are the PlayStation patch's (psx/enh/compare.c): entries 48-62 of vs_mainMenu_equipmentStats are what to compare
 * with, entry 63 turns the game's own difference column on; the EQP column is blue where the highlighted item is better, orange where worse. */
#define ENH_MARK 0x5E11
#define ENH_BETTER 0x804020 /* the game's colors for raised and lowered values */
#define ENH_WORSE 0x204080
#define ENH_SAME 0x808080
extern int pc_enh_compare, pc_enh_craft; /* enhanced.c */
static short enh_worn[5]; /* STR, INT, AGL, range, RISK of the item to compare with */

int pc_enh_comparing(void) { return vs_mainMenu_equipmentStats[63] == ENH_MARK && vs_mainMenu_equipmentSubtype != 0; }
/* the difference column needs all three pages (7) in the original; a blade has two */
int pc_enh_stat_pages(void) { return vs_mainMenu_equipmentStats[63] == ENH_MARK ? 7 : vs_mainMenu_enabledStatPages; }
/* another item is shown: no comparison left over */
void pc_enh_plain_item(void)
{
    if (vs_mainMenu_equipmentStats[63] == ENH_MARK)
        vs_mainMenu_equipmentStats[63] = 0;
}

static void enh_mark(int differs, vs_battle_classAffinityCurrent* with, int strength, int intelligence, int agility)
{
    int i;
    if (!pc_enh_compare || !differs) {
        vs_mainMenu_equipmentStats[63] = 0;
        return;
    }
    for (i = 0; i < 7; ++i) {
        vs_mainMenu_equipmentStats[48 + i] = with->class[0][i];
        vs_mainMenu_equipmentStats[56 + i] = with->affinity[0][i];
    }
    vs_mainMenu_equipmentStats[63] = ENH_MARK;
    enh_worn[0] = strength, enh_worn[1] = intelligence, enh_worn[2] = agility;
}

void pc_enh_list_weapon(int index)
{
    vs_battle_uiWeapon* w = &vs_battle_actorStats(vs_battle_characterState)->weapon;
    vs_mainMenu_setStatsFromWeapon(index);
    enh_worn[3] = w->blade.id ? w->range.range : 0;
    enh_worn[4] = w->blade.id ? w->risk : 0;
    enh_mark(index != 0 && index != w->index, &w->classAffinityCurrent, w->currentStr, w->currentInt, w->currentAgility);
}

void pc_enh_list_shield(int index)
{
    vs_battle_uiShield* shield = &vs_battle_actorStats(vs_battle_characterState)->shield;
    vs_mainMenu_setStatsFromShield(index);
    enh_mark(index != 0 && index != shield->index, &shield->classAffinityCurrent, shield->currentStr, shield->currentInt,
        shield->currentAgility);
}

void pc_enh_list_armor(int index, int body_part)
{
    vs_battle_uiArmor* armor;
    vs_mainMenu_setStatsFromArmor(index);
    if (body_part < 1 || body_part > 6)
        return;
    armor = &vs_battle_actorStats(vs_battle_characterState)->limbs[body_part - 1].armor;
    enh_mark(index != 0 && index != armor->index, &armor->classAffinityCurrent, armor->currentStr, armor->currentInt, armor->currentAgility);
}

/* after MENU3 has filled in the highlighted accessory */
void pc_enh_list_accessory(int index)
{
    vs_battle_uiAccessory* worn = &vs_battle_actorStats(vs_battle_characterState)->accessory;
    vs_battle_classAffinityCurrent with;
    int i;
    for (i = 0; i < 7; ++i) {
        with.class[0][i] = worn->classes[i];
        with.affinity[0][i] = worn->affinities[i];
    }
    enh_mark(index != 0 && index != worn->index, &with, worn->currentStr, worn->currentInt, worn->currentAgility);
}

/* the workshop: compare with an item of the inventory */
void pc_enh_compare_raw(const signed char* classes, const signed char* affinities, int strength, int intelligence, int agility, int range,
    int risk)
{
    int i;
    for (i = 0; i < 7; ++i) {
        vs_mainMenu_equipmentStats[48 + i] = classes[i];
        vs_mainMenu_equipmentStats[56 + i] = affinities[i];
    }
    vs_mainMenu_equipmentStats[63] = ENH_MARK;
    enh_worn[0] = strength, enh_worn[1] = intelligence, enh_worn[2] = agility, enh_worn[3] = range, enh_worn[4] = risk;
}

/* a number of the EQP column: row 0-2 STR, INT, AGL (item: the highlighted one's own), 3 range, 4 RISK (less is better) */
static void enh_draw_equipped(int row, int item, int value, int xy, u_long* before)
{
    int difference = item - enh_worn[row];
    if (row == 4)
        difference = -difference;
    vs_mainMenu_renderIntColor(value, xy, difference > 0 ? ENH_BETTER : difference < 0 ? ENH_WORSE : ENH_SAME, before);
}

/* PC_CLASSIC_LAYER, but the game's own drawing (with our colors) stays while we compare */
#define ENH_CLASSIC_LAYER(kind, record, x, y, layer, ...) \
    do { \
        if (pc_enh_comparing()) { \
            PC_MENU_VIEW_LAYER(layer, __VA_ARGS__); \
        } else { \
            PC_CLASSIC_LAYER(kind, record, x, y, layer, __VA_ARGS__); \
        } \
    } while (0)
