// Vagrant Story Enhanced: the Equipment tab's page "Auto equip" (ui_equip_draw.cpp, in its unnamed namespace): the styles, and what the chosen one would put on.
const char* const STYLE_NAMES[PC_UI_STYLES] = {"Attack", "Magic", "Defense", "Blunt", "Edged", "Piercing", "Human", "Beast", "Undead", "Phantom", "Dragon", "Evil"};
const char* const STYLE_HEADS[3] = {"Play style", "Damage type", "Against"};
const float STYLE_H = 34;

float style_y(int i) { return i * STYLE_H + (i < PC_UI_STYLE_TYPE ? 0 : i < PC_UI_STYLE_CLASS ? 1 : 2) * 24.0f; }
int style_main(int i) { return i == PC_UI_STYLE_MAGIC ? 1 : i == PC_UI_STYLE_DEFENSE ? 2 : 0; } // the total it is about

std::string style_help(int i)
{
    if (i == PC_UI_STYLE_ATTACK)
        return "The hardest blows against any foe. A two-handed weapon takes the shield off.";
    if (i == PC_UI_STYLE_MAGIC)
        return "The strongest spells, and armor that holds against spells.";
    if (i == PC_UI_STYLE_DEFENSE)
        return "The best protection from blows, with a shield and the strongest weapon for one hand.";
    if (i < PC_UI_STYLE_CLASS)
        return std::string("The hardest blows with a ") + (i == PC_UI_STYLE_TYPE ? "blunt" : i == PC_UI_STYLE_TYPE + 1 ? "edged" : "piercing") + " weapon.";
    return std::string("The hardest blows against this kind of foe, and the best armor against its blows.");
}

void auto_rows(const Frame& f, const ui::Theme& t, float x0, float x1, float y0, const pc_ui_equipment& e, const pc_ui_equip_view& v, float dt, bool reset, Pointer& m)
{
    float target = y0 + 20 + style_y(v.style);
    anim.list_y = reset ? target : approach(anim.list_y, target, dt, t.focus_grow);
    focus_band(f, t, x0, anim.list_y, x1, anim.list_y + STYLE_H);
    for (int i = 0; i < PC_UI_STYLES; ++i) {
        float ry = y0 + 20 + style_y(i), right = x1 - 12;
        const auto& s = e.style[i];
        if (i == 0 || i == PC_UI_STYLE_TYPE || i == PC_UI_STYLE_CLASS)
            label(f, t, x0, ry - 17, STYLE_HEADS[i == 0 ? 0 : i == PC_UI_STYLE_TYPE ? 1 : 2]);
        m.hit(PC_UI_MOUSE_LIST, i, x0, ry, x1, ry + STYLE_H);
        bool on = i == v.style;
        text(f, fonts.name, t.name_size, x0 + 14, ry + 5, !s.ok ? t.dim : on ? t.bone : t.ash, STYLE_NAMES[i]);
        int k = style_main(i);
        if (!s.ok)
            text_right(f, fonts.data, 12, right, ry + 10, t.dim, "None in the bag");
        else if (!s.changes)
            text_right(f, fonts.data, 12, right, ry + 10, t.gold, "On now");
        else {
            float w = delta(f, t, right, ry + 9, s.after[k] - s.before[k]);
            text_right(f, fonts.data, 12, right - (w > 44 ? w : 44) - 10, ry + 10, t.dim, k == 2 ? "Defense" : k == 1 ? "Magic" : "Attack");
        }
        f.dl->AddLine(f.p(x0, ry + STYLE_H), f.p(x1, ry + STYLE_H), t.rule, f.s(1));
    }
}

void auto_card(const Frame& f, const ui::Theme& t, float top, const pc_ui_equipment& e, const pc_ui_equip_view& v)
{
    const auto& s = e.style[v.style];
    Card c = card_box(f, t, top);
    float x = c.x + 20, xr = c.x + c.w - 20, w = xr - x, y = top + 18;
    card_begin(f);
    label(f, t, x, y, STYLE_HEADS[v.style < PC_UI_STYLE_TYPE ? 0 : v.style < PC_UI_STYLE_CLASS ? 1 : 2]);
    if (e.busy)
        spinner(f, xr - 6, y + 6, 5, t.gold);
    y += 21;
    text(f, fonts.name, 25, x, y, t.bone, STYLE_NAMES[v.style]);
    y += 34;
    y += paragraph(f, t, x, y, w, t.ash, style_help(v.style).c_str()) + 12;
    if (!s.ok) {
        y += paragraph(f, t, x, y, w, t.gold, "No weapon of this kind in the bag.") + 4;
        card_end(f, t, c, y + 12);
        return;
    }
    float c4 = xr, c3 = c4 - 62, c2 = c3 - 58;
    text_right(f, fonts.label, 10, c2, y, t.dim, "NOW", 0.22f);
    text_right(f, fonts.label, 10, c3, y, t.dim, "AFTER", 0.22f);
    y += 17;
    static const char* const TOTALS[4] = {"Attack", "Magic", "Defense", "Magic defense"};
    for (int k = 0; k < 4; ++k) {
        text(f, fonts.data, 13, x, y, t.ash, TOTALS[k]);
        text_right(f, fonts.data, 13, c2, y, t.dim, num(s.before[k]).c_str());
        text_right(f, fonts.data, 13, c3, y, t.bone, num(s.after[k]).c_str());
        delta(f, t, c4, y, s.after[k] - s.before[k]);
        y += 21;
    }
    y += 8;
    for (int i = 0; i < PC_UI_EQUIP_SLOTS; ++i) { // the eight places: what goes on, and what comes off for it
        const pc_ui_item* put = s.pick[i] >= 0 && s.pick[i] < e.pool_count ? &e.pool[s.pick[i]] : nullptr;
        const pc_ui_item* off = s.now[i] >= 0 && s.now[i] < e.pool_count ? &e.pool[s.now[i]] : nullptr;
        bool change = s.pick[i] != s.now[i];
        f.dl->AddLine(f.p(x, y), f.p(xr, y), t.rule, f.s(1));
        icon(f, SLOT_ICONS[i], x + 10, y + 16, 14, change ? t.bone : t.ash, i == PC_UI_SLOT_LARM);
        float tx = x + 30, room = xr - tx;
        std::string name = put ? put->name : "Empty";
        if (!change)
            text(f, fonts.name, 15.5f, tx, y + 6, t.dim, fit(f, fonts.name, 15.5f, name.c_str(), room).c_str());
        else {
            float nw = text(f, fonts.name, 15.5f, tx, y + 6, t.bone, fit(f, fonts.name, 15.5f, name.c_str(), room * 0.55f).c_str());
            std::string was = "for " + std::string(off ? off->name : "nothing");
            text_right(f, fonts.data, 11, xr, y + 10, t.dim, fit(f, fonts.data, 11, was.c_str(), room - nw - 12).c_str());
        }
        y += 31;
    }
    card_end(f, t, c, y + 6);
}
