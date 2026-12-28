/* Vagrant Story Enhanced: L2 held, R1 / L1 choose the next / previous carried weapon, letting L2 go equips it (setting enh_switch). Included by
 * weapon_slots.c, whose safe swap it uses. Rules as on the PlayStation (psx/enh/switch.c): carried weapons with a grip only; a two-handed weapon
 * puts the shield away and the next one-handed weapon brings it back; a stock shortcut button forgets the choice. */
extern int pc_enh_switch; /* enhanced.c */
static struct {
    int chosen;          /* weapon 1-8 shown in the box, 0 = none */
    int away, away_id;   /* the shield a two-handed weapon put away: slot 1-8 and item */
    int swapping;        /* the swap under way is ours: the shield is not the quick slots' */
    int choices, starts; /* counters (tests) */
} enh_ring;
static u_char enh_box[80];

static int enh_usable(int slot)
{
    vs_main_inventoryWeapon* w = &vs_main_inventory.weapons[slot - 1];
    return w->blade != 0 && w->grip != 0;
}

/* Wear and Phantom Points go back to the inventory before other equipment is put on, as when the menu opens */
static void enh_keep_wear(void)
{
    vs_battle_actor2* a = vs_battle_actorStats(vs_battle_characterState);
    if (a->weapon.index)
        vs_battle_copyUiWeaponStats(&vs_main_inventory.weapons[a->weapon.index - 1], &a->weapon);
    if (a->shield.index)
        vs_battle_copyUiShieldStats(&vs_main_inventory.shields[a->shield.index - 1], &a->shield);
}

/* shield_swap's shield for our swap: the one worn, or the one put away */
static vs_main_inventoryShield* enh_shield(vs_main_inventoryShield* on, int two)
{
    vs_main_inventoryShield* back;
    if (two) {
        if (on)
            enh_ring.away = on - vs_main_inventory.shields + 1, enh_ring.away_id = on->base.id;
        return NULL;
    }
    if (on || !enh_ring.away)
        return on;
    back = &vs_main_inventory.shields[enh_ring.away - 1];
    enh_ring.away = 0;
    return back->base.id && back->base.id == enh_ring.away_id ? back : NULL;
}

static u_char* enh_copy(u_char* to, const u_char* from, int limit)
{
    while (*from != 0xE7 && *from != 0xA1 && limit > 1) { /* type names end in a slash */
        if (*from >= 0xEC) /* a control code with one parameter */
            *to++ = *from++, --limit;
        *to++ = *from++, --limit;
    }
    return to;
}
static const u_char* enh_word(int index) { return (const u_char*)&vs_battle_statusStrings[vs_battle_statusStrings[index]]; }

/* "<name>", below "<type>/<affinity>   <n>/<of>" */
static void enh_show(void)
{
    vs_main_inventoryWeapon* w = &vs_main_inventory.weapons[enh_ring.chosen - 1];
    vs_main_inventoryBlade* blade = &vs_main_inventory.blades[w->blade - 1];
    u_char* to = enh_box;
    int affinity = 0, best = 0, place = 0, count = 0, i, j;

    for (i = 0; i < 7; ++i) {
        int value = blade->affinities[i];
        for (j = 0; j < 3; ++j)
            if (w->gems[j])
                value += vs_main_inventory.gems[w->gems[j] - 1].affinities[i];
        if (best < value)
            best = value, affinity = i;
    }
    for (i = 1; i <= 8; ++i)
        if (enh_usable(i))
            ++count, place += i <= enh_ring.chosen;
    *to++ = 0xF8, *to++ = 0; /* all at once */
    *to++ = 0xFB, *to++ = 4; /* same font and place as the targeting text */
    to = enh_copy(to, (const u_char*)w->name, 24);
    *to++ = 0xE8; /* new line */
    *to++ = 0xFB, *to++ = 4;
    to = enh_copy(to, enh_word(40 + blade->damageType), 8);
    *to++ = 0xA1;
    to = enh_copy(to, enh_word(44 + affinity), 8);
    *to++ = 0x8F, *to++ = 0x8F, *to++ = 0x8F;
    *to++ = place, *to++ = 0xA1, *to++ = count, *to = 0xE7;
    vs_battle_setTextBox(7, (char*)enh_box);
}

/* One step per field frame, after the pad was read; slots: L2 + R2, the base's quick slots, has the ring */
static void enh_ring_step(int ring, int slots)
{
    int pressed = vs_main_buttonsPressed.all, step = 0, from, i, tries;

    if (!ring || slots || !pc_enh_switch) { /* let go (or taken over): equip the choice */
        int slot = enh_ring.chosen;
        if (!slot)
            return;
        enh_ring.chosen = 0;
        vs_battle_dismissTextBox(7);
        if (slots || !pc_enh_switch || !enh_usable(slot) || vs_main_inventory.weapons[slot - 1].isEquipped || ring)
            return;
        if (!swap_allowed()) {
            vs_battle_playInvalidSfx();
            return;
        }
        if (vs_battle_execMode == 6)
            vs_field_endShortcutMenu();
        enh_ring.swapping = 1;
        ++enh_ring.starts;
        start_swap(&vs_main_inventory.weapons[slot - 1]);
        return;
    }
    if (pressed & 0xF0F0) { /* a stock shortcut: forget the choice, the menu needs the box */
        if (enh_ring.chosen)
            enh_ring.chosen = 0, vs_battle_textBoxes[7].state = 0;
        return;
    }
    step = pressed & PADR1 ? 1 : pressed & PADL1 ? 7 : 0;
    if (!step) {
        if (enh_ring.chosen)
            enh_show();
        return;
    }
    from = enh_ring.chosen ? enh_ring.chosen : equipped_weapon() + 1;
    i = from ? from : step == 1 ? 8 : 1;
    for (tries = 0; tries < 8; ++tries) {
        i = (i - 1 + step) % 8 + 1;
        if (enh_usable(i))
            break;
    }
    if (!enh_usable(i) || i == from || !swap_allowed()
        || (vs_menu_frameworkActionRestrictionFlags(0) & 7)) { /* 7: carrying a cube, hanging */
        vs_battle_playInvalidSfx();
        return;
    }
    if (!enh_ring.chosen)
        vs_battle_initInformationTextBox(0);
    enh_ring.chosen = i;
    ++enh_ring.choices;
    vs_battle_playMenuChangeSfx();
    enh_show();
}
void pc_enh_ring_state(int out[4]) { out[0] = enh_ring.chosen, out[1] = enh_ring.choices, out[2] = enh_ring.starts, out[3] = s.loading; }
