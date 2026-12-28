/* Vagrant Story Enhanced: the original-style workshop shows what a combination makes while the second item is being chosen (setting enh_craft).
 * Included by MENUC's 168.c. As on the PlayStation (psx/enh/craft.c): the result comes from the game's own combining functions, the differences
 * are against the item already chosen, L1 held shows the highlighted item itself. */
extern int pc_enh_craft; /* enhanced.c */
extern void pc_enh_compare_raw(const signed char*, const signed char*, int, int, int, int, int); /* enh_compare.inc */
static int _combineBlades(vs_main_inventoryBlade*, vs_main_inventoryBlade*, vs_main_inventoryBlade*);
static int _combineShields(vs_main_inventoryArmor*, vs_main_inventoryArmor*, vs_main_inventoryArmor*);
static int _combineArmor(vs_main_inventoryArmor*, vs_main_inventoryArmor*, vs_main_inventoryArmor*);
static void _setShieldUi(vs_main_inventoryShield* shield);

static u_char enh_text[100] = { 0x1B, 0x28, 0x36, 0x38, 0x2F, 0x37, 0x9E, 0x8F }; /* "Result: " */
static int enh_text_ready;
static char enh_row_text[0x100];

/* "Result: Khopesh", then the material line of the item's own description */
static void enh_describe(char** row)
{
    u_char* to = enh_text + 8;
    const u_char *from = (const u_char*)row[0], *line = (const u_char*)row[1];
    while (*from != 0xE7 && to < enh_text + 40)
        *to++ = *from++;
    for (from = line; *from != 0xE7; ++from)
        if (*from == 0xE8) /* new line */
            line = from + 1;
    *to++ = 0xE8;
    while (*line != 0xE7 && to < enh_text + 95)
        *to++ = *line++;
    *to = 0xE7;
    enh_text_ready = 1;
}

/* the item already chosen for the other place, or 0 to show the highlighted item as the original does */
static int enh_partner(int other, int material)
{
    if (!pc_enh_craft || (vs_main_buttonsState & PADL1) || !((pc_workshop_material_mask(_currentWorkshop) >> material) & 1))
        return 0;
    return other;
}

static void enh_against_blade(vs_main_inventoryBlade* with)
{
    pc_enh_compare_raw(with->classes, with->affinities, with->strength, with->intelligence, with->agility, with->range.range, with->cost);
}
static void enh_against_armor(vs_main_inventoryArmor* with)
{
    pc_enh_compare_raw(with->classes, with->affinities, with->strength, with->intelligence, with->agility, 0, 0);
}

/* slot: the place being filled, 1 or 2; other: the item in the other place */
static void enh_craft_blade(int index, int slot, int chosen)
{
    vs_main_inventoryBlade* all = vs_main_inventory.blades - 1;
    static vs_main_inventoryBlade result;
    char* row[2];
    int type, i, other = enh_partner(chosen, all[index].material);
    if (other) {
        vs_main_inventoryBlade* with = &all[other];
        vs_battle_rMemzero(&result, sizeof result);
        _combineBlades(slot == 1 ? &all[index] : with, slot == 1 ? with : &all[index], &result);
        if (result.id) {
            vs_mainMenu_setBladeRow(&result, row, &type, enh_row_text);
            enh_describe(row);
            /* the same numbers as the original's final preview */
            vs_mainMenu_resetStats();
            for (i = 0; i < 16; ++i) {
                vs_mainMenu_equipmentStats[i] = result.classes[i & 7];
                vs_mainMenu_equipmentStats[16 + i] = result.affinities[i & 7];
            }
            vs_mainMenu_setDpPp(result.currentDp, result.maxDp, result.currentPp, result.maxPp);
            vs_mainMenu_setStrIntAgi(result.strength, result.intelligence, result.agility, 1);
            vs_mainMenu_setRangeRisk(result.range.range, result.cost, 0, 1);
            vs_mainMenu_equipmentSubtype = 2;
            vs_mainMenu_currentStatusViewItem = index;
            enh_against_blade(with);
            return;
        }
    }
    vs_mainMenu_setStatsFromBlade(index);
}

static void enh_craft_shield(vs_main_inventoryShield* shield, int slot, int chosen)
{
    vs_main_inventoryShield* all = vs_main_inventory.shields - 1;
    static vs_main_inventoryShield result;
    char* row[2];
    int type, other = enh_partner(chosen, shield->base.material);
    if (other) {
        vs_main_inventoryShield* with = &all[other];
        vs_battle_rMemzero(&result, sizeof result);
        _combineShields(slot == 1 ? &shield->base : &with->base, slot == 1 ? &with->base : &shield->base, &result.base);
        if (result.base.id) {
            vs_mainMenu_setShieldRowFromInventory(&result, row, &type, enh_row_text);
            enh_describe(row);
            _setShieldUi(&result);
            enh_against_armor(&with->base);
            return;
        }
    }
    _setShieldUi(shield);
}

static void enh_craft_armor(int index, int slot, int chosen)
{
    vs_main_inventoryArmor* all = vs_main_inventory.armor - 1;
    static vs_main_inventoryArmor result;
    char* row[2];
    int type, i, other = enh_partner(chosen, all[index].material);
    if (other) {
        vs_main_inventoryArmor* with = &all[other];
        vs_battle_rMemzero(&result, sizeof result);
        _combineArmor(slot == 1 ? &all[index] : with, slot == 1 ? with : &all[index], &result);
        if (result.id) {
            result.limb = 0;
            vs_mainMenu_setArmorRowFromInventory(&result, row, &type, enh_row_text);
            enh_describe(row);
            vs_mainMenu_resetStats();
            for (i = 0; i < 16; ++i) {
                vs_mainMenu_equipmentStats[i] = result.classes[i & 7];
                vs_mainMenu_equipmentStats[16 + i] = result.affinities[i & 7];
            }
            for (i = 0; i < 4; ++i)
                vs_mainMenu_equipmentStats[32 + i] = result.types[i];
            vs_mainMenu_setDpPp(result.currentDp, result.maxDp, 0, 0);
            vs_mainMenu_setStrIntAgi(result.strength, result.intelligence, result.agility, 1);
            vs_mainMenu_equipmentSubtype = 16;
            vs_mainMenu_currentStatusViewItem = index;
            vs_mainMenu_updateStatPage(7);
            enh_against_armor(with);
            return;
        }
    }
    vs_mainMenu_setStatsFromArmor(index);
}

/* the information box under the list */
static char* enh_craft_text(char* message)
{
    char* text = enh_text_ready ? (char*)enh_text : message;
    enh_text_ready = 0;
    return text;
}
