/* Vagrant Story Enhanced: "Auto equip" (Equipment's third page). Included by equip_bridge.c before its requests: the best set of gear in the bag for a
 * style, worked out with the terms of the game's own damage rules (game/battle/physical_attack_damage.zig, get_magic_attack_damage.zig), and
 * put on in one step with the steps MENU3 uses. Phantom Points are left out: they come and go in every fight. */
typedef struct {
    int inventory, group, str, intel; /* group: 0 weapon, 1 shield, else the armor's category */
    int id, limb, worn;
    int type, type_value, two_handed, wear;    /* weapons; wear: DP lost in percent */
    int types[4], classes[8], affinities[8];
} auto_gear;
enum { AUTO_POOL = N_WEAPONS + N_SHIELDS + N_ARMOR };
static auto_gear auto_pool[AUTO_POOL] __attribute__((section(".data.rood_host")));
static int auto_count;
static struct { int valid, worn[PC_UI_EQUIP_SLOTS], id[PC_UI_EQUIP_SLOTS], after[PC_UI_EQUIP_SLOTS]; } auto_back;

static int auto_wear(int now, int max) { return max ? (max - now) * 100 / max : 0; }
static void auto_worn(int out[PC_UI_EQUIP_SLOTS])
{
    int i;
    out[PC_UI_SLOT_WEAPON] = equipped_weapon(), out[PC_UI_SLOT_SHIELD] = equipped_shield();
    for (i = PC_UI_SLOT_RARM; i <= PC_UI_SLOT_ACCESSORY; ++i)
        out[i] = worn_on(i == PC_UI_SLOT_ACCESSORY ? ACCESSORY_LIMB : i - 1);
}
static int auto_id(int slot, int i)
{
    return i < 0 ? 0 : slot == PC_UI_SLOT_WEAPON ? vs_main_inventory.weapons[i].blade | vs_main_inventory.weapons[i].grip << 8
        : slot == PC_UI_SLOT_SHIELD ? vs_main_inventory.shields[i].base.id : vs_main_inventory.armor[i].id;
}

static void auto_collect(vs_battle_actor2* actor)
{
    int i, k;
    auto_count = 0;
    snap.gauge = 10;
    for (i = 0; i < N_WEAPONS; ++i) {
        vs_main_inventoryWeapon* w = &vs_main_inventory.weapons[i];
        vs_battle_uiWeapon local, *u = &local;
        auto_gear* g = &auto_pool[auto_count];
        if (!w->blade)
            continue;
        weapon_item(&snap.pool[auto_count], i, actor);
        vs_main_bzero(g, sizeof *g);
        if (w->isEquipped)
            u = &actor->weapon;
        else
            vs_battle_applyWeapon(&local, w);
        g->inventory = i, g->str = u->currentStr, g->intel = u->currentInt, g->worn = w->isEquipped != 0;
        g->type = u->damageType >= 1 && u->damageType <= 3 ? u->damageType : 1, g->type_value = (signed char)u->damageTypeValue;
        g->two_handed = snap.pool[auto_count].two_handed, g->wear = auto_wear(u->currentDp, u->maxDp);
        for (k = 0; k < 6; ++k)
            g->classes[k] = u->classAffinityCurrent.class[0][k];
        for (k = 0; k < 7; ++k)
            g->affinities[k] = (short)u->classAffinityCurrent.affinity[0][k];
        ++auto_count;
    }
    for (i = 0; i < N_SHIELDS; ++i) {
        vs_main_inventoryShield* sh = &vs_main_inventory.shields[i];
        vs_battle_uiShield local, *u = &local;
        auto_gear* g = &auto_pool[auto_count];
        if (!sh->base.id)
            continue;
        shield_item(&snap.pool[auto_count], i, actor);
        vs_main_bzero(g, sizeof *g);
        if (sh->isEquipped)
            u = &actor->shield;
        else
            vs_battle_applyShield(&local, sh);
        g->inventory = i, g->group = 1, g->str = u->currentStr, g->intel = u->currentInt, g->worn = sh->isEquipped != 0;
        g->wear = auto_wear(u->currentDp, u->maxDp);
        for (k = 0; k < 4; ++k)
            g->types[k] = (signed char)u->types[k];
        for (k = 0; k < 6; ++k)
            g->classes[k] = u->classAffinityCurrent.class[0][k];
        for (k = 0; k < 7; ++k)
            g->affinities[k] = (short)u->classAffinityCurrent.affinity[0][k];
        ++auto_count;
    }
    for (i = 0; i < N_ARMOR; ++i) {
        vs_main_inventoryArmor* a = &vs_main_inventory.armor[i];
        auto_gear* g = &auto_pool[auto_count];
        if (!a->id)
            continue;
        armor_item(&snap.pool[auto_count], i, actor);
        vs_main_bzero(g, sizeof *g);
        g->inventory = i, g->group = (u_char)a->category, g->limb = a->limb, g->worn = a->limb != 0;
        if (g->group == ACCESSORY_LIMB) {
            vs_battle_uiAccessory local, *u = &local;
            if (a->limb == ACCESSORY_LIMB)
                u = &actor->accessory;
            else
                vs_battle_applyAccessory(&local, a);
            g->str = u->currentStr, g->intel = u->currentInt;
            for (k = 0; k < 4; ++k)
                g->types[k] = (short)u->types[k];
            for (k = 0; k < 6; ++k)
                g->classes[k] = (short)u->classes[k];
            for (k = 0; k < 7; ++k)
                g->affinities[k] = (short)u->affinities[k];
        } else {
            vs_battle_uiArmor local, *u = &local;
            if (a->limb >= 1 && a->limb <= 5)
                u = &actor->limbs[a->limb - 1].armor;
            else
                vs_battle_applyArmor(&local, a);
            g->str = u->currentStr, g->intel = u->currentInt, g->wear = auto_wear(u->currentDp, u->maxDp);
            for (k = 0; k < 4; ++k)
                g->types[k] = (short)u->types[k];
            for (k = 0; k < 6; ++k)
                g->classes[k] = u->classAffinityCurrent.class[0][k];
            for (k = 0; k < 7; ++k)
                g->affinities[k] = (short)u->classAffinityCurrent.affinity[0][k];
        }
        ++auto_count;
    }
    for (i = 0; i < auto_count; ++i) { /* the gauges' scale: one for all gear in the bag */
        for (k = 0; k < PC_UI_CLASSES; ++k)
            snap.gauge = snap.pool[i].classes[k] > snap.gauge ? snap.pool[i].classes[k] : -snap.pool[i].classes[k] > snap.gauge ? -snap.pool[i].classes[k] : snap.gauge;
        for (k = 0; k < PC_UI_AFFINITIES; ++k)
            snap.gauge = snap.pool[i].affinities[k] > snap.gauge ? snap.pool[i].affinities[k] : -snap.pool[i].affinities[k] > snap.gauge ? -snap.pool[i].affinities[k] : snap.gauge;
    }
    snap.pool_count = auto_count;
}

/* Six times a class value: against one kind of foe, or (foe -1) the mean of the six. */
static int six_class(const auto_gear* g, int foe)
{
    int k, sum = 0;
    if (foe >= 0)
        return 6 * g->classes[foe];
    for (k = 0; k < 6; ++k)
        sum += g->classes[k];
    return sum;
}
static int six_elements(const auto_gear* g) /* the mean of air .. dark, six times */
{
    int k, sum = 0;
    for (k = 1; k < 7; ++k)
        sum += g->affinities[k];
    return sum;
}
/* The attack value of the physical rule, 2400 times; w, a: null for none. */
static int auto_attack(const vs_battle_actor2* actor, const auto_gear* w, const auto_gear* a, int foe)
{
    int k, best = 0, most = 0, base = actor->strength + (w ? w->str : 0) + (a ? a->str : 0), p = 0;
    if (w) {
        for (k = 0; k < 7; ++k)
            if (w->affinities[k] > most)
                most = w->affinities[k], best = k;
        p = 6 * (w->type_value + w->affinities[best] - w->wear) + six_class(w, foe);
    }
    if (a)
        p += 6 * (a->types[w ? w->type : 1] + a->affinities[best]) + six_class(a, foe);
    return base * (2400 + p);
}
/* ... of the magic rule: the elements' mean, as a set is worn for more than one spell. */
static int auto_magic(const vs_battle_actor2* actor, const auto_gear* w, const auto_gear* a)
{
    return (actor->intelligence + (w ? w->intel : 0) + (a ? a->intel : 0)) * (2400 + (w ? six_elements(w) - 6 * w->wear : 0) + (a ? six_elements(a) + 6 * a->types[0] : 0));
}
/* What a shield or a piece of armor takes off a blow (magic 0) or a spell (1), 600 times. */
static int auto_guard(const auto_gear* g, int magic, int foe)
{
    if (!g)
        return 0;
    if (magic)
        return g->intel * (600 + six_elements(g) - 6 * (g->wear / 4));
    return g->str * (600 + 2 * (g->types[1] + g->types[2] + g->types[3]) + six_class(g, foe) + 6 * g->affinities[0] - 6 * (g->wear / 4));
}
/* An accessory adds to Ashley's own strength or intelligence there. */
static int auto_own(const vs_battle_actor2* actor, const auto_gear* a, int magic, int foe)
{
    int base = (magic ? actor->intelligence : actor->strength) - 20;
    if (!a)
        return base * 600;
    return (base + (magic ? a->intel : a->str)) * (600 + (magic ? six_elements(a) + 6 * a->types[0] : 2 * (a->types[1] + a->types[2] + a->types[3]) + six_class(a, foe) + 6 * a->affinities[0]));
}

static void auto_totals(const vs_battle_actor2* actor, const int pick[PC_UI_EQUIP_SLOTS], int foe, int out[4])
{
    const auto_gear* g[PC_UI_EQUIP_SLOTS];
    int i, m;
    for (i = 0; i < PC_UI_EQUIP_SLOTS; ++i)
        g[i] = pick[i] >= 0 ? &auto_pool[pick[i]] : NULL;
    out[0] = auto_attack(actor, g[PC_UI_SLOT_WEAPON], g[PC_UI_SLOT_ACCESSORY], foe) / 2400;
    out[1] = auto_magic(actor, g[PC_UI_SLOT_WEAPON], g[PC_UI_SLOT_ACCESSORY]) / 2400;
    for (m = 0; m < 2; ++m) { /* against a blow or spell: the mean of the five places it can land */
        int sum = 0;
        for (i = PC_UI_SLOT_RARM; i <= PC_UI_SLOT_LEGS; ++i)
            sum += auto_guard(g[i], m, foe);
        out[2 + m] = (auto_own(actor, g[PC_UI_SLOT_ACCESSORY], m, foe) + auto_guard(g[PC_UI_SLOT_SHIELD], m, foe) + sum / 5) / 600;
    }
}

/* The best of a group (not `taken`): by score, then the second score, then what is worn. */
static int auto_best(int group, int taken, int magic, int foe)
{
    int i, best = -1;
    for (i = 0; i < auto_count; ++i) {
        const auto_gear *g = &auto_pool[i], *b = best >= 0 ? &auto_pool[best] : NULL;
        int d, e;
        if (g->group != group || i == taken)
            continue;
        d = b ? auto_guard(g, magic, foe) - auto_guard(b, magic, foe) : 1;
        e = b ? auto_guard(g, !magic, foe) - auto_guard(b, !magic, foe) : 0;
        if (d > 0 || (d == 0 && (e > 0 || (e == 0 && g->worn && !b->worn))))
            best = i;
    }
    return best;
}

static void auto_style(const vs_battle_actor2* actor, int style)
{
    typeof(snap.style[0])* s = &snap.style[style];
    int foe = style >= PC_UI_STYLE_CLASS ? style - PC_UI_STYLE_CLASS : -1, type = style >= PC_UI_STYLE_TYPE && style < PC_UI_STYLE_CLASS ? style - PC_UI_STYLE_TYPE + 1 : 0;
    int magic = style == PC_UI_STYLE_MAGIC, defense = style == PC_UI_STYLE_DEFENSE;
    int i, w, a, shield = auto_best(1, -1, magic, foe), one_hand = 0, best_w = -1, best_a = -1, now[PC_UI_EQUIP_SLOTS], pick[PC_UI_EQUIP_SLOTS], worn[PC_UI_EQUIP_SLOTS];
    long long best = -(1LL << 62);

    for (i = 0; i < auto_count; ++i)
        one_hand |= auto_pool[i].group == 0 && !auto_pool[i].two_handed;
    /* the weapon and the accessory together (-1: none) */
    for (w = -1; w < auto_count; ++w) {
        const auto_gear* gw = w >= 0 ? &auto_pool[w] : NULL;
        if (gw && (gw->group != 0 || (type && gw->type != type) || (defense && shield >= 0 && one_hand && gw->two_handed)))
            continue;
        for (a = -1; a < auto_count; ++a) {
            const auto_gear* ga = a >= 0 ? &auto_pool[a] : NULL;
            long long score, second;
            if (ga && ga->group != ACCESSORY_LIMB)
                continue;
            if (defense) /* the accessory guards; the weapon is the strongest that leaves a hand for the shield */
                score = auto_own(actor, ga, 0, -1), second = auto_attack(actor, gw, NULL, -1) / 2400;
            else if (magic)
                score = auto_magic(actor, gw, ga), second = auto_attack(actor, gw, ga, -1) / 2400;
            else
                score = auto_attack(actor, gw, ga, foe), second = auto_own(actor, ga, 0, foe) / 600;
            score = score * 100000 + second * 10 + (!gw || gw->worn) + (!ga || ga->worn);
            if (gw)
                score += 1LL << 60; /* (never bare hands or a bare neck while there is something) */
            if (ga)
                score += 1LL << 59;
            if (score > best)
                best = score, best_w = w, best_a = a;
        }
    }
    for (i = 0; i < PC_UI_EQUIP_SLOTS; ++i)
        pick[i] = now[i] = -1;
    pick[PC_UI_SLOT_WEAPON] = best_w, pick[PC_UI_SLOT_ACCESSORY] = best_a;
    pick[PC_UI_SLOT_SHIELD] = best_w >= 0 && auto_pool[best_w].two_handed ? -1 : shield;
    i = auto_best(part_category[1], -1, magic, foe), a = auto_best(part_category[1], i, magic, foe); /* the two arms: a glove stays on the arm it is on */
    if ((i >= 0 && auto_pool[i].limb == PC_UI_SLOT_LARM - 1) || (a >= 0 && auto_pool[a].limb == PC_UI_SLOT_RARM - 1))
        w = i, i = a, a = w;
    pick[PC_UI_SLOT_RARM] = i, pick[PC_UI_SLOT_LARM] = a;
    for (i = PC_UI_SLOT_HEAD; i <= PC_UI_SLOT_LEGS; ++i)
        pick[i] = auto_best(part_category[i - 1], -1, magic, foe);

    auto_worn(worn);
    s->changes = 0;
    for (i = 0; i < PC_UI_EQUIP_SLOTS; ++i) {
        for (w = 0; w < auto_count && worn[i] >= 0; ++w)
            if (auto_pool[w].inventory == worn[i] && (i < 2 ? auto_pool[w].group == i : auto_pool[w].group > 1))
                now[i] = w;
        s->pick[i] = pick[i], s->now[i] = now[i];
        s->changes += pick[i] != now[i];
    }
    s->ok = !type || best_w >= 0;
    auto_totals(actor, now, foe, s->before);
    auto_totals(actor, pick, foe, s->after);
}

static void auto_fill(vs_battle_actor2* actor)
{
    static unsigned key;
    static int valid;
    int i, worn[PC_UI_EQUIP_SLOTS];
    unsigned k;
    if (!actor || !resident || !pc_ui_shell_visible() || pc_ui_shell_screen() != PC_UI_SCREEN_EQUIPMENT) {
        valid = 0;
        return;
    }
    k = candidates_key(actor);
    k = hash_bytes(k, &actor->strength, sizeof actor->strength), k = hash_bytes(k, &actor->intelligence, sizeof actor->intelligence);
    if (!valid || k != key) {
        auto_collect(actor);
        for (i = 0; i < PC_UI_STYLES; ++i)
            auto_style(actor, i);
        valid = 1, key = k;
    }
    auto_worn(worn);
    for (i = 0; auto_back.valid && i < PC_UI_EQUIP_SLOTS; ++i) /* put back: while the set it put on is still worn */
        auto_back.valid = worn[i] == auto_back.after[i];
    snap.auto_valid = 1, snap.auto_undo = auto_back.valid;
}

/* The set `want` (inventory indices, -1 none) put on, one load of the models for all. */
static int auto_wear_set(const int want[PC_UI_EQUIP_SLOTS])
{
    int i, now[PC_UI_EQUIP_SLOTS];
    if (loading || !resident || !ashley() || !pc_weapon_slots_menu_can_load())
        return 0;
    auto_worn(now);
    pc_ui_equip_models_mark();
    if (now[PC_UI_SLOT_SHIELD] != want[PC_UI_SLOT_SHIELD])
        unequip_shield();
    if (now[PC_UI_SLOT_WEAPON] != want[PC_UI_SLOT_WEAPON]) {
        unequip_weapon();
        if (want[PC_UI_SLOT_WEAPON] >= 0) {
            vs_main_inventory.weapons[want[PC_UI_SLOT_WEAPON]].isEquipped = 1;
            vs_battle_equipWeapon(&vs_main_inventory.weapons[want[PC_UI_SLOT_WEAPON]]);
        }
    }
    if (now[PC_UI_SLOT_SHIELD] != want[PC_UI_SLOT_SHIELD] && want[PC_UI_SLOT_SHIELD] >= 0) {
        vs_main_inventory.shields[want[PC_UI_SLOT_SHIELD]].isEquipped = 1;
        vs_battle_equipShield(&vs_main_inventory.shields[want[PC_UI_SLOT_SHIELD]]);
    }
    for (i = PC_UI_SLOT_RARM; i <= PC_UI_SLOT_ACCESSORY; ++i) /* all off first: a glove may go to the other arm */
        if (now[i] != want[i] && now[i] >= 0)
            equip_armor(i, -1);
    for (i = PC_UI_SLOT_RARM; i <= PC_UI_SLOT_ACCESSORY; ++i)
        if (now[i] != want[i] && want[i] >= 0)
            equip_armor(i, want[i]);
    pc_ui_equip_models_reload();
    return 1;
}

static int auto_request(const pc_ui_request* r)
{
    int i, want[PC_UI_EQUIP_SLOTS];
    if (r->kind == PC_UI_REQ_AUTO) {
        if (!snap.auto_valid || r->slot < 0 || r->slot >= PC_UI_STYLES || !snap.style[r->slot].ok || !snap.style[r->slot].changes)
            return 0;
        for (i = 0; i < PC_UI_EQUIP_SLOTS; ++i)
            want[i] = snap.style[r->slot].pick[i] >= 0 ? auto_pool[snap.style[r->slot].pick[i]].inventory : -1;
        int before[PC_UI_EQUIP_SLOTS];
        auto_worn(before);
        if (!auto_wear_set(want))
            return 0;
        for (i = 0; i < PC_UI_EQUIP_SLOTS; ++i)
            auto_back.worn[i] = before[i], auto_back.id[i] = auto_id(i, before[i]);
        auto_worn(auto_back.after);
        auto_back.valid = 1;
        return 1;
    }
    if (!auto_back.valid)
        return 0;
    for (i = 0; i < PC_UI_EQUIP_SLOTS; ++i) /* (a piece that is no longer there: what is worn stays) */
        want[i] = auto_id(i, auto_back.worn[i]) == auto_back.id[i] ? auto_back.worn[i] : auto_back.after[i];
    if (!auto_wear_set(want))
        return 0;
    auto_back.valid = 0;
    return 1;
}
