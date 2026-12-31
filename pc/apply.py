"""Puts our changes into a clean checkout of rood-boi (the pinned commit). usage: apply.py ROOD_BOI_DIR
Every place is matched exactly, so an updated rood-boi stops here instead of being patched wrongly."""
import sys, pathlib, shutil
R = pathlib.Path(sys.argv[1]); H = pathlib.Path(__file__).resolve().parent
def sub(rel, *pairs):
    p = R / rel; s = p.read_bytes().decode('utf-8')
    for a, b in pairs:
        assert s.count(a) == 1, f'{rel}: {s.count(a)} places match: {a[:90]!r}'
        s = s.replace(a, b)
    p.write_bytes(s.encode('utf-8'))
shutil.copy(H / 'enhanced.c', R / 'pc/src/enhanced.c'); shutil.copy(H / 'glibc_compat.c', R / 'pc/src/glibc_compat.c'); shutil.copy(H / 'enhanced.zig', R / 'game/battle/enhanced.zig'); [shutil.copy(H / f, R / 'pc/src' / f) for f in ('enh_switch.inc', 'enh_compare.inc', 'enh_craft.inc')]
shutil.copytree(H / 'plugins/enhanced.look', R / 'pc/plugins/enhanced.look', dirs_exist_ok=True)
# a busy computer or a slow first start must not leave a menu plugin out: 250 ms was too short; nor may a short stall switch the displays drawn by a plugin off for a while (4 ms by the clock; its count of instructions still stops a plugin that hangs)
sub('pc/src/lua/rl_internal.h', ('double load_budget_ms = 250; ', 'double load_budget_ms = 5000;'), ('double budget_ms = 4;  ', 'double budget_ms = 100;'))
# changing the quality: the old picture buffers are released before the new ones are made (on a 4 GB card both together did not fit, and the game stopped)
p = R / 'pc/src/vk_core.c'; t = p.read_text(encoding='utf-8'); a = "/* ROOD_PERF: one line of the presenter's live Vulkan objects"; assert t.count(a) == 1
p.write_text(t.replace(a, """/* Vagrant Story Enhanced: everything queued for destruction is released now (the work that used it is finished first). */
void vk_reclaim(void)
{
    vk_flush_wait();
    vkDeviceWaitIdle(vk.device);
    for (int s = 0; s < VK_FRAMES; s++) {
        typeof(frames[0])* f = &frames[s];
        for (int i = 0; i < f->destroy_count; i++) {
            if (f->destroy[i].kind == 0)
                vk_buffer_destroy(&f->destroy[i].buffer);
            else
                vk_image_destroy(&f->destroy[i].image);
        }
        f->destroy_count = 0;
    }
}
""" + a), encoding='utf-8', newline='\n')
sub('pc/src/vk_hw.c', ('int pc_vk_hw_resize(int* scale_x, int* scale_y)\n{\n    destroy_targets();\n    vk_end_rendering();\n', 'void vk_reclaim(void); /* vk_core.c */\nint pc_vk_hw_resize(int* scale_x, int* scale_y)\n{\n    destroy_targets();\n    vk_end_rendering();\n    vk_reclaim();\n'),
    ('        fprintf(stderr, "[vk] cannot make %dx%d targets\\n", *scale_x, *scale_y);\n        destroy_targets();\n', '        fprintf(stderr, "[vk] cannot make %dx%d targets\\n", *scale_x, *scale_y);\n        destroy_targets();\n        vk_reclaim();\n'))
# ---- the rules
B = 'game/battle/'; imp = ('const c = @import("c_146C");\n', 'const c = @import("c_146C");\nconst enhanced = @import("enhanced.zig");\n')
sub(B + 'physical_attack_damage.zig', imp, ('psx.conv(c_short, attack -% defense)', 'psx.conv(c_short, enhanced.physical(action, attacker, defender, attack, defense, limb_index, sp18.@"type", sp18.sourceAffinity, nHit))'))
sub(B + 'get_magic_attack_damage.zig', imp, ('psx.conv(c_short, attack -% defense)', 'psx.conv(c_short, enhanced.magic(sourceActor, targetActor, attack, defense, limb, sp18.@"type", sp18.sourceAffinity))'))
sub(B + 'get_action_cost.zig', imp, ('    cost = @as(c_int, action.cost);\n', '    cost = enhanced.actionCost(actionId, actor, @as(c_int, action.cost));\n'))
sub(B + 'vs_battle_resolveActionTargets.zig', imp, ('_ = c._getActionCost(psx.conv(c_uint, action), @ptrCast(attacker), 1);', '_ = enhanced.payActionCost(psx.conv(c_uint, action), @ptrCast(attacker), 1);'))
sub(B + 'vs_battle_queueHitDamageAndEquipmentWear.zig', imp, ('c._adjustDpPp(@ptrCast(action), @ptrCast(source_stats), @ptrCast(target_stats), amount);', 'enhanced.adjustDpPp(action, source_stats, target_stats, amount);'))
sub(B + 'vs_battle_updateActorVitals.zig', imp, ('fn regenerateMp(actor: *v.vs_battle_actor, stats: *v.vs_battle_actor2) void {', 'fn regenerateMp(i: c_int, actor: *v.vs_battle_actor, stats: *v.vs_battle_actor2) void {'),
    ('    if (actor.weaponDrawn & 1 != 0) {\n        if (stats.weapon.currentPp', '    if (actor.weaponDrawn & 1 != 0 and enhanced.drainsPp(i)) {\n        if (stats.weapon.currentPp'),
    ('if (every(180)) {\n                                regenerateMp(actor.?, stats);', 'if (every(180)) {\n                                regenerateMp(i, actor.?, stats);'),
    ('if (every(60)) {\n                                regenerateMp(actor.?, stats);', 'if (every(60)) {\n                                regenerateMp(i, actor.?, stats);'))
sub(B + 'timing_window.zig', imp, ('    if (margin < 2) {\n        margin = 2;\n    }\n', '    if (margin < 2) {\n        margin = 2;\n    }\n    margin = enhanced.chainMargin(margin, slot.primaryTarget.target.targetActor);\n'))
sub(B + 'root.zig', ('pub const charge_skip = @import("charge_skip.zig");\n', 'pub const charge_skip = @import("charge_skip.zig");\npub const enhanced = @import("enhanced.zig");\n'))
sub('game/ownership.toml', ('    { name = "pc_charge_skip_ability", host = true, zig = "charge_skip.ability" },\n', '    { name = "pc_charge_skip_ability", host = true, zig = "charge_skip.ability" },\n    { name = "pc_enh_probe", host = true, zig = "enhanced.probe" },\n'))
sub(B + 'timing_window.zig', ('if (c.vs_battle_canTriggerBattleAbility(button) != 0) {', 'if (enhanced.chainAllowed(button) != 0) {'))
# ---- God mode, for test runs (user's rule of 29 December 2026): every place where Ashley loses HP. The fourth, a Break Art's price, is enhanced.payActionCost
sub(B + 'apply_battle_ability_effect.zig', imp, ('    const hit = arg0.?;\n    const targetActorId: c_int', '    const hit = arg0.?;\n    enhanced.shield(hit);\n    const targetActorId: c_int'))
sub(B + 'vs_battle_updateActorStatusTimers.zig', imp, ('                if (hp <= 0) hp = 1;\n', '                if (hp <= 0) hp = 1;\n                if (enhanced.god(a.actorId)) hp = 0;\n'))
sub(B + 'vs_field_checkAshleyTileTriggers.zig', imp, ('        if (stats.currentHP < 21) {\n', '        const cost = enhanced.fallCost(stats.actorId); // 20\n        if (stats.currentHP <= cost) {\n'), ('@as(c_int, stats.currentHP) - 20); // at least 21', '@as(c_int, stats.currentHP) - cost); // at least 1'),
    ('        c.vs_battle_queueActorValueLabel(psx.get(actor.stats).?.actorId, 0, std.math.minInt(c_int) | 0x14, 0);\n', '        c.vs_battle_queueActorValueLabel(psx.get(actor.stats).?.actorId, 0, std.math.minInt(c_int) | cost, 0);\n'))
# ---- why a hit is weak: the targeting sphere's "HP ..." text
sub(B + 'vs_battle_updateTargetSelectionMenu.zig', ('/// The battle state block (vs_battle_targetSphere), dereferenced.\n', 'extern fn pc_enh_target_hint(foe: c_int, limb: c_int, effect: c_int) ?[*]u8; // enhanced.zig\n\n/// The battle state block (vs_battle_targetSphere), dereferenced.\n'),
    ('    v.g.stringContext().integers[0] = @as(i32, entry.previewAmount);\n', '    if (type_ < 16 or (unk9 >> 4) == 0) {\n        if (pc_enh_target_hint(unk9, entry.limb, entry.effect)) |hint| psx.put(&v.g.stringContext().strings[1], hint);\n    }\n    v.g.stringContext().integers[0] = @as(i32, entry.previewAmount);\n'))
sub('game/ownership.toml', ('    { name = "pc_enh_probe", host = true, zig = "enhanced.probe" },\n', '    { name = "pc_enh_probe", host = true, zig = "enhanced.probe" },\n    { name = "pc_enh_target_hint", host = true, zig = "enhanced.targetHint" },\n'))
# ---- SAME BUTTON! (result 5) and clearer colors for early and late: PS1 BGR words
OLD, NEW = '0x808000, 0x608020, 0x408040, 0x208060, 0x8080', '0xB05018, 0xB07030, 0x408040, 0x1080A0, 0x0070B0, 0x2020B0'
sub(B + 'vs_battle_drawAbilityTimingResult.zig', ('"$SLOW!", "$TOO   SLOW!" };', '"$SLOW!", "$TOO   SLOW!", "$SAME   BUTTON!" };'), (f'const colors = [_]c_int{{ {OLD} }};', f'const colors = [_]c_int{{ {OLD}, 0x2020B0 }};\nconst clear_colors = [_]c_int{{ {NEW} }}; // Vagrant Story Enhanced: early blue, late gold'),
    ('        c.vs_battle_renderTextRawColor(timing[p.value], (x & 0xFFFF) | (y << 16), colors[p.value], prims);', '        if (p.value == 5) x += 10; // the text is centered: the long one stays off the edge\n        const set = if (psx.Global(c_int, "pc_enh_chain_text").ptr().* != 0) &clear_colors else &colors;\n        c.vs_battle_renderTextRawColor(timing[p.value], (x & 0xFFFF) | (y << 16), set[p.value], prims);'))
sub('pc/src/hud/hud_elements.cpp', ('"success", "slow", "too_slow" };', '"success", "slow", "too_slow", "same_button" };'), ('"", "SLOW!", "TOO SLOW!" };', '"", "SLOW!", "TOO SLOW!", "SAME BUTTON!" };'), ('0x408040, 0x208060, 0x8080 };', '0x408040, 0x208060, 0x8080, 0x2020B0 };'),
    ('return timing >= 0 && timing < 5 ? TIMINGS[timing]', 'return timing >= 0 && timing < 6 ? TIMINGS[timing]'), ('timing >= 0 && timing < 5 ? TIMING_WORDS[timing]', 'timing >= 0 && timing < 6 ? TIMING_WORDS[timing]'), ('a.timing > 4 ? 4 : a.timing', 'a.timing > 5 ? 5 : a.timing'), ('    for (int i = 0; i < 5; ++i)\n        if (!std::strcmp(name, TIMINGS[i]))', '    for (int i = 0; i < 6; ++i)\n        if (!std::strcmp(name, TIMINGS[i]))'))
sub('pc/src/hud/hud_bridge.c', ('"", "SLOW!", "TOO SLOW!" };', '"", "SLOW!", "TOO SLOW!", "SAME BUTTON!" };'), ('f.timing = p->value < 5 ? p->value : 0;', 'f.timing = p->value < 6 ? p->value : 0;'))
p = R / 'pc/src/lua/lua_api_hud.cpp'; t = p.read_text(encoding='utf-8'); assert t.count('slow or too_slow') == 2 and t.count('t > 4') == 1 and t.count('args.timing > 4') == 1
p.write_text(t.replace('slow or too_slow', 'slow, too_slow or same_button').replace('t > 4', 't > 5').replace('args.timing > 4', 'args.timing > 5'), encoding='utf-8', newline='\n')
sub('pc/plugins/rood.classic/main.lua', ('too_slow = "$TOO   SLOW!" },', 'too_slow = "$TOO   SLOW!",\n        same_button = "$SAME   BUTTON!" },'), ('      colours = { too_fast = 0x808000, fast = 0x608020, success = 0x408040, slow = 0x208060, too_slow = 0x008080 },\n',
    '      -- Vagrant Story Enhanced (setting enh_chain_text): early blue, late gold; else the game\'s\n      colours = S("enh_chain_text") and { too_fast = 0xB05018, fast = 0xB07030, success = 0x408040, slow = 0x1080A0, too_slow = 0x0070B0,\n        same_button = 0x2020B0 }\n        or { too_fast = 0x808000, fast = 0x608020, success = 0x408040, slow = 0x208060, too_slow = 0x008080, same_button = 0x2020B0 },\n'),
    ('"ui_text_word_space", "ui_text_descender_lift",\n', '"ui_text_word_space", "ui_text_descender_lift", "enh_chain_text",\n'))
# ---- the weapon switch, on the base's safe swap (which now keeps the old weapon's wear)
sub('pc/src/weapon_slots.c', ('#define SHIELD_SLOTS(shield) ((shield)->gems[3])\n', '#define SHIELD_SLOTS(shield) ((shield)->gems[3])\nstatic int equipped_weapon(void);\nstatic int swap_allowed(void);\nstatic void start_swap(vs_main_inventoryWeapon* w);\nint vs_menu_frameworkActionRestrictionFlags(int);\n#include "enh_switch.inc"\n'),
    ('    if (want == on)\n        return NULL;\n', '    if (enh_ring.swapping)\n        want = enh_shield(on, two);\n    if (want == on)\n        return NULL;\n'),
    ('    /* A two-handed weapon drops the shield, a one-handed one gets the slot\'s. */\n', '    enh_keep_wear();\n    /* A two-handed weapon drops the shield, a one-handed one gets the slot\'s. */\n'),
    ('    vs_battle_equipWeapon(w);\n\n    queue_models(', '    vs_battle_equipWeapon(w);\n    enh_ring.swapping = 0;\n\n    queue_models('),
    ('        s.loading = 0; /* something else took over the world: give up */\n', '        s.loading = 0; /* something else took over the world: give up */\n        enh_ring.swapping = 0;\n'),
    ('    if (!pc_qol_weapon_slots) {\n        /* Never on', '    if (!pc_qol_weapon_slots && !pc_enh_switch && !enh_ring.chosen) {\n        /* Never on'),
    ('    if (both) {\n        if (FIELD_MENU_CLOSED', '    both = both && pc_qol_weapon_slots;\n    if (both) {\n        if (FIELD_MENU_CLOSED'),
    ('    migrate();\n    if (mode == 6) {\n', '    enh_ring_step(mode == 6 && l2, both);\n    if (!pc_qol_weapon_slots)\n        return ret;\n    migrate();\n    if (mode == 6) {\n'))
# ---- comparison in the original-style equip lists
M = 'pc/src/game/MENU/'
sub(M + 'MAINMENU.PRG/C48.c', ('static void _renderStatPage(', '#include "../../../enh_compare.inc"\n\nstatic void _renderStatPage(') if (R / M / 'MAINMENU.PRG/C48.c').read_text(encoding='utf-8').count('static void _renderStatPage(') == 1 else ('NO _renderStatPage', ''),
    ('            && ((vs_mainMenu_enabledStatPages == 7) && (statPage != 2))) {\n\n            i = vs_mainMenu_renderIntWithThreshold(stats[j] - thresholdStats[j],', '            && ((pc_enh_stat_pages() == 7) && (statPage != 2))) {\n\n            i = vs_mainMenu_renderIntWithThreshold(stats[j] - thresholdStats[j],'),
    ('            vs_mainMenu_enabledStatPages, vs_mainMenu_equipmentSubtype };', '            pc_enh_stat_pages(), vs_mainMenu_equipmentSubtype };'),
    ('        PC_CLASSIC_LAYER(PC_CLASSIC_SITE_EQUIP_STATS, ', '        ENH_CLASSIC_LAYER(PC_CLASSIC_SITE_EQUIP_STATS, '),
    ('                vs_mainMenu_renderIntColorDefault(stat, position + 60, temp_s4);', '                if (pc_enh_comparing())\n                    enh_draw_equipped(3 + i, _rangeRiskData[i], stat, position + 60, temp_s4);\n                else\n                    vs_mainMenu_renderIntColorDefault(stat, position + 60, temp_s4);'),
    ('            vs_mainMenu_renderIntWithThreshold(\n                stat + var_a3, position + 60, new_var2 + var_a3, temp_s4);', '            if (pc_enh_comparing())\n                enh_draw_equipped(i, vs_mainMenu_strIntAgi[i], stat + var_a3, position + 60, temp_s4);\n            else\n                vs_mainMenu_renderIntWithThreshold(\n                    stat + var_a3, position + 60, new_var2 + var_a3, temp_s4);'))
sub(M + 'MAINMENU.PRG/2D10.c', ('    vs_mainMenu_setStrIntAgi(blade->strength, blade->intelligence, blade->agility, 1);', '    pc_enh_plain_item(); /* enh_compare.inc */\n    vs_mainMenu_setStrIntAgi(blade->strength, blade->intelligence, blade->agility, 1);'),
    ('    vs_mainMenu_setStrIntAgi(grip->strength, grip->intelligence, grip->agility, 1);', '    pc_enh_plain_item();\n    vs_mainMenu_setStrIntAgi(grip->strength, grip->intelligence, grip->agility, 1);'))
p = R / M / 'MAINMENU.PRG/2D10.h'; t = p.read_text(encoding='utf-8'); k = t.index('void vs_mainMenu_setBladeRow('); p.write_text(t[:k] + 'void pc_enh_plain_item(void); /* C48.c, enh_compare.inc */\n' + t[k:], encoding='utf-8', newline='\n')
sub(M + 'MENU3.PRG/16C.c', ('static void _populateUiAccessory(int accessoryId)\n', 'extern void pc_enh_list_weapon(int index), pc_enh_list_shield(int index), pc_enh_list_armor(int index, int body_part), pc_enh_list_accessory(int index); /* C48.c, enh_compare.inc */\n\nstatic void _populateUiAccessory(int accessoryId)\n'),
('        _populateUiAccessory(_equippedItem);', '        _populateUiAccessory(_equippedItem);\n        pc_enh_list_accessory(_equippedItem);'), ('vs_mainMenu_setStatsFromWeapon(_equippedItem);', 'pc_enh_list_weapon(_equippedItem);'), ('vs_mainMenu_setStatsFromShield(_equippedItem);', 'pc_enh_list_shield(_equippedItem);'), ('vs_mainMenu_setStatsFromArmor(_equippedItem);', 'pc_enh_list_armor(_equippedItem, bodyPart);'))
# ---- the workshop's preview while choosing
sub(M + 'MENUC.PRG/168.c', ('static u_char _currentWorkshop;\n', 'static u_char _currentWorkshop;\n#include "../../../enh_craft.inc"\n'),
    ('        vs_mainmenu_setInformationMessage(\n            (char*)&_itemsList[previousSelection * 64 + 16]);', '        vs_mainmenu_setInformationMessage(\n            enh_craft_text((char*)&_itemsList[previousSelection * 64 + 16]));'),
    ('        itemId = _availableItems[_itemsListWindow + _itemsListSelection];\n        if (itemId != 0) {\n            vs_mainMenu_setStatsFromBlade(itemId);\n        } else {\n            vs_mainMenu_resetStats();\n            vs_mainMenu_setRangeRisk(0, 0, 0, 1);\n        }\n        vs_mainMenu_printInformation(\n            _itemsListSelection + _itemsListWindow, _itemsListState);\n        _navigateItemsList(2);\n        selectedRow = _getSelectedRow() + 1;\n        if (selectedRow != 0) {\n            vs_mainMenu_clearMenuExcept(vs_mainMenu_menuItemIds_none);\n            if (selectedRow == -2) {\n                return -2;\n            }\n            if (selectedRow > 0) {\n                selectedRow = _availableItems[selectedRow - 1];\n            }\n            state = 2;',
     '        itemId = _availableItems[_itemsListWindow + _itemsListSelection];\n        if (itemId != 0) {\n            enh_craft_blade(itemId, vs_menu_setupCombinationBladeSlot, _combiningBladeIds[2 - vs_menu_setupCombinationBladeSlot]);\n        } else {\n            vs_mainMenu_resetStats();\n            vs_mainMenu_setRangeRisk(0, 0, 0, 1);\n        }\n        vs_mainMenu_printInformation(\n            _itemsListSelection + _itemsListWindow, _itemsListState);\n        _navigateItemsList(2);\n        selectedRow = _getSelectedRow() + 1;\n        if (selectedRow != 0) {\n            vs_mainMenu_clearMenuExcept(vs_mainMenu_menuItemIds_none);\n            if (selectedRow == -2) {\n                return -2;\n            }\n            if (selectedRow > 0) {\n                selectedRow = _availableItems[selectedRow - 1];\n            }\n            state = 2;'),
    ('            vs_mainMenu_setRangeRisk(blade->range.range, blade->cost, 0, 1);\n            vs_mainMenu_equipmentSubtype = 2;\n        }\n    } else if (var_s3 & arg0) {', '            vs_mainMenu_setRangeRisk(blade->range.range, blade->cost, 0, 1);\n            vs_mainMenu_equipmentSubtype = 2;\n            if (pc_enh_craft && var_s3 == 3)\n                enh_against_blade(&vs_main_inventory.blades[_combiningBladeIds[0] - 1]);\n        }\n    } else if (var_s3 & arg0) {'),
    ('            _setShieldUi(&vs_main_inventory.shields[itemId - 1]);', '            enh_craft_shield(&vs_main_inventory.shields[itemId - 1], vs_menu_setupCombinationShieldSlot, _itemsToCombine[2 - vs_menu_setupCombinationShieldSlot]);'),
    ('        if (shield->base.id != 0) {\n            _setShieldUi(shield);\n', '        if (shield->base.id != 0) {\n            _setShieldUi(shield);\n            if (pc_enh_craft && var_s2 == 3)\n                enh_against_armor(&vs_main_inventory.shields[_itemsToCombine[0] - 1].base);\n'),
    ('            vs_mainMenu_setStatsFromArmor(itemId);', '            enh_craft_armor(itemId, vs_menu_setupCombinationArmorSlot, _combiningArmorIds[2 - vs_menu_setupCombinationArmorSlot]);'),
    ('            vs_mainMenu_strIntAgi[6] = armor->agility;\n', '            vs_mainMenu_strIntAgi[6] = armor->agility;\n            if (pc_enh_craft && var_s2 == 3)\n                enh_against_armor(&vs_main_inventory.armor[_combiningArmorIds[0] - 1]);\n'))
# ---- the right stick as in the PlayStation patch 0.14: right looks right, up looks up, slow at first and faster further out
sub('pc/src/camera_stick.c', ('float pc_camera_stick_deadzone = 0.15f;\nfloat pc_camera_stick_curve = 1.6f;\n', 'float pc_camera_stick_deadzone = 0.25f;\nfloat pc_camera_stick_curve = 2.0f;\nextern int pc_enh_camera_tilt __attribute__((weak)); /* enhanced.c */\nstatic float enh_tilt; /* sub-unit carry */\n'),
    ('    if (pc_camera_stick_zoom && y) {\n        z *=', '    if (&pc_enh_camera_tilt && pc_enh_camera_tilt) {\n        /* half the turning speed, within the views the game itself uses (its steepest and flattest pitch) */\n        enh_tilt += y ? -y * pc_camera_stick_speed * 0.5f * (4096.0f / 360.0f) * dt : -enh_tilt;\n        int step = (int)enh_tilt, pitch = camera->values.pitch;\n        enh_tilt -= (float)step;\n        if (step) {\n            int to = pitch + step;\n            to = to < -0x300 ? -0x300 : to > -0x80 ? -0x80 : to;\n            if (pitch >= -0x300 && pitch <= -0x80)\n                camera->values.pitch = to;\n        }\n    } else if (pc_camera_stick_zoom && y) {\n        z *='),
    ('    int yaw = camera->values.yaw;\n    float zoom = s.zoom;\n', '    int yaw = camera->values.yaw, enh_pitch = camera->values.pitch;\n    float zoom = s.zoom;\n'), ('    if (camera->values.yaw == yaw && s.zoom == zoom && s.zoom_applied == s.zoom)', '    if (camera->values.yaw == yaw && camera->values.pitch == enh_pitch && s.zoom == zoom && s.zoom_applied == s.zoom)'))
p = R / 'pc/src/camera_stick.c'; t = p.read_text(encoding='utf-8'); a = 'if (pc_camera_stick_invert_x)'; assert t.count(a) >= 1; p.write_text(t.replace(a, 'if (!pc_camera_stick_invert_x) /* Vagrant Story Enhanced: right looks right unless inverted */'), encoding='utf-8', newline='\n')
# ---- Break Art prices in both menus
decl = 'extern int pc_enh_action_cost(int id, int stock); /* enhanced.c */\n'
sub('pc/src/game/MENU/MENU1.PRG/30.c', ('/**\n * Prints the HP cost of a Break Art', decl + '/**\n * Prints the HP cost of a Break Art'), ('cost = vs_main_actions[id].cost;', 'cost = pc_enh_action_cost(id, vs_main_actions[id].cost);'))
sub('pc/src/ui/abilities_bridge.c', ('static void fill_arts(void)\n', decl + 'static void fill_arts(void)\n'), ('a->cost = vs_main_actions[id].cost;', 'a->cost = pc_enh_action_cost(id, vs_main_actions[id].cost);'))
# ---- the settings and their page
S = [('damage_floor', 'Minimum damage', "Ashley's hits do at least 10% of his attack power when an enemy's defense would cancel them. Full immunities stay."),
     ('spell_floor', 'Minimum spell hit', "The same 10% minimum for Ashley's attack spells. Full immunities stay."),
     ('risk', 'Slower RISK', "Ashley's attacks and abilities build up 20% less RISK. The extra RISK of chains from the 10th hit on stays."),
     ('chain', 'Wider chains', "More time to press the button for chain abilities, mostly in the first links. Defense timing stays."),
     ('break_arts', 'Better Break Arts', "Ashley's Break Arts cost 20, 30, 40 and 55 HP instead of 25, 40, 55 and 75, and most hit harder."),
     ('wear', 'Slower wear', "Ashley's weapon wears out 25% more slowly."),
     ('pp_drain', 'Slower PP loss', "Phantom Points of Ashley's drawn weapon and shield drain half as fast.")]
S2 = [('hint', 'Weak hit notes', "The targeting sphere says why an enemy's defense cancels your hit: RESISTS, IMMUNE TO, WORN WEAPON or TOUGH."),
      ('switch', 'Weapon switch', "Hold L2 and tap R1 or L1 to choose a carried weapon; let go of L2 to equip it."),
      ('chain_text', 'Chain messages', "Says SAME BUTTON! when that ends a chain, and shows early in blue and late in gold."),
      ('compare', 'Compare gear', "In the original-style menus, equip lists compare the highlighted item with the one you wear: blue is better, orange worse."),
      ('craft', 'Workshop preview', "In the original-style menus, the workshop shows the result while you choose the second item. Hold L1 for the item itself."),
      ('camera_tilt', 'Stick tilts view', "The right stick looks up and down. Off: it zooms in and out."),
      ('soft_light', 'Soft light effects', "Flames, spells and other glows add up softly: paler, and more work for the graphics card. Off: bright and full, as on the PlayStation."),
      ('small_light', 'Faster light', "Works out the light at the size of the 3D picture instead of every pixel of the screen. Much less work for the graphics card, a little softer."),
      ('fine_scale', 'Fine enlarging', "With Faster light: the picture is enlarged to the screen along its edges, so outlines have fewer steps. Off: evenly.")]
TITLE2, HELP2 = 'Enhanced help', "Hints and shortcuts we added. Off: as in the original."
TITLE, HELP = 'Enhanced balance', "Our changes to the fights. Off: the original's rule."
ext = 'extern "C" int ' + ', '.join('pc_enh_' + k for k, _, _ in S + S2) + '; /* enhanced.c */\n'
sub('pc/src/project_settings.cpp', ('int pc_qol_skip_charging, pc_qol_skip_charging_who;\n', ext.replace('extern "C" ', 'extern ') + 'int pc_qol_skip_charging, pc_qol_skip_charging_who;\n'),
    ('    I("qol_skip_charging", pc_qol_skip_charging),', ''.join(f'    I("enh_{k}", pc_enh_{k}),\n' for k, _, _ in S + S2) + '    I("qol_skip_charging", pc_qol_skip_charging),'))
rows = ''.join(f'\n    // {t} (enhanced.c)\n    std::vector<Row>& {v} = homes[{h}];\n' + ''.join(f'    {v}.push_back(toggle("enh_{k}", "{l}",\n        "{x}", &pc_enh_{k}));\n' for k, l, x in L) for t, v, h, L in ((TITLE, 'e', 'HOME_ENHANCED', S), (TITLE2, 'eh', 'HOME_ENHANCED_HELP', S2)))
sub('pc/src/ui/ui_settings.cpp', ('extern int pc_qol_skip_charging, pc_qol_skip_charging_who;', ext.replace('extern "C" ', 'extern ') + 'extern int pc_qol_skip_charging, pc_qol_skip_charging_who;'),
    ('HOME_WALLS_CUT, HOME_WALLS_FADE, HOME_WALLS_CIRCLE, HOMES };', 'HOME_WALLS_CUT, HOME_WALLS_FADE, HOME_WALLS_CIRCLE, HOME_ENHANCED, HOME_ENHANCED_HELP, HOMES };'),
    ('"rood.options/walls_fade", "rood.options/walls_circle"};', '"rood.options/walls_fade", "rood.options/walls_circle", "rood.options/enhanced", "rood.options/enhanced_help"};'),
    ('"Fade whole walls", "See-through circle"};', f'"Fade whole walls", "See-through circle", "{TITLE}", "{TITLE2}"}};'),
    ('\n    // Gameplay\n    static const char* const map[]', rows + '\n    // Gameplay\n    static const char* const map[]'))
sub('pc/src/ui/option_pages.cpp', ('    {"rood.options/display", "Display",', f'    {{"rood.options/enhanced", "{TITLE}", "{HELP}", nullptr}},\n    {{"rood.options/enhanced_help", "{TITLE2}", "{HELP2}", nullptr}},\n    {{"rood.options/display", "Display",'))
sub('pc/plugins/rood.options/main.lua', ('  { id = "display", title = "Display",', ''.join(f'  {{ id = "{i}", title = "{t}", help = "{h}",\n    rows = {{\n      ' + ', '.join(f'"enh_{k}"' for k, _, _ in L) + ',\n    } },\n' for i, t, h, L in (('enhanced', TITLE, HELP, S), ('enhanced_help', TITLE2, HELP2, S2))) + '  { id = "display", title = "Display",'))
# ---- wide screen: what hangs over foes was still measured against the 4:3 picture's edges (0 and 320): a foe in the outer parts got no damage number and no status word, the arrow to a foe out of
# sight stood inside the picture beside a foe in plain sight, and no rain fell there. psx.worldViewSpan() gives the edges the picture really has (0 and 320 at 4:3), as rood-boi's snow already asks (documentation/43)
span = '    const span = psx.worldViewSpan();\n'
sub(B + 'vs_battle_drawActorMarker.zig', ("""                if (position.vx < 16) {
                    position.vx = 16;
""", """                const span = psx.worldViewSpan();
                if (position.vx < span[0] + 16) {
                    position.vx = psx.conv(i16, span[0] + 16);
"""), ("""                if (position.vx > 304) {
                    position.vx = 304;
""", """                if (position.vx > span[1] - 16) {
                    position.vx = psx.conv(i16, span[1] - 16);
"""))
sub(B + 'vs_battle_queueActorValueLabel.zig', ('        if (@as(u16, @bitCast(position.vx)) >= 321) return 0;\n', '        const span = psx.worldViewSpan();\n        if (position.vx < span[0] or position.vx > span[1]) return 0;\n'))
sub(B + 'vs_battle_queueActorStatusLabel.zig', ('        if (psx.conv(u16, sp10.vx) >= 0x141) return 0;\n', '        const span = psx.worldViewSpan();\n        if (sp10.vx < span[0] or sp10.vx > span[1]) return 0;\n'))
sub(B + 'vs_battle_drawActorValueLabel.zig', ('    i = @as(c_int, q.displayTextLen) -% 1;\n', span + '    i = @as(c_int, q.displayTextLen) -% 1;\n'), ('        if (psx.conv(c_uint, x +% 8) < 328) {\n', '        if (x >= span[0] - 8 and x < span[1]) {\n'))
sub(B + 'vs_battle_drawActorStatusLabel.zig', ('    const scratch = common.scratch.get();\n', '    const scratch = common.scratch.get();\n' + span), ('        if (x < 320 and x +% w >= 0) {\n', '        if (x < span[1] and x +% w >= span[0]) {\n'))
sub(B + 'vs_battle_drawLockedFloatingLabel.zig', ('    const scratch = common.scratch.get();\n', '    const scratch = common.scratch.get();\n' + span), ('        if ((x < 320) and ((x +% w) >= 0)) {\n', '        if (x < span[1] and x +% w >= span[0]) {\n'))
# (and both were held 32 dots inside the 4:3 picture: beside the foe instead of over him)
sub(B + 'vs_battle_updateAndDrawFloatingLabels.zig', ("""                if (screen[0] < 32) screen[0] = 32;
                if (screen[0] > 288) screen[0] = 288;
""", """                const span = psx.worldViewSpan();
                if (screen[0] < span[0] + 32) screen[0] = psx.conv(i16, span[0] + 32);
                if (screen[0] > span[1] - 32) screen[0] = psx.conv(i16, span[1] - 32);
"""))
sub(B + 'vs_battle_placeActorValueLabel.zig', ("""    if (pos[0] < 32) {
        pos[0] = 32;
    }
    if (pos[0] > 288) {
        pos[0] = 288;
    }
""", """    const span = psx.worldViewSpan();
    if (pos[0] < span[0] + 32) {
        pos[0] = psx.conv(c_short, span[0] + 32);
    }
    if (pos[0] > span[1] - 32) {
        pos[0] = psx.conv(c_short, span[1] - 32);
    }
"""))
sub(B + 'vs_effects_drawRainParticles.zig', ("""and psx.conv(i16, sxy0) > 0 and
                    psx.conv(i16, sxy0) < 320 and depth > 4)""", """and psx.conv(i16, sxy0) > psx.worldViewSpan()[0] and
                    psx.conv(i16, sxy0) < psx.worldViewSpan()[1] and depth > 4)"""))
# ---- effect sheets behind the room (the lightning's white sky, documentation/29): the renderer left out every effect that comes before the room's walls. They are drawn now, over empty surfaces as a model before the room is
sub('pc/src/gpu_hw.c', ("""    if (!pc_hw_active || !surface_valid)
        return;
    int drawn = 0;
""", """    if (!pc_hw_active)
        return;
    if (!surface_valid) { /* Vagrant Story Enhanced: an effect behind the whole room (lightning) is reached before the room's list */
        if (render_list_objects(list) != 3)
            return;
        flush();
        empty_surfaces(clip);
    }
    int drawn = 0;
"""), ("""            if (op->fill == 3) {
                if (surface_valid)
""", """            if (op->fill == 3) {
                if (!surface_valid && render_list_objects((uint32_t)op->first) == 3)
                    empty_surfaces(op->clip);
                if (surface_valid)
"""))
sub('pc/src/hw_registry.c', ("""    if (!pc_hw_active || !surface_valid_p)
        return;
    if (!drawn_p_has(list)""", """    if (!pc_hw_active)
        return;
    if (!surface_valid_p && render_list_objects(list) == 3)
        surface_valid_p = 1; /* (gpu_hw.c pc_hw_native_translucent: an effect before the room) */
    if (!surface_valid_p)
        return;
    if (!drawn_p_has(list)"""))
# the screen blur (SCREFF2: a character close to the lens is drawn into a picture of its own, then back blurred): nothing emptied the surfaces there, so the character was hidden by itself of the frame before and only its moving outline came through (documentation/29)
sub('pc/src/gpu_hw.c', ("""static void empty_surfaces(const int* clip)
{
""", """static int surfaces_rect[4], aside_rect[4]; /* Vagrant Story Enhanced: the drawing area of this table's surfaces, and another one emptied since */
static void empty_surfaces(const int* clip)
{
    memcpy(surfaces_rect, clip, sizeof surfaces_rect);
    aside_rect[2] = 0;
"""), ("""/* Draw list `list` into `fbo` (the live or the replay target), then keep a
""", """/* Vagrant Story Enhanced: models drawn into a picture of their own (the screen blur's, beside the display) have no surfaces of this frame there:
 * emptied once a table, or a model is hidden by itself of the frame before. */
static void surfaces_aside(const int* clip)
{
    const int* s = surfaces_rect;
    if ((clip[0] < s[0] + s[2] && s[0] < clip[0] + clip[2] && clip[1] < s[1] + s[3] && s[1] < clip[1] + clip[3])
        || !memcmp(clip, aside_rect, sizeof aside_rect))
        return;
    int kept[4];
    memcpy(kept, surfaces_rect, sizeof kept);
    empty_surfaces(clip);
    memcpy(surfaces_rect, kept, sizeof kept);
    memcpy(aside_rect, clip, sizeof aside_rect);
}
/* Draw list `list` into `fbo` (the live or the replay target), then keep a
"""), ("""    if (objects < 0 || (objects && !surface_valid))
        return 0;
""", """    if (objects < 0 || (objects && !surface_valid))
        return 0;
    if (objects)
        surfaces_aside(clip);
"""), ("""        memcpy(occlusion_rect, clip, sizeof occlusion_rect);
    }
    return 1;
""", """        memcpy(occlusion_rect, clip, sizeof occlusion_rect);
        memcpy(surfaces_rect, clip, sizeof surfaces_rect);
        aside_rect[2] = 0;
    }
    return 1;
"""))
# the same blur on a wide screen: its picture (frames.c PC_FRAME_EFFECT) shows the whole wide view, so its tiles are a copy of the screen, not 2D to be fitted into the 4:3 middle (people were a sixth too narrow and cut off by a straight edge)
sub('pc/src/gpu_hw.c', ("""        const screen_picture* p = screen_find(sampled);
        if (p) {
""", """        const screen_picture* p = screen_find(sampled);
        static const screen_picture blurred = { { 704, 256, 320, 224 }, { 704, 256 } }; /* Vagrant Story Enhanced: the screen blur's picture */
        if (!p && rects_overlap(sampled, blurred.rect) && sampled[0] >= 704 && sampled[1] >= 256 && sampled[1] + sampled[3] <= 480)
            p = &blurred;
        if (p) {
"""))
# the white haze round a vision on a wide screen: its pieces were placed one by one (some fitted into the 4:3 middle, some pulled to the side, some spread), which tore the ring. All of it is spread over the whole view
sub('pc/src/game/GIM/SCREFF2.PRG/5E8.c', ('#include <libgte.h>\n', '#include <libgte.h>\n#include "pc/src/view.h"\n#include "pc/src/draw_items.h"\n'), ("""    temp_s4 = vs_scratch_menu()->overlayOrderingTable;
""", """    temp_s4 = vs_scratch_menu()->overlayOrderingTable;
    const int first = pc_frame_count(); /* Vagrant Story Enhanced */
"""), ("""    return ((((((vs_core_mathCosineQ12(arg0 << 6) * arg1 * 0xB) >> 0xF) * var_s1) >> 6) + 0xA0) & 0xFFFF)
""", """    int x = (((vs_core_mathCosineQ12(arg0 << 6) * arg1 * 0xB) >> 0xF) * var_s1 >> 6) + 0xA0;
    if (arg1 == 0x80 && x >= 318 && x <= 320) /* the ring touches the screen's side one pixel short of it: a hole a television's edge hid */
        x = 324;
    else if (arg1 == 0x80 && x >= 0 && x <= 2)
        x = -4;
    return (x & 0xFFFF)
"""), ("""        vs_battle_modeItem((unsigned*)temp_s4, 0x220);
    }
""", """        vs_battle_modeItem((unsigned*)temp_s4, 0x220);
    }
    pc_frame_view_layer(first, PC_LAYER_VIEW_PIXELS);
"""))
# fades with the modern menus on: the game's screen fade was handed to the renderer with the original menus only, so rooms and people stayed lit under a full black (they are faded after their lighting, by that number) and only 2D went dark
sub('pc/src/draw_items.c', ("""int pc_screen_fade_present_on(void)
{
    return &pc_hw_active && pc_hw_active && (!&pc_ui_menus || !pc_ui_menus)
""", """int pc_screen_fade_present_on(void)
{
    return &pc_hw_active && pc_hw_active /* Vagrant Story Enhanced: whichever menus */
"""))
# pictures and flashes the game puts behind the room (its images at the table's far end, 0x7FE and the slots before it): the room is one mark there, linked at the same far slot, so they were drawn over all of it. The room's mark goes a few slots nearer, as its walls are in the game's own table
sub('pc/src/room_native.c', ('near_bucket = rules.near_bucket, far_bucket = rules.far_bucket;\n', 'near_bucket = rules.near_bucket, far_bucket = rules.far_bucket;\n    if (room && far_bucket > 0x7f7) /* Vagrant Story Enhanced: behind the room are images (0x7FE and the slots before it) and flashes */\n        far_bucket = 0x7f7;\n'))
# a flash that covers the screen (a particle sheet on a fixed layer) adds as the PlayStation adds, up to white, and is no lamp a few steps from the walls
sub('pc/src/render.h', ('    int effects;\n} render_rules;', '    int effects;\n    int sheet; /* Vagrant Story Enhanced: sheets over the whole screen (effect_native.c): plain adding, no glow */\n} render_rules;'), ('int render_list_effects(uint32_t list);', 'int render_list_effects(uint32_t list);\nint render_list_sheet(uint32_t list);'))
sub('pc/src/render.c', ('int render_list_effects(uint32_t id)\n{', 'int render_list_sheet(uint32_t id)\n{\n    draw_list* list = find_list(id);\n    return list && list->rules.sheet;\n}\nint render_list_effects(uint32_t id)\n{'))
sub('pc/src/vk_render.inc', ('        pc_blend_apply_effect(in->blend_effect, &style, &material);\n', '        pc_blend_apply_effect(in->blend_effect, &style, &material);\n        if (list->rules.sheet)\n            style = PC_BLEND_CLASSIC;\n'),
    ('    int world_style = settings.style[0];\n', '    extern int pc_enh_soft_light;\n    int world_style = !pc_enh_soft_light && settings.style[0] == PC_BLEND_MODERN ? PC_BLEND_CLASSIC : settings.style[0];\n'))
sub('pc/src/vk_hw.c', ('    int style = blend >= 0 && blend < 12 ? settings.style[blend >= 4 && blend < 8] : PC_BLEND_CLASSIC;\n', '    extern int pc_enh_soft_light;\n    int style = blend >= 0 && blend < 12 ? settings.style[blend >= 4 && blend < 8] : PC_BLEND_CLASSIC;\n    if (!pc_enh_soft_light && style == PC_BLEND_MODERN)\n        style = PC_BLEND_CLASSIC;\n'))
sub('pc/src/gpu_hw.c', ('        render_list_translucent_triangles(list, collect_emissive, &effects_context);\n', '        if (!render_list_sheet(list))\n            render_list_translucent_triangles(list, collect_emissive, &effects_context);\n'))
sub('pc/src/effect_native.c', ('    int drawn[MAX_NODE_TILES], kept = 0;\n', '    int drawn[MAX_NODE_TILES], kept = 0, sheet = 0;\n'),
    ('        kept += drawn[t] = x1 - x0 < 1024 && y1 - y0 < 512;\n', '        kept += drawn[t] = x1 - x0 < 1024 && y1 - y0 < 512;\n        sheet |= layered && drawn[t] && x0 <= 32 && x1 >= 288 && y0 <= 32 && y1 >= 192; /* covers the screen: the lightning */\n'),
    ('    nodes[node_count].layered = layered != 0;\n', '    nodes[node_count].layered = layered ? 1 + sheet : 0;\n'),
    ('    uint32_t lists[2] = { 0, 0 };\n', '    uint32_t lists[3] = { 0, 0, 0 };\n'), ('have_camera && layered < 2; layered++) {\n', 'have_camera && layered < 3; layered++) {\n'),
    ('            rules.effects = layered ? RENDER_EFFECTS_OVERLAY : RENDER_EFFECTS_SPRITES;\n', '            rules.effects = layered ? RENDER_EFFECTS_OVERLAY : RENDER_EFFECTS_SPRITES;\n            rules.sheet = layered == 2;\n'))
# a sprite is tested against the walls at its nearest point (so a flame does not cut into its wall); one as large as the screen (the lightning outside a window) reached the eye that way and covered every wall: it is where its centre is
sub('pc/shaders/vulkan/native.geom', ('    z_near = min(r * c.z / u.projection.y, c.z - 1.0);\n    n = vec3(0.0, 0.0, -1.0);\n', '    z_near = r > 160.0 ? 0.0 : min(r * c.z / u.projection.y, c.z - 1.0); // Vagrant Story Enhanced: a sheet over the screen stays behind the walls before it\n    n = vec3(0.0, 0.0, -1.0);\n'))
# characters right at the lens (the soldier in the foreground of a zoomed shot): the PlayStation's projection never enlarges more than twice (its division stops at H / 2), and its scenes are framed with that; in true perspective the camera was inside the man and he was not drawn. Not for the free camera
sub('pc/src/hw_cmd.h', ('    float room_slack[2], actor_window, relief_aniso, relief_footprint, ssaa;\n', '    float room_slack[2], actor_window, relief_aniso, relief_footprint, ssaa;\n    int near_clamp; /* Vagrant Story Enhanced: characters nearer than H / 2 are projected as the GTE projects them */\n'))
sub('pc/src/hw_cmd.c', ('#include "view.h"\n', '#include "view.h"\nextern int pc_live_camera_active(void) __attribute__((weak)); /* a free camera flies */\n'), ('        .actor_window = pc_native_actor_window,\n', '        .actor_window = pc_native_actor_window,\n        .near_clamp = !(pc_live_camera_active && pc_live_camera_active()),\n'))
sub('pc/src/vk_render.inc', ('    u->objects = list->rules.objects != 0;\n', '    u->objects = list->rules.objects != 0;\n    u->actor_window[3] = settings->near_clamp ? 1.0f : 0.0f;\n'))
sub('pc/shaders/vulkan/native.geom', ('    if (u.override_color.w != 0) for (int i = 0; i < 4; i++) col[i] = vec3(u.override_color.rgb);\n', """    if (u.override_color.w != 0) for (int i = 0; i < 4; i++) col[i] = vec3(u.override_color.rgb);
    if (u.actor_window.w > 0.0) // Vagrant Story Enhanced: the GTE's division stops at H / 2 (no more than twice the size)
        for (int i = 0; i < 4; i++) {
            float stop = u.projection.y * 0.5;
            if (p[i].z < stop) {
                float z = max(p[i].z, 1.0);
                p[i] = vec3(p[i].xy * (z / stop), z);
            }
        }
"""))
# a character's rim light where the picture's edge cuts him: the edge counted as an outline, a bright strip as wide as the rim
sub('pc/shaders/vulkan/scaled.frag', ('if (any(lessThan(at, lo)) || any(greaterThanEqual(at, hi))) { lit += 1.0; continue; } // past the picture\'s edge', 'if (any(lessThan(at, lo)) || any(greaterThanEqual(at, hi))) continue; // past the picture\'s edge the body goes on: no outline there (Vagrant Story Enhanced)'))
# the trail of the last picture (a tinted or enlarged copy over the scene): the game keeps its place as 4096, which the PlayStation's chip reads as 0 (11 bits); here the copy was drawn 4096 pixels away, so not at all
sub(B + 'vs_render_drawFramebufferEffect.zig', ('    if (v.g.vs_render_framebufferEffectState().* == 2) {\n', """    if (v.g.vs_render_framebufferEffectState().* == 2) {
        // Vagrant Story Enhanced: screen places are 11 bits with a sign on the PlayStation
        const wrap = struct {
            fn at(place: c_int) c_int {
                return ((place +% 1024) & 2047) -% 1024;
            }
        }.at;
        const shift_x = wrap(v.g.vs_render_framebufferEffectOffset().x);
        const shift_y = wrap(v.g.vs_render_framebufferEffectOffset().y);
"""), ('v.g.vs_render_framebufferEffectOffset().x +% 0xA0', 'shift_x +% 0xA0'), ('v.g.vs_render_framebufferEffectOffset().y +% 0x70', 'shift_y +% 0x70'),
    ('psx.conv(u16, v.g.vs_render_framebufferEffectOffset().x)', 'psx.conv(u16, shift_x)'), ('psx.conv(i16, v.g.vs_render_framebufferEffectOffset().y)', 'psx.conv(i16, shift_y)'),
    # (the copy is 223 lines high: the picture's last line stayed as it was, a bright line a television's edge hid)
    ('.{ s1 *% 64 -% 160, 0x6F }, .{ s1 *% 64 -% 96, 0x6F }', '.{ s1 *% 64 -% 160, 0x70 }, .{ s1 *% 64 -% 96, 0x70 }'), ('const uv = [4]c_int{ 0, right, 223 << 8, right | (223 << 8) };', 'const uv = [4]c_int{ 0, right, 224 << 8, right | (224 << 8) };'), ('64 | (223 << 16)', '64 | (224 << 16)'))
# Steam Deck: the window opened at 960 x 720 and went to full screen after; where that step has no effect (seen on a Deck in Gaming Mode) the game stayed a 4:3 picture in the middle of the screen. play.sh asks for the screen's size from the start, and under gamescope full screen is the desktop's mode, never another one
sub('pc/src/boot_window.c', ("""        height = 240 * (lines < 3 ? 3 : lines);
        width = height * 4 / 3;
""", """        height = 240 * (lines < 3 ? 3 : lines);
        width = height * 4 / 3;
        const char* whole = getenv("ROOD_WINDOW_DESKTOP"); /* Vagrant Story Enhanced (play.sh) */
        if (whole && *whole == '1' && mode && mode->w >= 640 && mode->h >= 480)
            width = mode->w, height = mode->h;
"""), ("""    if (test_modes())
        return 0; /* (the desktop's mode) */
""", """    if (test_modes() || getenv("GAMESCOPE_WAYLAND_DISPLAY"))
        return 0; /* (the desktop's mode) */
"""))
# opening the menu: the field's HP, MP and RISK slid out of the picture behind it, seen through its ground above the tabs
sub(B + 'vs_battle_drawBattleHud.zig', ('        v.g.vs_battle_hudSlideOffset().* +%= 0x80000;\n', """        v.g.vs_battle_hudSlideOffset().* +%= 0x80000;
        // Vagrant Story Enhanced: under the modern menu it is gone at once
        if (psx.weak(*const fn () callconv(.c) c_int, "pc_ui_shell_drawn")) |shown| {
            if (shown() != 0) {
                v.g.vs_battle_hudSlideOffset().* = 0x200000;
                return;
            }
        }
"""))
# ---- the System tab with large menus (Steam Deck: ui_scale 133): it has scrolling lists of its own, so it is laid out in the height there is; as a page of 720 its title slid under the tabs
sub('pc/src/ui/ui_draw.cpp', ("    page_begin(f, m, base + 1, f.H - 52, cur * 64 + pc_ui_shell_screen());\n", "    if (pc_ui_shell_screen() != PC_UI_SCREEN_SYSTEM || f.H < 520.0f)\n        page_begin(f, m, base + 1, f.H - 52, cur * 64 + pc_ui_shell_screen());\n"))
# ---- build list and the tests' RPC
sub('pc/tools/build_boot.py', ('"dev_rpc", "dev_layout", "charge_skip", "camera_stick"', '"dev_rpc", "dev_layout", "charge_skip", "enhanced", "glibc_compat", "camera_stick"'), ('missing = undefined - defined - libc\n', 'missing = {n for n in undefined - defined - libc if "@GLIBC_" not in n}  # (a name with a version is the C library\'s: glibc_compat.c)\n'), ('"input_record", "charge_skip", "audio_output", "engine_host"', '"input_record", "charge_skip", "enhanced", "audio_output", "engine_host"'))
sub('pc/src/dev_rpc.c', ('CUT("skip_charging"),', 'CUT("skip_charging"), CUT("enh_probe"),'), ('    } else if (!strcmp(method, "skip_charging")) {\n', '''    } else if (!strcmp(method, "enh_probe")) {
        /* Tests: a file of battle cases run through the game's own functions (enhanced.c) */
        extern int pc_enh_run_cases(const char*, const char*);
        char in[512], out[512];
        if (!params || !string_value(member(params, "in"), in, sizeof in) || !string_value(member(params, "out"), out, sizeof out)) {
            fail(peer, id, -32602, "enh_probe needs in and out");
            return;
        }
        snprintf(result, sizeof result, "{\\"cases\\":%d}", pc_enh_run_cases(in, out));
        reply(peer, id, result);
    } else if (!strcmp(method, "skip_charging")) {
'''))
# ---- their probes of the options pages know our page and variables
import re
for f in ('option_pages_probe', 'ui_settings_probe'):       # two pages more: 11 -> 13 core pages, 12 -> 14 with a plugin's
    p = R / f'pc/tests/{f}.cpp'; t = p.read_text(encoding='utf-8')
    t = re.sub(r'((?:pages|pages_count|catalog_homes)\(\) == |p < |page_title\(|pc_ui_settings_rows\(|pages_info\(|catalog_home\(|CHECK\(t == )(11|12)\b', lambda m: m[1] + str(int(m[2]) + 2), t)
    t = t.replace('"rood.options/gameplay,rood.options/display,', '"rood.options/gameplay,rood.options/enhanced,rood.options/enhanced_help,rood.options/display,').replace('"See-through circle",\n        "Display"', f'"See-through circle",\n        "{TITLE}", "{TITLE2}", "Display"')
    p.write_text(t, encoding='utf-8', newline='\n')
sub('pc/tests/ui_settings_stubs.cpp', ('int pc_qol_confirm_cross, pc_qol_field_cross_attack, pc_shortcut_menu;\n', 'int pc_qol_confirm_cross, pc_qol_field_cross_attack, pc_shortcut_menu;\nint ' + ', '.join(f'pc_enh_{k} = 1' for k, _, _ in S + S2) + ';\n'))
print('applied')

# the original look's flat texture mapping where a polygon reaches past the screen's side: how that is cut is left to the graphics driver for "noperspective" values, and one of them drew a wall white (documentation/29). Polygons wholly before the eye carry value times depth instead, which gives the same mapping however they are cut
sub('pc/shaders/vulkan/native.geom', ('int cut = 0, occl_bits = 0;\n', 'int cut = 0, occl_bits = 0;\nbool plain_flat = false, lost = false; // Vagrant Story Enhanced\n'),
    ('    v_uv_affine = v_uv_persp = uv[i];\n', '    v_uv_affine = v_uv_persp = uv[i];\n    if (plain_flat) v_color_persp *= q.z, v_uv_persp *= q.z;\n'),
    ('    v_cut = cut | (tri_edges << 1) | (occl_bits << 4);\n', '    v_cut = cut | (tri_edges << 1) | (occl_bits << 4) | (plain_flat ? 256 : 0);\n'),
    ('    corner = 0; emit(a); corner = 1; emit(b); corner = 2; emit(c);\n', '    plain_flat = u.perspective == 0 && min(p[a].z, min(p[b].z, p[c].z)) > 2.0;\n    corner = 0; emit(a); corner = 1; emit(b); corner = 2; emit(c);\n'))
sub('pc/shaders/vulkan/native_frag.glsl', ('    vec2 relief_uv = u.perspective != 0 ? v_uv_persp : v_uv_affine;\n', '    vec2 relief_uv = u.perspective != 0 ? v_uv_persp : (v_cut & 256) != 0 ? v_uv_persp * gl_FragCoord.w : v_uv_affine;\n'),
    ('    vec3 v_color = u.perspective != 0 ? v_color_persp : v_color_affine;\n    vec2 v_uv = u.perspective != 0 ? v_uv_persp : v_uv_affine;\n',
     '    vec3 v_color = u.perspective != 0 ? v_color_persp : (v_cut & 256) != 0 ? v_color_persp * gl_FragCoord.w : v_color_affine;\n    vec2 v_uv = u.perspective != 0 ? v_uv_persp : (v_cut & 256) != 0 ? v_uv_persp * gl_FragCoord.w : v_uv_affine;\n'))

# an effect's later stages: the command that sets a script register reads the register's number and then the value on the PlayStation (its machine code: jal readScriptByte, jal readScriptHalfword); the port read them the other way round, so stage 2 of an effect played stage 1 again (the summoning circle's green over the memory after it; documentation/29)
sub('game/battle/vs_effects_setScriptRegister.zig', ("""    // Object order: the value (vs_effects_readScriptHalfword) before the index (vs_effects_readScriptByte).
    const value = c.vs_effects_readScriptHalfword(@ptrCast(s));
    const index = c.vs_effects_readScriptByte(@ptrCast(s));
""", """    const index = c.vs_effects_readScriptByte(@ptrCast(s)); // Vagrant Story Enhanced: the index first, as on the PlayStation
    const value = c.vs_effects_readScriptHalfword(@ptrCast(s));
"""))

# room polygons right before the lens (documentation/29): the PlayStation loses them (the GTE's division stops at twice the size, its coordinates at +-1024, and the GPU refuses a triangle wider than 1023 or higher than 511 pixels), and the scenes' shots are framed through them: window bars, a wall's back. They are drawn behind everything else, so they hide nothing but still fill what was a hole on the PlayStation (the floor under the camera)
sub('pc/shaders/vulkan/native.geom', ('// Facing of triangle a, b, c: NCLIP on the GTE', """// Vagrant Story Enhanced: a room polygon the PlayStation would lose, see main
vec2 gte(vec3 q) {
    float k = q.z * 2.0 > u.projection.y ? u.projection.y / q.z : 2.0;
    return clamp(floor(vec2(160.0, 112.0) + q.xy * k), vec2(-1024.0), vec2(1023.0));
}
bool oversize(vec3 a, vec3 b, vec3 c) {
    vec2 A = gte(a), B = gte(b), C = gte(c), d = max(A, max(B, C)) - min(A, min(B, C));
    return d.x >= 1024.0 || d.y >= 512.0;
}
// (cut into pieces of 1 / 2^level a side: lost when the pieces at all three corners are)
bool lost_triangle(int a, int b, int c, int level) {
    if (u.actor_window.w <= 0.0) return false; // a free camera shows all
    if (level <= 0) return oversize(p[a], p[b], p[c]);
    float f = 1.0 / float(1 << level);
    return oversize(p[a], mix(p[a], p[b], f), mix(p[a], p[c], f)) && oversize(p[b], mix(p[b], p[a], f), mix(p[b], p[c], f)) && oversize(p[c], mix(p[c], p[a], f), mix(p[c], p[b], f));
}
// Facing of triangle a, b, c: NCLIP on the GTE"""),
    ('(plain_flat ? 256 : 0);\n', '(plain_flat ? 256 : 0) | (lost ? 512 : 0);\n'),
    ("    // Sort depth: the largest vertex SZ (the GTE saturates to 0..65535).\n", "    int pieces = 0;\n    // Sort depth: the largest vertex SZ (the GTE saturates to 0..65535).\n"),
    ('            subdivided = area < 0.0 || area >= 512.0;\n', '            subdivided = area < 0.0 || area >= 512.0;\n            if (subdivided) pieces = u.split.y - (sz >> 9);\n'),
    ('    tri_edges = quad ? 6 : 7;\n    triangle(0, 1, 2);\n    tri_edges = 5;\n    if (quad) triangle(1, 3, 2);\n', """    tri_edges = quad ? 6 : 7;
    lost = lost_triangle(0, 1, 2, pieces);
    if (!lost || u.forced.x == 0) triangle(0, 1, 2); // (a semi-transparent one is left out, as there)
    tri_edges = 5;
    if (quad) {
        lost = lost_triangle(1, 3, 2, pieces);
        if (!lost || u.forced.x == 0) triangle(1, 3, 2);
    }
"""))
sub('pc/shaders/vulkan/native_frag.glsl', ('    float depth = clamp(v_z / 65536.0, 0.0, 1.0);\n', '    float depth = clamp(v_z / 65536.0, 0.0, 1.0);\n    float own_depth = depth;\n    if ((v_cut & 512) != 0) depth = 0.97 + depth * 0.02; // Vagrant Story Enhanced: a polygon the PlayStation loses, behind all (native.geom)\n'),
    (': v_z > surface_z * 65536.0 * (1.0 + u.room_slack.x) + u.room_slack.y)', ': depth * 65536.0 > surface_z * 65536.0 * (1.0 + u.room_slack.x) + u.room_slack.y)'))
f = R / 'pc/shaders/vulkan/native_frag.glsl'; t = f.read_text(encoding='utf-8'); a = 'u.layer_slack == 2 ? tested : depth;'; assert t.count(a) == 2; f.write_text(t.replace(a, 'u.layer_slack == 2 ? tested : u.depth_pass != 0 ? own_depth : depth;'), encoding='utf-8')

# glowing magic circles and glyphs: the glow took the texture's colours alone, so a circle the game shades blue and lets pulse was a steady green. The entries marked "shaded" glow in the polygon's own colours (documentation/29); windows and lamps as before
sub('pc/src/emissive_internal.h', ('    bool enabled = true;', '    bool shaded = false; /* Vagrant Story Enhanced: the glow times the polygon\'s own colour */\n    bool enabled = true;'))
sub('pc/src/emissive.cpp', ('    const Json* en = j.get("enabled");\n', '    const Json* sh = j.get("shaded");\n    e.shaded = sh && sh->type == Json::Bool && sh->boolean;\n    const Json* en = j.get("enabled");\n'),
    ('"light", "light_reach", "light_lift", "enabled", "origin", "marked" });', '"light", "light_reach", "light_lift", "enabled", "origin", "marked", "shaded" });'),
    ('    j.set("strength", Json::num(tidy(e.strength)));\n    j.set("light", Json::num(tidy(e.light)));\n', '    j.set("strength", Json::num(tidy(e.strength)));\n    if (e.shaded)\n        j.set("shaded", Json::boolean_(true));\n    j.set("light", Json::num(tidy(e.light)));\n'),
    ('| (e.light > 0 ? 4 : 0));', '| (e.light > 0 ? 4 : 0) | (e.shaded ? 16 : 0));'))
sub('pc/shaders/vulkan/emissive.glsl', ('uint em_param(uint s, uint i)\n', 'vec3 emissive_shade = vec3(1.0); // Vagrant Story Enhanced: the polygon\'s colour (1: the texel as it is), for the slots with flag 16\nuint em_param(uint s, uint i)\n'),
    ('    return vec3(c) / 31.0 * tint * (float(em_param(s, 3u)) / 63.75 * amount);\n', '    if ((flags & 16u) != 0u) tint *= emissive_shade;\n    return vec3(c) / 31.0 * tint * (float(em_param(s, 3u)) / 63.75 * amount);\n'))
sub('pc/shaders/vulkan/native_frag.glsl', ('        if (u.emissive != 0)\n            emissive_apply(', '        emissive_shade = (code & 1u) != 0u ? vec3(1.0) : v_color * (255.0 / 128.0);\n        if (u.emissive != 0)\n            emissive_apply('))
f = R / 'pc/assets/emissive/catalog.json'; t = f.read_text(encoding='utf-8'); import json as _j; d = _j.loads(t)
for e in d['entries']:
    if e['id'] in ('E001', 'E005', 'E006'): e['shaded'] = True
f.write_text(_j.dumps(d, indent=1, ensure_ascii=False), encoding='utf-8')

# "Now loading" comes only when a load lasts longer than load_screen_delay, and it emptied the whole texture memory then, also what the load had brought by that time: letters, bubble paper and effects were
# missing afterwards (a slow disk, a busy computer; documentation/29). Everything was emptied when the load began, so the two frame buffers are enough
sub('pc/src/game/SLUS_010.40/main.c', ('    setRECT(&rect, 0, 0, 1024, 512);\n    pc_surface_clear(&rect, 0, 0, 0);\n    pc_load_mark("loading screen shown (delay)");', '    setRECT(&rect, 0, 0, 640, 240);\n    pc_surface_clear(&rect, 0, 0, 0);\n    pc_load_mark("loading screen shown (delay)");'))
sub('pc/shaders/vulkan/hw_frag.glsl', ('            emissive_apply(uint(eq.x) & 255u,', '            emissive_shade = (flags & 2u) != 0u ? vec3(1.0) : v_color * (255.0 / 128.0);\n            emissive_apply(uint(eq.x) & 255u,'))

# the Ashley page on a 16:10 screen (the Steam Deck; 1152 units wide): the card beside the model is made for 1280, there the sword lay over the text and the card cut the figure. The card goes under the model, as on 4:3
sub('pc/src/ui/ui_ashley_draw.cpp', ('    bool compact = f.W < 1100;\n', '    bool compact = f.W < 1240;\n'))
sub('pc/src/ui/ui_draw.cpp', ('    } else if (W >= 1100) {\n        x1 = W - t.margin_x - card_width(W);', '    } else if (W >= 1240) {\n        x1 = W - t.margin_x - card_width(W);'))

# rooms before a flat backdrop (the forest, zones 40 and 41): their rims fade into the sky's grey in the texture itself, and the added moon and sky light made them brighter than that sky, with a hard blue-white edge.
# The added light and the corner shading die out as a room surface comes near the backdrop's colour (documentation/29)
sub('pc/src/environment.h', ('int pc_env_open_sky(void);\n', 'int pc_env_open_sky(void);\n/* Vagrant Story Enhanced: the flat backdrop\'s colour, 0x01RRGGBB (0: none). */\nint pc_env_flat_backdrop(void);\n'))
p = R / 'pc/src/environment.cpp'; t = p.read_text(encoding='utf-8'); p.write_text(t + """
extern "C" int pc_env_flat_backdrop(void)
{
    const GameSky g = game_sky();
    if (g.kind != 2)
        return 0;
    int c[3];
    for (int k = 0; k < 3; k++)
        c[k] = (int)(fminf(fmaxf(g.ring[0][k], 0.0f), 1.0f) * 255.0f + 0.5f);
    return 1 << 24 | c[0] << 16 | c[1] << 8 | c[2];
}
""", encoding='utf-8')
sub('pc/src/present_header.h', ('    pc_env_gpu env;\n', '    pc_env_gpu env;\n    int env_backdrop; /* Vagrant Story Enhanced: pc_env_flat_backdrop */\n'))
sub('pc/src/present_header.c', ('    h->env_active = pc_env_gpu_get(&h->env);\n', '    h->env_active = pc_env_gpu_get(&h->env);\n    h->env_backdrop = pc_env_flat_backdrop();\n'))
sub('pc/src/vk_present.c', ('    u->env_mode[1] = 0; /* the sky\'s ambient: set once the probe field is known */\n', '    u->env_mode[1] = 0; /* the sky\'s ambient: set once the probe field is known */\n    u->env_mode[3] = pc_ph()->env_backdrop;\n'))
sub('pc/shaders/vulkan/scaled.frag', ('            if (view_mode == 11) { early = true; return vec4(bsh, 1.0); }\n', """            if (u.env_mode.w != 0 && n.a > 0.9) { // Vagrant Story Enhanced: a rim that fades into the flat backdrop stays the backdrop's colour
                vec3 backdrop = vec3(ivec3(u.env_mode.w >> 16, u.env_mode.w >> 8, u.env_mode.w) & 255) / 255.0;
                float own = smoothstep(0.04, 0.35, length(c - backdrop));
                sum *= own; spec *= own; ao = mix(1.0, ao, own); m_cav = mix(1.0, m_cav, own);
            }
            if (view_mode == 11) { early = true; return vec4(bsh, 1.0); }
"""))

# what the PlayStation darkens by subtracting (the round shadow under everyone, dark effects) hardly showed: subtracted as light, a small value takes almost nothing away. "Soft light effects" is for light that is added; subtracting stays the PlayStation's
sub('pc/src/vk_render.inc', ('        if (list->rules.sheet)\n            style = PC_BLEND_CLASSIC;\n', '        if (list->rules.sheet || (mode == 2 && style == PC_BLEND_MODERN))\n            style = PC_BLEND_CLASSIC;\n'))
sub('pc/src/vk_hw.c', ('    if (!pc_enh_soft_light && style == PC_BLEND_MODERN)\n', '    if ((!pc_enh_soft_light || (blend & 3) == 2) && style == PC_BLEND_MODERN)\n'))

# the round shadow under people and enemies shrank to a spot at the feet as soon as any lamp of the room cast real shadows, though those hardly show in most rooms: always the PlayStation's
sub('pc/src/actor_shadow.c', ('    return &pc_lights_shadows_active && pc_lights_shadows_active ? 2 : 1;\n', '    return 1;\n'))

# modern fonts: a comma or full stop slid under a wide letter ("Now," and "T-Truly," read as a W and a Y with a tail), since letters are kept apart row by row and it lies below them. It starts after the letter's right edge, as in the original
sub('pc/src/ui_text.c', ('                r->pen = fmaxf(fminf(pen, cap), floor_);\n', '                if (!spaces && (m->drawn == 44 || m->drawn == 46 || m->drawn == 58 || m->drawn == 59) && q->drawn != 44 && q->drawn != 46)\n                    floor_ = fmaxf(floor_, prev->pen + (q->x1 - m->x0 + (q->drawn == 87 ? MIN_GAP + slant * 8 : 0)) * k);\n                r->pen = fmaxf(fminf(pen, cap), floor_);\n'))

# the store of finished letter pictures fills up in a long session. Only the game's own drawing emptied it; the pass that draws the bar's text and the speech could not, so new letters fell back to the original's even cells
# among the modern font's ("S  pdd  : ..."), until something else emptied it. Now it is emptied at the start of the next frame, and ahead of time when nearly full.
# (ROOD_TEST_ATLAS_ROWS=n makes it small, ROOD_TEST_ATLAS_FULL=file full, ROOD_TEST_ATLAS_KEEP=1 leaves this out: tests)
p = R / 'pc/src/ui_upscale.c'; t = p.read_text(encoding='utf-8')
assert t.count('        full_reason = "entries";\n') >= 1 and t.count('            full_reason = "space";\n') >= 1 and t.count('    atlas_h = 512;\n') == 1 and t.count('    full_reason = "requested";\n    drop_all();\n') == 1
t = t.replace('        full_reason = "locations";\n', '        full_reason = "locations", atlas_full = 1;\n').replace('        full_reason = "entries";\n', '        full_reason = "entries", atlas_full = 1;\n').replace('            full_reason = "space";\n', '            full_reason = "space", atlas_full = 1;\n')
t = t.replace('    atlas_h = 512;\n', '    atlas_h = 512;\n    if (getenv("ROOD_TEST_ATLAS_ROWS") && atoi(getenv("ROOD_TEST_ATLAS_ROWS")) >= 64)\n        atlas_h = atoi(getenv("ROOD_TEST_ATLAS_ROWS"));\n')
t = t.replace('    full_reason = "requested";\n    drop_all();\n', '    full_reason = "requested", atlas_full = 0;\n    drop_all();\n')
t = t.replace('static const char* full_reason = "requested";\n', """static const char* full_reason = "requested";
static int atlas_full;
/* Whether to start afresh before this frame is drawn: something found no room, or little is left (not again and again: a frame may need it all). */
int pc_ui_upscale_wants_reset(unsigned vsync)
{
    static int keep = -1;
    static unsigned last;
    if (keep < 0)
        keep = getenv("ROOD_TEST_ATLAS_KEEP") != NULL;
    const int full = atlas_full, low = atlas_h && shelf_bottom + 40 > atlas_h;
    if (keep || (!full && !low) || vsync - last < (full ? 8u : 600u))
        return 0;
    last = vsync;
    return 1;
}
""", 1)
if '#include <stdlib.h>' not in t: t = '#include <stdlib.h>\n' + t
assert t.count('static int allocate(int w, int h, int* x, int* y)\n{\n') == 1
t = t.replace('static int allocate(int w, int h, int* x, int* y)\n{\n', """static int allocate(int w, int h, int* x, int* y)
{
    static const char* full_file; /* ROOD_TEST_ATLAS_FULL=file: no room from the moment the file is there until the store is emptied */
    if (!full_file)
        full_file = getenv("ROOD_TEST_ATLAS_FULL") ? getenv("ROOD_TEST_ATLAS_FULL") : "";
    if (*full_file) {
        FILE* there = fopen(full_file, "rb");
        if (there) {
            fclose(there);
            if (entry_count)
                return 0;
            remove(full_file);
        }
    }
""")
p.write_text(t, encoding='utf-8')
sub('pc/src/gpu_hw.c', ('void pc_hw_begin_ot(void)\n{ PC_HW_METER(begin_ot);\n', 'static void atlas_afresh(void);\nvoid pc_hw_begin_ot(void)\n{ PC_HW_METER(begin_ot);\n'),
    ('        text_run_flush(); /* the previous table\'s last text */\n', '        text_run_flush(); /* the previous table\'s last text */\n    atlas_afresh();\n'))
p = R / 'pc/src/gpu_hw.c'; t = p.read_text(encoding='utf-8'); p.write_text(t + """
/* Vagrant Story Enhanced: the store of letter pictures emptied between two frames when it is full (ui_upscale.c pc_ui_upscale_wants_reset). */
static void atlas_afresh(void)
{
    extern int pc_ui_upscale_wants_reset(unsigned vsync);
    if (!pc_hw_active || ui_pass_fbo || !pc_ui_upscale_wants_reset(pc_vsync_count()))
        return;
    flush();
    pc_ui_upscale_reset();
    forget_recordings();
}
""", encoding='utf-8')

# beams, trails and ribbons were never hidden by the room: in the dream after the last fight the lightning behind the cathedral's tower was drawn over it (documentation/29). The game sorts them among the walls by their distance;
# those whose slot is their distance (slot = depth / 4) are hidden behind nearer walls now. The ones the game pulls to the front, and the rings and grids, stay as they were
sub('pc/src/draw_items.h', ('    unsigned short flags, mode, clut;\n} pc_native_cell;', '    unsigned short flags, mode, clut;\n    int slot; /* Vagrant Story Enhanced: the ordering table slot the game gave it */\n} pc_native_cell;'))
sub('pc/src/prim_native.inc', ('        c->depth = prim_stage_depth[k], c->verts = prim_stage[k].verts;\n', '        c->depth = prim_stage_depth[k], c->verts = prim_stage[k].verts;\n        prim_stage[k].slot = prim_stage_depth[k];\n'))
sub('pc/src/render.h', ('    int sheet; /* Vagrant Story Enhanced', '    int sorted; /* Vagrant Story Enhanced: beams and trails at their own distance (effect_native.c effect_list_of) */\n    int sheet; /* Vagrant Story Enhanced'))
sub('pc/src/render_photo.inc', ('        || list->rules.effects != RENDER_EFFECTS_OVERLAY)\n', '        || (list->rules.effects != RENDER_EFFECTS_OVERLAY && !list->rules.sorted))\n'))
p = R / 'pc/src/effect_native.c'; t = p.read_text(encoding='utf-8'); i = t.index('#define BATCH_CELLS 16'); j = t.index('int pc_effect_batch_native('); e = t.index('\n}\n', j)
body = t[j:e]; assert body.count('patch_list') == 4 and body.count('    int key = batch_key(owner, serial);\n') == 1
body = body.replace('patch_list', 'list').replace('    int key = batch_key(owner, serial);\n', '    const uint32_t list = batch_list_of(cells, count, serial);\n    int key = batch_key(owner, serial);\n')
helper = """/* The list a batch is drawn from: the patches' (over the room), or, where most of its cells lie in the slot of their own distance, one hidden behind nearer walls. */
static uint32_t batch_list_of(const pc_native_cell* cells, int count, uint32_t serial)
{
    static uint32_t sorted_list, sorted_serial = ~0u;
    int own = 0;
    for (int k = 0; k < count; k++) {
        const pc_native_cell* c = &cells[k];
        const int n = c->ribbon ? 2 : c->verts;
        float z = 0;
        for (int v = 0; v < n; v++)
            z += patch_cam.rotation[2][0] * c->world[v][0] + patch_cam.rotation[2][1] * c->world[v][1] + patch_cam.rotation[2][2] * c->world[v][2] + patch_cam.translation[2];
        own += (float)c->slot * 4.0f + 64.0f >= z / (float)n * 0.9f;
    }
    if (own * 2 <= count)
        return patch_list;
    if (!frame_list_current(sorted_list, sorted_serial)) {
        render_rules rules;
        memset(&rules, 0, sizeof rules);
        rules.far_bucket = 0x800;
        rules.lod_bucket = 0x7fffffff;
        rules.effects = RENDER_EFFECTS_SPRITES;
        rules.sorted = 1;
        sorted_serial = serial;
        sorted_list = render_list_begin(&patch_cam, &rules);
    }
    return sorted_list ? sorted_list : patch_list;
}

"""
p.write_text(t[:i] + helper + t[i:j] + body + t[e:], encoding='utf-8')

# no rain on the cathedral's roof (zone 27, the last fight and the dream after it; documentation/29): drops under a roof are left out, and there the painted dome of clouds, a piece of the room, was taken for one:
# 72,115 of 72,369 drops hidden. A piece that spans most of the room and rises far above everything else is the sky
sub('pc/src/environment.cpp', ("""        const scene_triangle* tris = pc_scene_triangle_data(&count);
        for (int i = 0; i < count && tris; ++i) {
            const scene_triangle& t = tris[i];
            if (t.code & 2)
                continue;
""", """        const scene_triangle* tris = pc_scene_triangle_data(&count);
        /* Vagrant Story Enhanced: the room piece that is the sky, or -1 */
        struct Piece { float lo[3] = { 1e9f, 1e9f, 1e9f }, hi[3] = { -1e9f, -1e9f, -1e9f }; };
        std::vector<Piece> pieces;
        Piece room;
        for (int i = 0; i < count && tris; ++i) {
            if (tris[i].group >= pieces.size())
                pieces.resize((size_t)tris[i].group + 1);
            for (const scene_vertex& v : tris[i].vertex)
                for (int k = 0; k < 3; k++)
                    for (Piece* q : { &pieces[tris[i].group], &room })
                        q->lo[k] = fminf(q->lo[k], v.position[k]), q->hi[k] = fmaxf(q->hi[k], v.position[k]);
        }
        int sky_piece = -1;
        float top = 1e9f, next_top = 1e9f; /* (negative y is up) */
        for (size_t g = 0; g < pieces.size(); g++) {
            if (pieces[g].lo[1] < top)
                next_top = top, top = pieces[g].lo[1], sky_piece = (int)g;
            else
                next_top = fminf(next_top, pieces[g].lo[1]);
        }
        if (sky_piece >= 0 && (next_top > 1e8f || next_top - top < 1024.0f))
            sky_piece = -1;
        for (int k = 0; k < 3 && sky_piece >= 0; k += 2)
            if (pieces[sky_piece].hi[k] - pieces[sky_piece].lo[k] < 0.8f * (room.hi[k] - room.lo[k]))
                sky_piece = -1;
        for (int i = 0; i < count && tris; ++i) {
            const scene_triangle& t = tris[i];
            if (t.code & 2 || (int)t.group == sky_piece)
                continue;
"""))
# the light was worked out for every pixel of the window, on the Deck 2.7 times as many as the 3D picture has at Handheld, on a television far more (documentation/30). With "Faster light" at 1.25 times the 3D picture's lines, enlarged afterwards; text and menus stay at the window's size
sub('pc/src/vk_present.c', ("                ssaa = 1, lit_w = w * pc_hw_scale_x, lit_h = h * pc_hw_scale;\n", """                ssaa = 1, lit_w = w * pc_hw_scale_x, lit_h = h * pc_hw_scale;
            else { /* Vagrant Story Enhanced */
                extern int pc_enh_small_light, pc_enh_small_light_percent; /* enhanced.c */
                int lines = h * pc_hw_scale * pc_enh_small_light_percent / 100;
                if (pc_enh_small_light && !pc_ph()->gl_show_depth && lines >= 200 && lines * 10 < view_h * 9)
                    ssaa = 1, lit_w = (view_w * lines + view_h / 2) / view_h, lit_h = lines;
                extern int pc_enh_fine_scale; /* at the 3D picture's own size then, enlarged along the edges */
                if (ssaa && pc_enh_fine_scale && w * pc_hw_scale_x <= view_w)
                    fine_scale = 1, lit_w = w * pc_hw_scale_x, lit_h = h * pc_hw_scale;
            }
"""))
sub('pc/src/project_settings.cpp', ('    I("enh_small_light", pc_enh_small_light),\n', '    I("enh_small_light", pc_enh_small_light),\n    I("enh_small_light_percent", pc_enh_small_light_percent),\n'),
    ('int pc_qol_skip_charging, pc_qol_skip_charging_who;\n', 'extern int pc_enh_small_light_percent; /* enhanced.c */\nint pc_qol_skip_charging, pc_qol_skip_charging_who;\n'))
sub('pc/tests/ui_settings_stubs.cpp', ('pc_enh_small_light = 1, ', 'pc_enh_small_light = 0, '))
# every game picture was kept whole for the smooth motion (six images of 1024 x 512 times the resolution squared), and copied back whole for every picture in between, though the game draws into a small part of them (documentation/30: the Steam Deck,
# whose graphics and processor share one memory). Now only the tiles that differ are copied: every write to the two targets is noted where all drawing passes, at the Vulkan calls. enh_small_copy 0: whole again; ROOD_COPY_CHECK=n reads both back after every n-th copy and compares them
sub('pc/src/vk_hw.c', ("""struct pc_vk_recorded_colour {
    vk_image image;
    vk_target opening;
};
""", """struct pc_vk_recorded_colour {
    vk_image image;
    vk_target opening;
    uint32_t stale[16]; /* Vagrant Story Enhanced: the tiles (32 x 32 of the PlayStation's pixels, a row a word) where it differs from the live target */
    struct pc_vk_recorded_colour* next;
};
static struct pc_vk_recorded_colour* kept_pages;
static uint32_t replay_stale[16]; /* the same for the replay target */
static VkImage known_images[12];
static int pass_writes; /* the open pass draws into: 1 the live target, 2 the replay */
static VkRect2D pass_scissor;
static PFN_vkCmdDraw noted_draw;
static PFN_vkCmdDrawIndexed noted_draw_indexed;
static PFN_vkCmdBeginRendering noted_begin;
static PFN_vkCmdSetScissor noted_scissor;
static PFN_vkCmdClearAttachments noted_clear;
static PFN_vkCmdCopyImage noted_copy;
static PFN_vkCmdBlitImage noted_blit;
static PFN_vkCmdCopyBufferToImage noted_fill;
static PFN_vkCmdClearColorImage noted_clear_colour;
static PFN_vkCmdClearDepthStencilImage noted_clear_depth;
static void stale_add(uint32_t* stale, int x, int y, int w, int h)
{
    const int tw = 32 * vk_hw.scale_x, th = 32 * vk_hw.scale_y;
    if (w <= 0 || h <= 0 || tw <= 0 || th <= 0)
        return;
    int x0 = x < 0 ? 0 : x / tw, y0 = y < 0 ? 0 : y / th, x1 = (x + w - 1) / tw, y1 = (y + h - 1) / th;
    x1 = x1 > 31 ? 31 : x1, y1 = y1 > 15 ? 15 : y1;
    if (x1 < x0 || x + w <= 0)
        return;
    const uint32_t bits = (x1 - x0 == 31 ? ~0u : ((1u << (x1 - x0 + 1)) - 1)) << x0;
    for (int row = y0; row <= y1; row++)
        stale[row] |= bits;
}
static void target_written(int which, int x, int y, int w, int h)
{
    if (which & 3)
        stale_add(replay_stale, x, y, w, h);
    if (which & 1)
        for (struct pc_vk_recorded_colour* page = kept_pages; page; page = page->next)
            stale_add(page->stale, x, y, w, h);
}
static int target_has_image(const vk_target* t, VkImage image)
{
    return image && (image == t->color.image || image == t->normal.image || image == t->albedo.image || image == t->shade.image
        || image == t->material.image || image == t->depth.image);
}
static int target_has_view(const vk_target* t, VkImageView view)
{
    return view && (view == t->color.view || view == t->normal.view || view == t->albedo.view || view == t->shade.view
        || view == t->material.view || view == t->depth.view);
}
static void image_written(VkImage image, int x, int y, int w, int h)
{
    target_written(target_has_image(&vk_hw.live, image) | target_has_image(&vk_hw.replay, image) << 1, x, y, w, h);
    for (struct pc_vk_recorded_colour* page = kept_pages; page; page = page->next)
        if (image == page->image.image || target_has_image(&page->opening, image))
            stale_add(page->stale, x, y, w, h);
}
static VKAPI_ATTR void VKAPI_CALL noting_begin(VkCommandBuffer cmd, const VkRenderingInfo* info)
{
    pass_writes = 0;
    for (uint32_t i = 0; i <= info->colorAttachmentCount; i++) {
        const VkRenderingAttachmentInfo* a = i < info->colorAttachmentCount ? &info->pColorAttachments[i] : info->pDepthAttachment;
        if (a)
            pass_writes |= target_has_view(&vk_hw.live, a->imageView) | target_has_view(&vk_hw.replay, a->imageView) << 1;
    }
    noted_begin(cmd, info);
}
static VKAPI_ATTR void VKAPI_CALL noting_scissor(VkCommandBuffer cmd, uint32_t first, uint32_t count, const VkRect2D* rects)
{
    pass_scissor = rects[0];
    noted_scissor(cmd, first, count, rects);
}
static int copy_checked; /* ROOD_COPY_CHECK; below 0: the check's own test, drawing is not noted, so it must find faults */
static void pass_drawn(void)
{
    if (pass_writes && copy_checked >= 0)
        target_written(pass_writes, pass_scissor.offset.x, pass_scissor.offset.y, (int)pass_scissor.extent.width, (int)pass_scissor.extent.height);
}
static VKAPI_ATTR void VKAPI_CALL noting_draw(VkCommandBuffer cmd, uint32_t n, uint32_t instances, uint32_t first, uint32_t first_instance)
{
    pass_drawn();
    noted_draw(cmd, n, instances, first, first_instance);
}
static VKAPI_ATTR void VKAPI_CALL noting_draw_indexed(VkCommandBuffer cmd, uint32_t n, uint32_t instances, uint32_t first, int32_t offset, uint32_t first_instance)
{
    pass_drawn();
    noted_draw_indexed(cmd, n, instances, first, offset, first_instance);
}
static VKAPI_ATTR void VKAPI_CALL noting_clear(VkCommandBuffer cmd, uint32_t n, const VkClearAttachment* what, uint32_t count, const VkClearRect* rects)
{
    if (pass_writes)
        for (uint32_t i = 0; i < count; i++)
            target_written(pass_writes, rects[i].rect.offset.x, rects[i].rect.offset.y, (int)rects[i].rect.extent.width, (int)rects[i].rect.extent.height);
    noted_clear(cmd, n, what, count, rects);
}
static VKAPI_ATTR void VKAPI_CALL noting_copy(VkCommandBuffer cmd, VkImage from, VkImageLayout a, VkImage to, VkImageLayout b, uint32_t n, const VkImageCopy* r)
{
    for (uint32_t i = 0; i < n; i++)
        image_written(to, r[i].dstOffset.x, r[i].dstOffset.y, (int)r[i].extent.width, (int)r[i].extent.height);
    noted_copy(cmd, from, a, to, b, n, r);
}
static VKAPI_ATTR void VKAPI_CALL noting_blit(VkCommandBuffer cmd, VkImage from, VkImageLayout a, VkImage to, VkImageLayout b, uint32_t n, const VkImageBlit* r, VkFilter f)
{
    for (uint32_t i = 0; i < n; i++) {
        const VkOffset3D *p = &r[i].dstOffsets[0], *q = &r[i].dstOffsets[1];
        image_written(to, p->x < q->x ? p->x : q->x, p->y < q->y ? p->y : q->y, abs(q->x - p->x), abs(q->y - p->y));
    }
    noted_blit(cmd, from, a, to, b, n, r, f);
}
static VKAPI_ATTR void VKAPI_CALL noting_fill(VkCommandBuffer cmd, VkBuffer from, VkImage to, VkImageLayout b, uint32_t n, const VkBufferImageCopy* r)
{
    for (uint32_t i = 0; i < n; i++)
        image_written(to, r[i].imageOffset.x, r[i].imageOffset.y, (int)r[i].imageExtent.width, (int)r[i].imageExtent.height);
    noted_fill(cmd, from, to, b, n, r);
}
static VKAPI_ATTR void VKAPI_CALL noting_clear_colour(VkCommandBuffer cmd, VkImage to, VkImageLayout b, const VkClearColorValue* c, uint32_t n, const VkImageSubresourceRange* r)
{
    image_written(to, 0, 0, 1 << 20, 1 << 20);
    noted_clear_colour(cmd, to, b, c, n, r);
}
static VKAPI_ATTR void VKAPI_CALL noting_clear_depth(VkCommandBuffer cmd, VkImage to, VkImageLayout b, const VkClearDepthStencilValue* c, uint32_t n, const VkImageSubresourceRange* r)
{
    image_written(to, 0, 0, 1 << 20, 1 << 20);
    noted_clear_depth(cmd, to, b, c, n, r);
}
/* Notes begin (again after a lost device: its calls are loaded anew), or the targets are other images: nothing is known to be equal. */
static void notes_ready(void)
{
    int fresh = 0;
#define NOTE(call, real, ours) if (call != ours) real = call, call = ours, fresh = 1;
    NOTE(vkCmdDraw, noted_draw, noting_draw)
    NOTE(vkCmdDrawIndexed, noted_draw_indexed, noting_draw_indexed)
    NOTE(vkCmdBeginRendering, noted_begin, noting_begin)
    NOTE(vkCmdSetScissor, noted_scissor, noting_scissor)
    NOTE(vkCmdClearAttachments, noted_clear, noting_clear)
    NOTE(vkCmdCopyImage, noted_copy, noting_copy)
    NOTE(vkCmdBlitImage, noted_blit, noting_blit)
    NOTE(vkCmdCopyBufferToImage, noted_fill, noting_fill)
    NOTE(vkCmdClearColorImage, noted_clear_colour, noting_clear_colour)
    NOTE(vkCmdClearDepthStencilImage, noted_clear_depth, noting_clear_depth)
#undef NOTE
    const vk_target* t[2] = { &vk_hw.live, &vk_hw.replay };
    VkImage now[12];
    for (int i = 0; i < 2; i++)
        now[i * 6] = t[i]->color.image, now[i * 6 + 1] = t[i]->normal.image, now[i * 6 + 2] = t[i]->albedo.image, now[i * 6 + 3] = t[i]->shade.image,
        now[i * 6 + 4] = t[i]->material.image, now[i * 6 + 5] = t[i]->depth.image;
    if (fresh || memcmp(now, known_images, sizeof now)) {
        memcpy(known_images, now, sizeof now);
        target_written(3, 0, 0, 1 << 20, 1 << 20);
    }
}
static void copy_check(const vk_target* a, const vk_target* b, const char* what)
{
    static unsigned done, wrong;
    const vk_image* from[6] = { &a->color, &a->normal, &a->albedo, &a->shade, &a->material, &a->depth };
    const vk_image* to[6] = { &b->color, &b->normal, &b->albedo, &b->shade, &b->material, &b->depth };
    static const int bytes[6] = { 0, 4, 4, 8, 8, 4 };
    const size_t pixels = (size_t)vk_hw.width * vk_hw.height;
    unsigned char *p = malloc(pixels * 8), *q = malloc(pixels * 8);
    for (int i = 0; i < 6 && p && q; i++) {
        const int n = i ? bytes[i] : from[0]->format == VK_FORMAT_R16G16B16A16_SFLOAT ? 8 : 4;
        const VkImageAspectFlags aspect = i == 5 ? VK_IMAGE_ASPECT_DEPTH_BIT : VK_IMAGE_ASPECT_COLOR_BIT;
        if (!vk_read_image(from[i], aspect, 0, 0, vk_hw.width, vk_hw.height, p, n) || !vk_read_image(to[i], aspect, 0, 0, vk_hw.width, vk_hw.height, q, n))
            fprintf(stderr, "[copy check] cannot read image %d\\n", i);
        else if (memcmp(p, q, pixels * n)) {
            size_t k = 0;
            while (p[k] == q[k])
                k++;
            wrong++;
            fprintf(stderr, "[copy check] WRONG: %s, image %d differs first at %d, %d\\n", what, i, (int)(k / n % vk_hw.width), (int)(k / n / vk_hw.width));
        }
    }
    free(p), free(q);
    if (++done % 50 == 0)
        fprintf(stderr, "[copy check] %u copies compared, %u images wrong\\n", done, wrong);
}
/* Makes `dst` equal to `src` where `stale` says they may differ. */
static void copy_tiles(const vk_target* src, vk_target* dst, const uint32_t* stale, const char* what)
{
    extern int pc_enh_small_copy; /* enhanced.c */
    static int asked;
    if (!asked)
        asked = 1, copy_checked = getenv("ROOD_COPY_CHECK") ? atoi(getenv("ROOD_COPY_CHECK")) : 0; /* every so many copies */
    const int tw = 32 * vk_hw.scale_x, th = 32 * vk_hw.scale_y;
    const vk_image* from[6] = { &src->color, &src->normal, &src->albedo, &src->shade, &src->material, &src->depth };
    const vk_image* to[6] = { &dst->color, &dst->normal, &dst->albedo, &dst->shade, &dst->material, &dst->depth };
    uint32_t left[16];
    for (int i = 0; i < 16; i++)
        left[i] = pc_enh_small_copy ? stale[i] : ~0u;
    vk_section("keep picture");
    for (int row = 0; row < 16; row++)
        while (left[row]) {
            int x0 = __builtin_ctz(left[row]), x1 = x0, y1 = row;
            while (x1 < 31 && left[row] >> (x1 + 1) & 1)
                x1++;
            const uint32_t bits = (x1 - x0 == 31 ? ~0u : ((1u << (x1 - x0 + 1)) - 1)) << x0;
            while (y1 < 15 && (left[y1 + 1] & bits) == bits)
                y1++;
            for (int i = row; i <= y1; i++)
                left[i] &= ~bits;
            for (int i = 0; i < 6; i++)
                copy_image(from[i], to[i], x0 * tw, row * th, x0 * tw, row * th, (x1 - x0 + 1) * tw, (y1 - row + 1) * th);
        }
    copy_layer(src, dst, 0, 0, vk_hw.width, vk_hw.height);
    vk_barrier();
    vk_section("draw");
    static unsigned copies;
    if (copy_checked && ++copies % (unsigned)abs(copy_checked) == 0)
        copy_check(src, dst, what);
}
"""),
 ("""        free(page);
        return NULL;
    }
    return page;
}

int pc_vk_hw_recorded_colour_matches(""", """        free(page);
        return NULL;
    }
    if (page) {
        memset(page->stale, 0xff, sizeof page->stale);
        page->next = kept_pages, kept_pages = page;
    }
    return page;
}

int pc_vk_hw_recorded_colour_matches("""),
 ("""    if (page) {
        vk_image_destroy_later(&page->image);
        destroy_target(&page->opening);
""", """    if (page) {
        for (struct pc_vk_recorded_colour** at = &kept_pages; *at; at = &(*at)->next)
            if (*at == page) {
                *at = page->next;
                break;
            }
        vk_image_destroy_later(&page->image);
        destroy_target(&page->opening);
"""),
 ("""    copy_target(&vk_hw.live, &opening, 0, 0, vk_hw.width, vk_hw.height);
    page->opening.layer = opening.layer; /* (made with the copy) */
""", """    notes_ready();
    uint32_t stale[16];
    memcpy(stale, page->stale, sizeof stale);
    copy_tiles(&vk_hw.live, &opening, stale, "kept");
    memset(page->stale, 0, sizeof page->stale);
    page->opening.layer = opening.layer; /* (made with the copy) */
"""),
 ("""    copy_target(&opening, &vk_hw.replay, 0, 0, vk_hw.width, vk_hw.height);
""", """    vk_end_rendering();
    notes_ready();
    uint32_t stale[16];
    for (int i = 0; i < 16; i++)
        stale[i] = replay_stale[i] | page->stale[i];
    copy_tiles(&opening, &vk_hw.replay, stale, "used");
    memcpy(replay_stale, page->stale, sizeof replay_stale); /* the replay target now differs from the live one where the kept picture does */
"""))
sub('pc/src/project_settings.cpp', ('    I("enh_small_light_percent", pc_enh_small_light_percent),\n', '    I("enh_small_light_percent", pc_enh_small_light_percent),\n    I("enh_small_copy", pc_enh_small_copy),\n'),
    ('extern int pc_enh_small_light_percent; /* enhanced.c */\n', 'extern int pc_enh_small_light_percent, pc_enh_small_copy; /* enhanced.c */\n'))
# questions with YES and NO: the modern menus draw them side by side, the game's own question takes up and down only, so NO could not be chosen with left and right (the container, saving over a file)
for f, head in (('pc/src/game/MENU/MENU7.PRG/260.c', 2), ('pc/src/game/TITLE/TITLE.PRG/22C.c', 1)):
    q = R / f; t = q.read_text(encoding='utf-8'); a = 'static int _promptConfirm(int arg0)\n{'; assert t.count(a) == 1
    t = t.replace(a, 'extern int pc_ui_menus; /* Vagrant Story Enhanced: YES and NO stand side by side there */\n' + a)
    b, done = 'vs_main_buttonRepeat & (PADLup | PADLdown)', 0
    for name in ('_promptConfirm', '_promptYesNo'):
        i = t.find(f'static int {name}(int ')
        if i >= 0: j = t.index(b, i); assert '\nstatic ' not in t[i + 1:j]; t = t[:j] + 'vs_main_buttonRepeat & (PADLup | PADLdown | (pc_ui_menus ? PADLleft | PADLright : 0))' + t[j + len(b):]; done += 1
    assert done == head, (f, done); q.write_text(t, encoding='utf-8')
sub('pc/src/ui/ui_container_draw.cpp', ('? "Checking the memory card\\xe2\\x80\\xa6"', '? "Opening the container\\xe2\\x80\\xa6"'))

# people blurred right at the lens (SCREFF2): the game lays their picture back in 315 tiles of 32 pixels, three shifted copies with two ways of blending; each tile took a capture and ended a pass (a slowdown on the Steam Deck), and above the
# PlayStation's resolution the shifted copies stood apart as stripes. There now: the same three layers whole, sampled softly (hw_frag.glsl). At the PlayStation's resolution as before
sub('pc/src/game/GIM/SCREFF2.PRG/0.c', ("""    temp_s4 = vs_scratch_menu()->orderingTable;

    for (y = 192; y >= 0; y -= 32) {
        for (var_s2""", """    temp_s4 = vs_scratch_menu()->orderingTable;

    extern int pc_hw_scale, pc_hw_active; /* Vagrant Story Enhanced */
    const int soft = pc_hw_active && pc_hw_scale > 1;
    for (int layer = 0; soft && layer < 3; layer++) /* (drawn last to first) */
        for (x = 256; x >= 0; x -= 256)
            vs_battle_spriteItem(temp_s4, layer == 2 ? 0x60 : 0x160, x, (x ? 64 : 256) | (224 << 16),
                pc_frames_page(PC_FRAME_EFFECT, x, 0, layer == 0 ? semiTransparencyQuarterFront : semiTransparencyHalf) | 0xE1000200, 0);

    for (y = 192; y >= 0 && !soft; y -= 32) {
        for (var_s2"""),
    ("""    for (y = 192; y >= 0; y -= 32) {
        for (x = 0x120;""", """    for (y = 192; y >= 0 && !soft; y -= 32) {
        for (x = 0x120;"""))
sub('pc/src/gpu_hw.c', ("""        own_want[3] = own_want[3] < place[1] + place[3] ? own_want[3] : place[1] + place[3];
""", """        own_want[3] = own_want[3] < place[1] + place[3] ? own_want[3] : place[1] + place[3];
        if (own_frame == PC_FRAME_EFFECT && depth == 2) /* Vagrant Story Enhanced: sampled softly, past the sprite's own texels: the whole picture */
            own_want[0] = place[0], own_want[1] = place[1], own_want[2] = place[0] + place[2], own_want[3] = place[1] + place[3];
"""))
sub('pc/shaders/vulkan/hw_frag.glsl', ("""            vec4 cap = texelFetch(capture, ivec2(floor(clamp(at, lo, hi - 1.0))), 0);
            texel = cap.rgb * 31.0;
""", """            vec4 cap = texelFetch(capture, ivec2(floor(clamp(at, lo, hi - 1.0))), 0);
            vec2 place = at / scale;
            if (scale.y > 1.5 && place.x >= 704.0 && place.y >= 256.0 && place.y < 480.0) {
                // Vagrant Story Enhanced: the people blurred at the lens (SCREFF2): the average over a disc instead of shifted copies. The three layers
                // begin at different shares of it covered, so the outline fades out in steps to all sides
                vec3 sum = vec3(0.0);
                float covered = 0.0;
                for (int k = 0; k < 32; k++) {
                    float r = sqrt((float(k) + 0.5) / 32.0) * 2.6, a = float(k) * 2.39996;
                    vec4 one = texelFetch(capture, ivec2(floor(clamp(at + r * scale * vec2(cos(a), sin(a)), vec2(704.0, 256.0) * scale, vec2(1024.0, 480.0) * scale - 1.0))), 0);
                    if (one.a >= 0.5) sum += one.rgb, covered += 1.0;
                }
                if (covered < (!semi ? 22.0 : ((tpage >> 5) & 3u) == 3u ? 4.0 : 13.0)) discard;
                cap = vec4(sum / covered, 1.0);
            }
            texel = cap.rgb * 31.0;
"""))

# a barrier makes the graphics chip finish everything before it goes on: some 100 a picture in a room, 690 in the guards' scene (documentation/30). Those with nothing written since the one before are left out
sub('pc/src/vk_core.c', ("""extern int pc_engine_reload_request(void) __attribute__((weak)); /* engine_host.c (--engine-library) */
""", """extern int pc_engine_reload_request(void) __attribute__((weak)); /* engine_host.c (--engine-library) */
/* Vagrant Story Enhanced: whether anything was written on the device since the last vk_barrier (one command buffer is recorded at a time, on one thread). */
static int work_since_barrier = 1, work_noted;
void vk_note_work(void) { work_since_barrier = 1; }
#define WORK(X)                                                                                                        \\
    X(vkCmdDraw, (VkCommandBuffer c, uint32_t n, uint32_t i, uint32_t f, uint32_t g), (c, n, i, f, g))                 \\
    X(vkCmdDrawIndexed, (VkCommandBuffer c, uint32_t n, uint32_t i, uint32_t f, int32_t o, uint32_t g), (c, n, i, f, o, g)) \\
    X(vkCmdDispatch, (VkCommandBuffer c, uint32_t x, uint32_t y, uint32_t z), (c, x, y, z))                            \\
    X(vkCmdClearAttachments, (VkCommandBuffer c, uint32_t n, const VkClearAttachment* a, uint32_t m, const VkClearRect* r), (c, n, a, m, r)) \\
    X(vkCmdClearColorImage, (VkCommandBuffer c, VkImage i, VkImageLayout l, const VkClearColorValue* v, uint32_t n, const VkImageSubresourceRange* r), (c, i, l, v, n, r)) \\
    X(vkCmdClearDepthStencilImage, (VkCommandBuffer c, VkImage i, VkImageLayout l, const VkClearDepthStencilValue* v, uint32_t n, const VkImageSubresourceRange* r), (c, i, l, v, n, r)) \\
    X(vkCmdCopyImage, (VkCommandBuffer c, VkImage a, VkImageLayout l, VkImage b, VkImageLayout m, uint32_t n, const VkImageCopy* r), (c, a, l, b, m, n, r)) \\
    X(vkCmdBlitImage, (VkCommandBuffer c, VkImage a, VkImageLayout l, VkImage b, VkImageLayout m, uint32_t n, const VkImageBlit* r, VkFilter f), (c, a, l, b, m, n, r, f)) \\
    X(vkCmdCopyBuffer, (VkCommandBuffer c, VkBuffer a, VkBuffer b, uint32_t n, const VkBufferCopy* r), (c, a, b, n, r)) \\
    X(vkCmdCopyBufferToImage, (VkCommandBuffer c, VkBuffer a, VkImage b, VkImageLayout l, uint32_t n, const VkBufferImageCopy* r), (c, a, b, l, n, r)) \\
    X(vkCmdCopyImageToBuffer, (VkCommandBuffer c, VkImage a, VkImageLayout l, VkBuffer b, uint32_t n, const VkBufferImageCopy* r), (c, a, l, b, n, r)) \\
    X(vkCmdFillBuffer, (VkCommandBuffer c, VkBuffer b, VkDeviceSize o, VkDeviceSize s, uint32_t v), (c, b, o, s, v)) \\
    X(vkCmdUpdateBuffer, (VkCommandBuffer c, VkBuffer b, VkDeviceSize o, VkDeviceSize s, const void* p), (c, b, o, s, p))
#define DEFINE(name, params, args)                                                                                     \\
    static PFN_##name work_real_##name;                                                                                \\
    static VKAPI_ATTR void VKAPI_CALL work_##name params                                                               \\
    {                                                                                                                  \\
        work_since_barrier = 1;                                                                                        \\
        work_real_##name args;                                                                                         \\
    }
WORK(DEFINE)
#undef DEFINE
"""),
    ("    real_allocate_memory = vkAllocateMemory, vkAllocateMemory = track_allocate_memory;\n", """#define INSTALL(name, params, args) if (name && name != work_##name) work_real_##name = name, name = work_##name;
    WORK(INSTALL)
#undef INSTALL
    work_noted = 1, work_since_barrier = 1;
    real_allocate_memory = vkAllocateMemory, vkAllocateMemory = track_allocate_memory;
"""),
    ("        vkBeginCommandBuffer(f->cmd, &begin);\n", "        vkBeginCommandBuffer(f->cmd, &begin);\n        work_since_barrier = 1; /* (whatever came before it) */\n"),
    ("    pc_cost_count(PC_COUNT_BARRIERS, 1);\n    VkMemoryBarrier2 barrier", """    static int every = -1; /* ROOD_ALL_BARRIERS=1: none left out */
    if (every < 0)
        every = getenv("ROOD_ALL_BARRIERS") != NULL;
    if (work_noted && !work_since_barrier && !every)
        return;
    work_since_barrier = 0;
    pc_cost_count(PC_COUNT_BARRIERS, 1);
    VkMemoryBarrier2 barrier"""))
for f, n in (('pc/src/vk_probes.inc', 1), ('pc/src/vk_rt.inc', 2)):
    q = R / f; t = q.read_text(encoding='utf-8'); a = '    vkCmdBuildAccelerationStructuresKHR(vk_cmd()'; assert t.count(a) == n; q.write_text(t.replace(a, '    vk_note_work();\n' + a), encoding='utf-8')
sub('pc/src/vk_core.h', ('void vk_barrier(void);', 'void vk_note_work(void); /* Vagrant Story Enhanced: something was written on the device by a call vk_barrier does not see */\nvoid vk_barrier(void);'))

# the class and affinity graphs of the modern menus: nothing marked the zero in the middle, and what a change does could only be told from a thin mark and the number at the end. Now a line through all rows at zero, the part that
# changes in green (gain) or red (loss), a mark at the new value, the new value as a number beside the difference, and + and - over the two halves
sub('pc/src/ui/ui_equip_draw.cpp', ("""    float tx0 = x + 74, tx1 = xr - 46, row = 18;
""", """    negative = true; // Vagrant Story Enhanced: zero always in the middle
    float tx0 = x + 74, tx1 = xr - (same ? 46 : 76), row = 18;
"""), ("""        float zero = at(0), end = at(after[i]);
        f.dl->AddRectFilled(f.p(zero < end ? zero : end, cy - 2), f.p(zero < end ? end : zero, cy + 2), col);
        if (negative)
            f.dl->AddRectFilled(f.p(zero - 0.5f, cy - 3), f.p(zero + 0.5f, cy + 3), t.rule2);
        if (same) {
            text_right(f, fonts.data, 11.5f, xr, ry, t.ash, num(after[i]).c_str());
        } else {
            float g = at(now[i]);
            f.dl->AddRectFilled(f.p(g - 0.5f, cy - 4), f.p(g + 0.5f, cy + 4), t.ash);
            delta(f, t, xr, ry, after[i] - now[i], 11.5f);
        }
    }
""", """        /* Vagrant Story Enhanced (pc/apply.py) */
        float zero = at(0), end = at(after[i]), was = at(now[i]);
        const int gain = after[i] - now[i];
        f.dl->AddRectFilled(f.p(zero < end ? zero : end, cy - 2), f.p(zero < end ? end : zero, cy + 2), col);
        if (!same && gain) {
            float lo = was < end ? was : end, hi = was < end ? end : was;
            f.dl->AddRectFilled(f.p(lo, cy - 3.5f), f.p(hi < lo + 3 ? lo + 3 : hi, cy + 3.5f), gain > 0 ? t.up : t.down);
        }
        f.dl->AddRectFilled(f.p(end - 1, cy - 5), f.p(end + 1, cy + 5), t.bone);
        text_right(f, fonts.data, 11.5f, same ? xr : xr - 34, ry, same ? t.ash : t.bone, (after[i] > 0 && negative ? "+" + num(after[i]) : num(after[i])).c_str());
        if (!same)
            delta(f, t, xr, ry, gain, 11.5f);
    }
    if (negative) {
        float zero = at(0);
        f.dl->AddRectFilled(f.p(zero - 0.75f, y - 3), f.p(zero + 0.75f, y + count * row - 3), t.ash);
        text_right(f, fonts.data, 11.5f, zero - 7, y - 15, t.dim, "\\xe2\\x80\\x93");
        text(f, fonts.data, 11.5f, zero + 7, y - 15, t.dim, "+");
    }
"""))

# the list of saves in the modern menus. A used slot holds a random number above 2; the menu read it with a sign, so about every second save was "In use" without its place, HP and
# time, and could not be picked by the mouse. Away from a save point the place was the text table's entry 0, "Corrupted file"; and the original's list shone through the background
sub('pc/src/ui/data_bridge.c', ('            f->state = info->slot_state;\n', '            f->state = (unsigned)info->slot_state >= 3 ? 3 : info->slot_state; /* Vagrant Story Enhanced: a random number, slotStateInUse and above, without a sign */\n'))
sub('pc/src/ui/ui_data_draw.cpp', ('#include "button_prompts.h"\n', '#include "button_prompts.h"\n#include "ui/ui_shell.h"\n'), ('fade(t.bone, a), d.location_name[0] ? d.location_name : "Lea Monde");\n    std::string play = "Play time "', 'fade(t.bone, a), fit(f, fonts.name, 22, d.location && d.location_name[0] ? d.location_name : pc_enh_place(), w).c_str());\n    std::string play = "Play time "'),
    ('// "This journey": what a save now records', '// Vagrant Story Enhanced: where Ashley is, away from a save point\nconst char* pc_enh_place()\n{\n    const pc_ui_ashley* a = pc_ui_shell_ashley();\n    return a && a->room[0] ? a->room : a && a->area[0] ? a->area : "Lea Monde";\n}\n// "This journey": what a save now records'),
    ('    f.dl->AddRectFilled(v0, v1, t.ground);\n', '    f.dl->AddRectFilled(v0, v1, t.ground | 0xFF000000u); // Vagrant Story Enhanced: whole, the original\'s list is behind it\n'),
    ('"No data")', '"Free")'), ('fade(d.op == 1 ? t.up : t.dim, 1)) + 6;', 'fade(t.up, 1)) + 6;'), ('? "New save" : "Empty"', '? "New save" : "Free"'))

# opening the menu took half a second the first time: the picture it is laid over (six images and their translucent layer, some 150 MB at Handheld) was made then. Made with the others
sub('pc/src/vk_hw.c', ('static int make_targets(int scale_x, int scale_y)\n{', 'static int make_layer(vk_layer* l, VkFormat color_format);\nstatic int make_targets(int scale_x, int scale_y)\n{'), ("""    make_attachments(&live_attachments, &vk_hw.live, &vk_hw.live.depth);
""", """    if (make_target(&vk_hw.ui)) { /* Vagrant Story Enhanced: now, not when the menu opens */
        make_attachments(&ui_attachments, &vk_hw.ui, &vk_hw.ui.depth);
        make_layer(&vk_hw.ui.layer, vk_hw.ui.color.format);
    } else
        destroy_target(&vk_hw.ui);
    make_attachments(&live_attachments, &vk_hw.live, &vk_hw.live.depth);
"""))

# files of the disc were read a sector (2 KB) at a time, each with its own seek: 0.3 s when the menu opens, and hitches wherever something is loaded in play. 64 sectors at once, kept for the ones that follow
sub('pc/src/asset_catalog.c', ("""    unsigned char sector[2352];
    if (fseek(*image, (long)lba * 2352, SEEK_SET) || fread(sector, 1, sizeof sector, *image) != sizeof sector
        || (sector[15] != 1 && sector[15] != 2)) {
""", """    /* Vagrant Story Enhanced: a block of sectors, a thread's own */
    enum { BLOCK = 64 };
    static _Thread_local unsigned char* block;
    static _Thread_local int block_lba, block_count;
    if (!block && !(block = malloc((size_t)BLOCK * 2352)))
        pc_unimplemented("no memory for the disc's block");
    if (lba < block_lba || lba >= block_lba + block_count) {
        block_lba = lba, block_count = 0;
        if (!fseek(*image, (long)lba * 2352, SEEK_SET))
            block_count = (int)(fread(block, 2352, (size_t)(block_want < 1 ? 1 : block_want > BLOCK ? BLOCK : block_want), *image));
    }
    const unsigned char* sector = block + (size_t)(lba - block_lba) * 2352;
    if (!block_count || (sector[15] != 1 && sector[15] != 2)) {
"""), ('static int read_disc(FILE** image, int lba, unsigned char* out, unsigned n)\n{', '#include <stdlib.h>\nstatic _Thread_local unsigned block_want; /* the sectors the read under way still needs */\nstatic int read_disc(FILE** image, int lba, unsigned char* out, unsigned n)\n{'))
sub('pc/src/asset_catalog.c', ('        unsigned n = size < 2048 ? size : 2048;\n        if (source() == FROM_FILES) {', '        unsigned n = size < 2048 ? size : 2048;\n        block_want = (size + 2047) / 2048;\n        if (source() == FROM_FILES) {'))

# the list of rooms (names, doors) was read from some 2000 places of the disc when the menu first opened, 0.3 to 0.4 s: now before the game starts
sub('pc/src/boot_runtime.c', ('    pc_overlay_modules_init();\n    if (pc_snapshot_run_fields) {\n', '    pc_overlay_modules_init();\n    extern int pc_rooms_count(void) __attribute__((weak)); /* room_catalog.c (Vagrant Story Enhanced; after the data imports: it reads the location table) */\n    if (pc_rooms_count)\n        pc_rooms_count();\n    if (pc_snapshot_run_fields) {\n'))

# ---- the modern menus in the game's own artwork (ui_art.cpp): the sword and cross behind them, green and blue rows, the pointer, the row icons, the lettering of the original's menus. Its pictures are read from the player's disc. enh_menu_art 0: rood-boi's plain look
import re, runpy
for f in ('ui_art.cpp', 'ui_art.h'): shutil.copy(H / f, R / 'pc/src/ui' / f)
F = R / 'pc/third_party/fonts/AsapCondensed'; (F / 'AsapCondensed-Bold-Wide.ttf').write_bytes(runpy.run_path(str(H / 'widen_font.py'))['widen']((F / 'AsapCondensed-Bold.ttf').read_bytes(), 1.15))
sub('THIRD_PARTY.md', ('| [Asap Condensed](https://github.com/Omnibus-Type/Asap) Bold |', '| Asap Condensed Bold stretched to 1.15 times its width (Vagrant Story Enhanced, pc/widen_font.py) | `AsapCondensed/AsapCondensed-Bold-Wide.ttf` | OFL 1.1 | The Asap Project Authors |\n| [Asap Condensed](https://github.com/Omnibus-Type/Asap) Bold |'))
sub('pc/tools/build_boot.py', ('    root / "pc/src/ui/ui_draw.cpp",\n', '    root / "pc/src/ui/ui_draw.cpp",\n    root / "pc/src/ui/ui_art.cpp",\n'))
p = R / 'pc/src/ui/ui_draw_internal.h'; t = p.read_text(encoding='utf-8'); p.write_text(t + '#include "ui/ui_art.h" // Vagrant Story Enhanced\n', encoding='utf-8', newline='\n')
n = 0
for p in sorted((R / 'pc/src/ui').glob('ui_*draw.cpp')):
    t = p.read_text(encoding='utf-8')
    for a, b in ((r'f\.dl->AddRectFilledMultiColor\(', 'art_multi(f, '), (r'f\.dl->AddRectFilled\(', 'art_fill(f, '), (r'f\.dl->AddRect\(', 'art_edge(f, '), (r'f\.dl->AddCircle\(f\.p\(rx, cy\), f\.s\(RING_R', 'art_circle(f, f.p(rx, cy), f.s(RING_R'), (r'f\.dl->AddCircle\(f\.p\(cx, cy\), f\.s\(RING_R', 'art_circle(f, f.p(cx, cy), f.s(RING_R')): t, k = re.subn(a, b, t); n += k
    p.write_text(t, encoding='utf-8', newline='\n')
assert n == 229, n
# the panels are a little see-through (the sword behind them); a window over other things is not
for f, k in (('ui_container_draw.cpp', 1), ('ui_loot_draw.cpp', 1), ('ui_items_draw.cpp', 1)):
    p = R / 'pc/src/ui' / f; t = p.read_text(encoding='utf-8'); a = '    art_fill(f, f.p(x0, y0), f.p(x1, y1), t.panel);\n'; assert t.count(a) == k, (f, t.count(a)); p.write_text(t.replace(a, a.replace('t.panel', 't.panel | 0xFF000000u')), encoding='utf-8', newline='\n')
sub('pc/src/ui/ui_data_draw.cpp', ('    art_fill(f, f.p(x, y), f.p(x + w, y + h), t.panel, f.s(8));\n', '    art_fill(f, f.p(x, y), f.p(x + w, y + h), t.panel | 0xFF000000u, f.s(8));\n'))
sub('pc/src/ui/ui_system_draw.cpp', ('    art_fill(f, f.p(x0, y0), f.p(x0 + w, y0 + h), t.panel);\n', '    art_fill(f, f.p(x0, y0), f.p(x0 + w, y0 + h), t.panel | 0xFF000000u);\n'), ('    art_fill(f, f.p(x0, y0), f.p(x0 + w, y0 + h), colour(t.panel));\n', '    art_fill(f, f.p(x0, y0), f.p(x0 + w, y0 + h), colour(t.panel | 0xFF000000u));\n'))
# the row the player is on: the green row and the pointer
sub('pc/src/ui/ui_equip_draw.cpp', ('    note_focus(y0, y1);\n', '    note_focus(y0, y1);\n    if (art()) {\n        art_bar(f, f.p(x0, y0), f.p(x1, y1), 1, true);\n        art_lit(x0, y0, x1, y1);\n        art_pointer(f, x0 + 2, (y0 + y1) * 0.5f);\n        return;\n    }\n'),
    ('void icon(const Frame& f, Icon ic, float cx, float cy, float size, unsigned col, bool mirror)\n{\n', 'void icon(const Frame& f, Icon ic, float cx, float cy, float size, unsigned col, bool mirror)\n{\n    if (art()) {\n        static const int which[] = {1, AI_SHIELD, AI_HELM, AI_BODY, AI_ARM, AI_LEGS, AI_RING};\n        art_icon(f, which[ic], cx, cy, size * 1.5f, col);\n        return;\n    }\n'))
sub('pc/src/ui/ui_items_draw.cpp', ('void item_icon(const Frame& f, int ic, float cx, float cy, float size, unsigned col)\n{\n', 'void item_icon(const Frame& f, int ic, float cx, float cy, float size, unsigned col)\n{\n    if (ic >= ART_ICON_BASE || (art() && (ic == II_GEM || ic == II_FLASK))) {\n        art_icon(f, ic >= ART_ICON_BASE ? ic - ART_ICON_BASE : ic == II_GEM ? AI_GEM : AI_BAG, cx, cy, size * 1.7f, col);\n        return;\n    }\n'),
    ('int row_icon(int c, const pc_ui_item_row& e)\n{\n', 'int row_icon(int c, const pc_ui_item_row& e)\n{\n    if (art()) {\n        int a = e.name[0] || e.sub[0] ? art_row_icon(c, e.sub) : c >= PC_UI_IC_WEAPON && c <= PC_UI_IC_MISC ? AI_CATEGORY + c : -1;\n        if (a >= 0)\n            return ART_ICON_BASE + a;\n    }\n'))
sub('pc/src/ui/ui_draw.cpp', ('    float px = std::fmax(f.s(size), text_min_px()), adv = 0;\n', """    if (art() && !measure_only)
        col = art_ink(x, y, col);
    if (art() && font == fonts.label)
        tracking *= 0.2f; // (the original's capitals stand close: ui_text.c "info")
    if (art() && !measure_only && (col >> 24) > 60 && (col >> 8 & 255) > 40) { // a shadow, as the original's letters have: they stand on a picture
        const ImDrawListFlags keep = 0;
        (void)keep;
        float at = 0, big = std::fmax(f.s(size), text_min_px()), off = std::fmax(1.0f, big * 0.07f);
        unsigned dark = (col & 0xFF000000u) / 0x01000000u * 200 / 255 << 24;
        for (const char* c = str; *c;) {
            unsigned cp;
            int n = ImTextCharFromUtf8(&cp, c, nullptr);
            if (n <= 0)
                break;
            ImVec2 o = f.p(x + at, y);
            f.dl->AddText(font, big, ImVec2(o.x + off, o.y + off), dark, c, c + n);
            at += font->CalcTextSizeA(big, 1e9f, 0, c, c + n).x / f.k + tracking * size;
            c += n;
        }
    }
    float px = std::fmax(f.s(size), text_min_px()), adv = 0;
"""), ('    enum { MAX_TABS = 16 };\n', '    enum { MAX_TABS = 16 };\n    if (art() && last_tab >= 0) // the chosen tab stands on a green row\n        art_bar(f, f.p(ink_x - 14, t.top + 5), f.p(ink_x + ink_w + 14, t.top + t.tab_height), 1, true);\n'),
    ('    focus_y = approach(focus_y, top + focus * t.row_height, dt, t.focus_grow);\n', '    focus_y = approach(focus_y, top + focus * t.row_height, dt, t.focus_grow);\n    if (art())\n        focus_band(f, t, t.margin_x, focus_y, t.margin_x + rail, focus_y + t.row_height);\n    else {\n'),
    ('    const char *label, *help, *value, *reason, *focus_label = "", *focus_help = "", *focus_reason = nullptr;\n', '    }\n    const char *label, *help, *value, *reason, *focus_label = "", *focus_help = "", *focus_reason = nullptr;\n'))
p = R / 'pc/src/ui/ui_draw.cpp'; t = p.read_text(encoding='utf-8'); a = '        const ImDrawListFlags keep = 0;\n        (void)keep;\n'; assert t.count(a) == 1; p.write_text(t.replace(a, ''), encoding='utf-8', newline='\n')
# the attributes: name and orange number, as the original's status page, not white diamonds
sub('pc/src/ui/ui_ashley_draw.cpp', ('    const float r = 22, cy = y + r;\n    for (int i = 0; i < 3; ++i) {\n', '''    const float r = 22, cy = y + r;
    if (art()) {
        static const char* const whole[3] = {"STRENGTH", "INTELLIGENCE", "AGILITY"};
        float nw = 0;
        for (const char* s : whole)
            nw = std::fmax(nw, measure(f, fonts.label, 11, s, 0.1f));
        for (int i = 0; i < 3; ++i) {
            text(f, fonts.label, 11, x, y - 2 + i * 17, t.bone, whole[i], 0.1f);
            text_right(f, fonts.data, 14, x + nw + 50, y - 4 + i * 17, t.risk, num(vals[i]).c_str());
        }
        return 2 * r;
    }
    for (int i = 0; i < 3; ++i) {
'''))
# (measured at the size it is drawn at: with "Smallest text" a note ran out of its window)
for f in ('items', 'loot', 'workshop'): sub(f'pc/src/ui/ui_{f}_draw.cpp', ('    float px = f.s(size > 0 ? size : t.body_size);\n    return body->CalcTextSizeA(px, 1e9f, f.s(w), s).y / f.k;\n', '    float px = std::fmax(f.s(size > 0 ? size : t.body_size), text_min_px());\n    return body->CalcTextSizeA(px, 1e9f, f.s(w), s).y / f.k;\n'))
# the map's list of areas ran into the map on a 16:10 picture (the Steam Deck)
sub('pc/src/ui/ui_map_draw.cpp', ('L.rail0 = t.margin_x, L.rail1 = 424;', 'L.rail0 = t.margin_x, L.rail1 = std::fmin(424.0f, L.col[0] - 24);'), ('L.legend_x0 = L.col[0] + L.col[2] + 16, L.legend_x1 = W - t.margin_x, L.legend_y0 = 160', 'L.legend_x0 = L.col[0] + L.col[2] + (W < 1240 ? 6 : 16), L.legend_x1 = W - t.margin_x, L.legend_y0 = 160'))
# colours and lettering, the setting, reading the disc as the game starts
sub('pc/src/ui/ui_theme.cpp', ('extern "C" float pc_ui_menu_opacity;', 'extern "C" int pc_enh_menu_art; // enhanced.c\nnamespace uidraw { bool art(); void art_theme(ui::Theme& t); } // ui_art.cpp\nextern "C" float pc_ui_menu_opacity;'),
    ('    static int shown_serial = -1, shown_tint = -1, shown_rgb[3], shown_overrides = -1;\n', '    static int shown_serial = -1, shown_tint = -1, shown_rgb[3], shown_overrides = -1, shown_art = -1;\n    int art = uidraw::art();\n'),
    ('    if (serial == shown_serial && o == shown_opacity && tint == shown_tint', '    if (art == shown_art && serial == shown_serial && o == shown_opacity && tint == shown_tint'),
    ('    if (tint != PC_UI_TINT_LEA_MONDE)\n        tint_theme(shown, rgb);\n    shown_opacity = o;\n', '    shown_art = art;\n    if (art)\n        uidraw::art_theme(shown);\n    if (tint != PC_UI_TINT_LEA_MONDE)\n        tint_theme(shown, rgb);\n    shown_opacity = o;\n'),
    ('    shown.stage = alpha(shown.ground, 255.0f * k);\n', '    shown.stage = alpha(shown.ground, 255.0f * k);\n    if (art) // (whole at the usual opacity, as the original menus; the panels let the picture through)\n        shown.ground = alpha(shown.ground, o >= 0.9f ? 255.0f : o * 255.0f), shown.panel = alpha(shown.panel, 204.0f * std::fmin(o / 0.9f, 1.0f));\n'))
sub('pc/src/project_settings.cpp', ('    I("enh_small_copy", pc_enh_small_copy),\n', '    I("enh_small_copy", pc_enh_small_copy),\n    I("enh_menu_art", pc_enh_menu_art),\n'), ('extern int pc_enh_small_light_percent, pc_enh_small_copy;', 'extern int pc_enh_small_light_percent, pc_enh_small_copy, pc_enh_menu_art;'))
sub('pc/src/ui/ui_settings.cpp', ('    u.push_back(choice("ui_container_split", "Container",\n', '    u.push_back(toggle("enh_menu_art", "Menu artwork",\n        "The modern menus in the game\'s own artwork: the sword and cross behind them, its rows, pointer, icons and lettering. Off: the plain look.",\n        &pc_enh_menu_art)\n                    .nopeek());\n    u.push_back(choice("ui_container_split", "Container",\n'),
    ('extern float pc_ui_menu_opacity;', 'extern int pc_enh_menu_art; /* enhanced.c */\nextern float pc_ui_menu_opacity;'))
sub('pc/plugins/rood.options/main.lua', ('      "ui_menus", "ui_container_split",', '      "ui_menus", "enh_menu_art", "ui_container_split",'))
sub('pc/src/boot_runtime.c', ('    if (pc_rooms_count)\n        pc_rooms_count();\n', '    if (pc_rooms_count)\n        pc_rooms_count();\n    extern void pc_ui_art_init(void) __attribute__((weak)); /* ui/ui_art.cpp */\n    if (pc_ui_art_init)\n        pc_ui_art_init();\n'))
# behind Ashley's model the presenter shows the picture kept of the world: the artwork takes its place there
sub('pc/src/present_header.h', ('    int menu_active, menu_backdrop_ok, menu_light_ok;\n', '    int menu_active, menu_backdrop_ok, menu_light_ok;\n    const unsigned char* menu_art; /* Vagrant Story Enhanced: the picture behind the menus (ui/ui_art.cpp; null: the world), its size, where its middle stands (heights of the view) */\n    int menu_art_w, menu_art_h;\n    float menu_art_x;\n'))
sub('pc/src/present_header.c', ('    h->menu_backdrop_ok = pc_ui_menu_backdrop && pc_ui_menu_backdrop(h->menu_backdrop);\n', '    h->menu_backdrop_ok = pc_ui_menu_backdrop && pc_ui_menu_backdrop(h->menu_backdrop);\n    h->menu_art = h->menu_active && pc_ui_art_ground ? pc_ui_art_ground(&h->menu_art_w, &h->menu_art_h, &h->menu_art_x) : NULL;\n'),
    ('extern int pc_ui_menu_active(void) __attribute__((weak));\n', 'extern int pc_ui_menu_active(void) __attribute__((weak));\nextern const unsigned char* pc_ui_art_ground(int* w, int* h, float* x) __attribute__((weak)); /* ui/ui_art.cpp */\n'))
sub('pc/src/vk_present.c', ('    if (mode == 1)\n        rgba[3] = 1;\n    memcpy(u->backdrop_color', '    if (mode == 1)\n        rgba[3] = 1;\n    else if (backdrop_art_w)\n        rgba[3] = 0; /* the artwork is the ground */\n    memcpy(u->backdrop_color'),
    ('static unsigned backdrop_keeps; /* pictures kept so far */\n', """static unsigned backdrop_keeps; /* pictures kept so far */
/* Vagrant Story Enhanced: the menus' artwork as that picture (ui/ui_art.cpp), drawn into it once; backdrop_art_w, _x: the view and place it was drawn for (0: the world) */
static vk_image art_image;
static int backdrop_art_w, backdrop_art_h;
static float backdrop_art_x;
static int backdrop_art(int view_w, int view_h)
{
    int w = pc_ph()->menu_art_w, h = pc_ph()->menu_art_h;
    if (!pc_ph()->menu_art)
        return backdrop_art_w = 0;
    if (backdrop_art_w == view_w && backdrop_art_h == view_h && backdrop_art_x == pc_ph()->menu_art_x)
        return 1;
    VkBufferImageCopy up = { .bufferRowLength = (uint32_t)w, .bufferImageHeight = (uint32_t)h,
        .imageSubresource = { VK_IMAGE_ASPECT_COLOR_BIT, 0, 0, 1 }, .imageExtent = { (uint32_t)w, (uint32_t)h, 1 } };
    vk_end_rendering();
    if (!art_image.image) {
        vk_slice s = vk_arena((VkDeviceSize)w * h * 4, 16);
        if (!s.data || !vk_image_create(&art_image, w, h, VK_FORMAT_R8G8B8A8_UNORM, VK_IMAGE_USAGE_TRANSFER_DST_BIT | VK_IMAGE_USAGE_TRANSFER_SRC_BIT | VK_IMAGE_USAGE_SAMPLED_BIT))
            return backdrop_art_w = 0;
        unsigned char* out = s.data;
        for (long i = 0; i < (long)w * h; i++) { /* over black */
            const unsigned char* in = pc_ph()->menu_art + i * 4;
            for (int c = 0; c < 3; c++)
                out[i * 4 + c] = (unsigned char)(in[c] * in[3] / 255);
            out[i * 4 + 3] = 255;
        }
        up.bufferOffset = s.offset;
        vkCmdCopyBufferToImage(vk_cmd(), s.buffer, art_image.image, VK_IMAGE_LAYOUT_GENERAL, 1, &up);
        vk_barrier();
    }
    VkClearColorValue black = { .float32 = { 1 / 255.0f, 1 / 255.0f, 2 / 255.0f, 1 } };
    VkImageSubresourceRange whole = { VK_IMAGE_ASPECT_COLOR_BIT, 0, 1, 0, 1 };
    vkCmdClearColorImage(vk_cmd(), backdrop.image.image, VK_IMAGE_LAYOUT_GENERAL, &black, 1, &whole);
    vk_barrier();
    /* the picture as high as the view, its part inside the view */
    float scale = (float)view_h / h, x0 = pc_ph()->menu_art_x * view_h - w * scale * 0.5f, x1 = x0 + w * scale, a = fmaxf(x0, 0), b = fminf(x1, (float)view_w);
    if (b - a >= 2) {
        VkImageBlit region = { .srcSubresource = { VK_IMAGE_ASPECT_COLOR_BIT, 0, 0, 1 }, .srcOffsets = { { (int)((a - x0) / scale), 0, 0 }, { (int)((b - x0) / scale), h, 1 } },
            .dstSubresource = { VK_IMAGE_ASPECT_COLOR_BIT, 0, 0, 1 }, .dstOffsets = { { (int)a, 0, 0 }, { (int)b, view_h, 1 } } };
        vkCmdBlitImage(vk_cmd(), art_image.image, VK_IMAGE_LAYOUT_GENERAL, backdrop.image.image, VK_IMAGE_LAYOUT_GENERAL, 1, &region, VK_FILTER_LINEAR);
        vk_barrier();
    }
    backdrop_art_w = view_w, backdrop_art_h = view_h, backdrop_art_x = pc_ph()->menu_art_x;
    return 1;
}
"""), ('        backdrop_valid = 0;\n        if (backdrop.image.image) {', '        backdrop_valid = 0;\n        backdrop_art_w = 0;\n        if (backdrop.image.image) {'),
    # (a save state made in the menu and loaded: the model is on the screen at once and no picture of the world was kept; the artwork does not need one)
    ('    if ((pc_hw_present_menu_model && pc_hw_present_menu_model()) || !ensure_view(&backdrop, view_w, view_h))\n        return;\n', '    int model = pc_hw_present_menu_model && pc_hw_present_menu_model();\n    if ((model && (backdrop_valid || !pc_ph()->menu_art)) || !ensure_view(&backdrop, view_w, view_h))\n        return;\n'),
    ('    const vk_image* from = brightness_stage ? &brightness_input.image : &window_image;\n    int x = brightness_stage', '    if (backdrop_art(view_w, view_h)) {\n        backdrop_valid = 1;\n        ++backdrop_keeps;\n        return;\n    }\n    if (model)\n        return;\n    const vk_image* from = brightness_stage ? &brightness_input.image : &window_image;\n    int x = brightness_stage'))
# the first frame of the Ashley tab's view has the flat tile but no figure yet: with the artwork that was a black flash; the menu draws its ground over such a frame, as over the world
sub('pc/src/gpu_hw.c', ('    present_menu_model = recordings[newest].menu_model;\n', '    extern int pc_ui_art_shown(void) __attribute__((weak)); /* ui/ui_art.cpp */\n    present_menu_model = recordings[newest].menu_model && (recordings[newest].world || !pc_ui_art_shown || !pc_ui_art_shown());\n'))

# ---- comparing gear. The gauges are the same for every piece now: one length, one middle, one scale for
# all gear in the bag, and they only show the value of the piece. Better and worse have a column of their own, an arrow and a number, and are counted at the top; green and red are used for nothing else there
p = R / 'pc/src/ui/ui_equip_draw.cpp'; t = p.read_text(encoding='utf-8'); i = t.index('float bars(const Frame& f, const ui::Theme& t, float x, float xr, float y, const char* const* names, const int* now,\n'); j = t.index('\n}\n', i) + 3
t = t[:i] + '''float bars(const Frame& f, const ui::Theme& t, float x, float xr, float y, const char* const* names, const int* now,
    const int* after, int count, bool same, unsigned col)
{
    static int range = 10; // (only ever grows: the same line means the same number from one piece to the next)
    range = std::max(range, (pc_ui_shell_equipment()->gauge + 9) / 10 * 10);
    for (int i = 0; i < count; ++i)
        range = std::max(range, (std::abs(after[i]) + 9) / 10 * 10);
    const float tx0 = x + 74, tx1 = xr - 92, mid = (tx0 + tx1) * 0.5f, row = 18;
    text_right(f, fonts.data, 11.5f, mid - 7, y - 15, t.dim, "\\xe2\\x80\\x93");
    text(f, fonts.data, 11.5f, mid + 7, y - 15, t.dim, "+");
    for (int i = 0; i < count; ++i) {
        float ry = y + i * row, cy = ry + 7.5f, end = mid + (tx1 - mid) * after[i] / range;
        const int gain = same ? 0 : after[i] - now[i];
        text(f, fonts.data, 11.5f, x, ry, t.ash, names[i]);
        art_fill(f, f.p(tx0, cy - 2), f.p(tx1, cy + 2), t.rule);
        if (after[i])
            art_fill(f, f.p(std::min(mid, end), cy - 2.5f), f.p(std::max(mid, end), cy + 2.5f), col);
        art_fill(f, f.p(mid - 0.75f, cy - 7), f.p(mid + 0.75f, cy + 7), t.ash);
        text_right(f, fonts.data, 11.5f, xr - 50, ry, t.bone, (after[i] > 0 ? "+" + num(after[i]) : num(after[i])).c_str());
        if (!same)
            delta(f, t, xr, ry, gain, 11.5f);
    }
    return count * row;
}
''' + t[j:]; p.write_text(t, encoding='utf-8', newline='\n')
sub('pc/src/ui/ui_equip_draw.cpp', ('''        std::snprintf(buf, sizeof buf, "\\xc2\\xb7");
    return text_right(f, fonts.data, size, x, y, d > 0 ? t.up : d < 0 ? t.down : t.dim, buf);
''', '''        std::snprintf(buf, sizeof buf, "=");
    float w = text_right(f, fonts.data, size, x, y, d > 0 ? t.up : d < 0 ? t.down : t.dim, buf);
    return d ? w + arrow(f, x - w - 3, y + size * 0.56f, size * 0.34f, d > 0, d > 0 ? t.up : t.down) : w;
'''), ('float delta(const Frame& f, const ui::Theme& t, float x, float y, int d, float size)\n{\n', '''// Vagrant Story Enhanced: a triangle, up (better) or down (worse), its right edge at x; returns what it takes
static float arrow(const Frame& f, float x, float cy, float r, bool up, unsigned col)
{
    float d = up ? -r : r;
    ImVec2 a = f.p(x - r, cy + d), b = f.p(x, cy - d), c = f.p(x - 2 * r, cy - d);
    up ? f.dl->AddTriangleFilled(a, b, c, col) : f.dl->AddTriangleFilled(a, c, b, col);
    return 2 * r + 3;
}
float delta(const Frame& f, const ui::Theme& t, float x, float y, int d, float size)
{
'''),
    ('''    if (!same)
        head += DOT, head += "compare";
    label(f, t, x, y, head.c_str());
    if (e.busy) // a model load runs
        spinner(f, xr - 6, y + 6, 5, t.gold);
''', '''    label(f, t, x, y, head.c_str());
    if (e.busy) // a model load runs
        spinner(f, xr - 6, y + 6, 5, t.gold);
    else if (!same) { // Vagrant Story Enhanced: how many values are better and worse than with what is worn
        int better = 0, worse = 0;
        auto count = [&](int d) { better += d > 0, worse += d < 0; };
        for (int k = 0; k < 3; ++k)
            count(change(e, slot, cand, k));
        for (int k = 0; k < PC_UI_CLASSES; ++k)
            count((has(cand) ? cand->classes[k] : 0) - (has(&cur) ? cur.classes[k] : 0));
        for (int k = 0; k < PC_UI_AFFINITIES; ++k)
            count((has(cand) ? cand->affinities[k] : 0) - (has(&cur) ? cur.affinities[k] : 0));
        float r = xr;
        if (!better && !worse)
            text_right(f, fonts.label, t.label_size, r, y, t.dim, "NO DIFFERENCE", 0.2f);
        if (worse) {
            r -= text_right(f, fonts.label, t.label_size, r, y, t.down, (num(worse) + " WORSE").c_str(), 0.2f) + 4;
            r -= arrow(f, r, y + 6.5f, 4, false, t.down) + 12;
        }
        if (better) {
            r -= text_right(f, fonts.label, t.label_size, r, y, t.up, (num(better) + " BETTER").c_str(), 0.2f) + 4;
            arrow(f, r, y + 6.5f, 4, true, t.up);
        }
    }
'''))
# (a chest's card: the difference stood nearer to the next value than to its own)
sub('pc/src/ui/ui_loot_draw.cpp', ('            text(f, fonts.data, 16, cx, y + 14, now[k] < 0 ? t.down : t.bone, signed_num(now[k]).c_str());\n            if (compare)\n                delta(f, t, cx + cw - 12, y + 17, now[k] - was[k], 12);\n', '            float vw = text(f, fonts.data, 16, cx, y + 14, t.bone, signed_num(now[k]).c_str());\n            if (compare)\n                delta(f, t, cx + vw + 46, y + 17, now[k] - was[k], 12);\n'))

# ---- Auto equip: a third page of the Equipment tab. Rules in enh_auto.inc, drawing in enh_auto_draw.inc
shutil.copy(H / 'enh_auto.inc', R / 'pc/src/ui/enh_auto.inc'); shutil.copy(H / 'enh_auto_draw.inc', R / 'pc/src/ui/enh_auto_draw.inc')
sub('pc/src/ui/ui_model.h', ('    int quick_enabled;                          /* the field\'s quick swap controls are on (settings key qol_weapon_slots) */\n', '''    int quick_enabled;                          /* the field's quick swap controls are on (settings key qol_weapon_slots) */
    /* Vagrant Story Enhanced (enh_auto.inc): all gear in the bag, the largest class or affinity value in it, and the best set for each style */
    int gauge, auto_valid, auto_undo, pool_count;
    pc_ui_item pool[32];
    struct {
        int ok, changes;                        /* a weapon of the kind is there; the places that change */
        int pick[PC_UI_EQUIP_SLOTS], now[PC_UI_EQUIP_SLOTS]; /* in pool, -1 none */
        int before[4], after[4];                /* attack, magic, defense, magic defense */
    } style[PC_UI_STYLES];
'''), ('typedef struct {\n    int valid;                                  /* the bridge filled it this session */\n', 'enum { PC_UI_STYLE_ATTACK, PC_UI_STYLE_MAGIC, PC_UI_STYLE_DEFENSE, PC_UI_STYLE_TYPE, PC_UI_STYLE_CLASS = PC_UI_STYLE_TYPE + 3, PC_UI_STYLES = PC_UI_STYLE_CLASS + 6 };\ntypedef struct {\n    int valid;                                  /* the bridge filled it this session */\n'),
    ('       PC_UI_REQ_WS_GEMS_LEAVE   /*', '       PC_UI_REQ_AUTO, PC_UI_REQ_AUTO_BACK, /* Vagrant Story Enhanced: slot = the style; the gear before it */\n       PC_UI_REQ_WS_GEMS_LEAVE   /*'))
sub('pc/src/ui/equip_bridge.c', ('static void fill(void)\n{\n', 'static void auto_fill(vs_battle_actor2* actor); /* enh_auto.inc */\nstatic void fill(void)\n{\n'), ('    snap.valid = actor != NULL;\n', '    snap.valid = actor != NULL;\n    auto_fill(actor);\n'),
    ('void pc_ui_equip_requests(void)\n{\n', '#include "enh_auto.inc"\n\nvoid pc_ui_equip_requests(void)\n{\n'),
    ('        case PC_UI_REQ_QUICK_SET:\n', '        case PC_UI_REQ_AUTO:\n        case PC_UI_REQ_AUTO_BACK:\n            if (auto_request(&r)) {\n                vs_battle_playMenuSelectSfx();\n                changed = 1;\n            } else {\n                vs_battle_playInvalidSfx();\n            }\n            break;\n        case PC_UI_REQ_QUICK_SET:\n'))
sub('pc/src/ui/ui_shell.h', ('enum { PC_UI_EQ_GEAR, PC_UI_EQ_PICK, PC_UI_EQ_QUICK, PC_UI_EQ_QUICK_WEAPON, PC_UI_EQ_QUICK_SHIELD };\ntypedef struct {\n', 'enum { PC_UI_EQ_GEAR, PC_UI_EQ_PICK, PC_UI_EQ_QUICK, PC_UI_EQ_QUICK_WEAPON, PC_UI_EQ_QUICK_SHIELD, PC_UI_EQ_AUTO };\ntypedef struct {\n    int style;     /* Auto equip: the focused style */\n'))
sub('pc/src/ui/ui_shell_state.h', ('    int sub = 0;        // 0 Gear, 1 Quick swap\n', '    int sub = 0;        // 0 Gear, 1 Quick swap, 2 Auto equip\n    int style = 0;      // Auto equip: the focused style\n'))
sub('pc/src/ui/ui_shell.cpp', ('M_QUICK_SHIELD = PC_UI_EQ_QUICK_SHIELD };', 'M_QUICK_SHIELD = PC_UI_EQ_QUICK_SHIELD, M_AUTO = PC_UI_EQ_AUTO };'), ('"quick_weapon", "quick_shield"};', '"quick_weapon", "quick_shield", "auto"};'),
    ('    s.eq.mode = s.eq.sub ? M_QUICK : M_GEAR;\n', '    s.eq.mode = s.eq.sub == 2 ? M_AUTO : s.eq.sub ? M_QUICK : M_GEAR;\n'), ('two sub-tabs: either way swaps\n        e.sub = !e.sub;\n', 'three sub-tabs\n        e.sub = (e.sub + (in->pressed & PC_UI_SUB_NEXT ? 1 : 2)) % 3;\n'),
    ('    case M_QUICK:\n        if (in->repeat & PC_UI_DOWN)\n', '''    case M_AUTO:
        if (in->repeat & PC_UI_DOWN)
            e.style = (e.style + 1) % PC_UI_STYLES;
        if (in->repeat & PC_UI_UP)
            e.style = (e.style + PC_UI_STYLES - 1) % PC_UI_STYLES;
        if (equip_locked() || busy || !s.model.valid)
            break;
        if (in->pressed & PC_UI_CONFIRM)
            push(PC_UI_REQ_AUTO, e.style, -1, -1);
        else if ((in->pressed & PC_UI_ALT) && s.model.auto_undo)
            push(PC_UI_REQ_AUTO_BACK, 0, -1, -1);
        break;
    case M_QUICK:
        if (in->repeat & PC_UI_DOWN)
'''), ('    j += e.sub ? "quick" : "gear";\n', '    j += e.sub == 2 ? "auto" : e.sub ? "quick" : "gear";\n'),
    ('    j += "],\\"quick\\":[";\n    for (int i = 0; i < PC_UI_QUICK; ++i) {\n', '''    j += "]";
    if (e.mode == M_AUTO) {
        std::snprintf(buf, sizeof buf, ",\\"style\\":%d,\\"undo\\":%d,\\"gauge\\":%d,\\"styles\\":[", e.style, m.auto_undo, m.gauge);
        j += buf;
        for (int i = 0; i < PC_UI_STYLES; ++i) {
            const auto& a = m.style[i];
            std::snprintf(buf, sizeof buf, "%s{\\"ok\\":%d,\\"changes\\":%d,\\"before\\":[%d,%d,%d,%d],\\"after\\":[%d,%d,%d,%d],\\"wear\\":[", i ? "," : "", a.ok, a.changes, a.before[0], a.before[1], a.before[2], a.before[3], a.after[0], a.after[1], a.after[2], a.after[3]);
            j += buf;
            for (int k = 0; k < PC_UI_EQUIP_SLOTS; ++k)
                j += (k ? "," : "") + std::to_string(a.pick[k] >= 0 && a.pick[k] < m.pool_count ? m.pool[a.pick[k]].inventory : -1);
            j += "]}";
        }
        j += "]";
    }
    j += ",\\"quick\\":[";
    for (int i = 0; i < PC_UI_QUICK; ++i) {
'''),
    ('    case PC_UI_MOUSE_LIST:\n        if (!equipment || !picking()', '    case PC_UI_MOUSE_LIST:\n        if (equipment && e.mode == M_AUTO && index >= 0 && index < PC_UI_STYLES) {\n            e.style = index;\n            return true;\n        }\n        if (!equipment || !picking()'),
    ('(m.click_index != 0 && m.click_index != 1))\n', '(m.click_index != 0 && m.click_index != 1 && m.click_index != 2))\n'), ('    v->mode = s.eq.mode; // EquipMode is in PC_UI_EQ_* order\n', '    v->mode = s.eq.mode; // EquipMode is in PC_UI_EQ_* order\n    v->style = s.eq.style;\n'))
sub('pc/src/ui/ui_equip_draw.cpp', ('    const char* names[2] = {"GEAR", "QUICK SWAP"};\n', '    const char* names[3] = {"GEAR", "QUICK SWAP", "AUTO EQUIP"};\n'), ('    float x = x0, size = 12;\n    for (int i = 0; i < 2; ++i) {\n', '    float x = x0, size = 12;\n    for (int i = 0; i < 3; ++i) {\n'),
    ('} // namespace\n\nvoid draw_equipment(', '#include "ui/enh_auto_draw.inc"\n\n} // namespace\n\nvoid draw_equipment('), ('        out.hint(PC_PROMPT_L2, PC_PROMPT_R2, "Gear", PC_UI_SUB_NEXT);\n', '        out.hint(PC_PROMPT_L2, PC_PROMPT_R2, "Pages", PC_UI_SUB_NEXT);\n'), ('            out.hint(PC_PROMPT_L2, PC_PROMPT_R2, "Quick swap", PC_UI_SUB_NEXT);\n', '            out.hint(PC_PROMPT_L2, PC_PROMPT_R2, "Pages", PC_UI_SUB_NEXT);\n'),
    ('    case PC_UI_EQ_QUICK: {\n', '''    case PC_UI_EQ_AUTO: { // Vagrant Story Enhanced
        out.crumb = "Equipment" + std::string(NEXT) + "Auto equip";
        if (e.auto_valid) {
            auto_rows(f, t, x0, x1, y + 10, e, v, dt, reset, m);
            auto_card(f, t, top, e, v);
        } else {
            spinner(f, x0 + 22, y + 30, 6, t.ash);
            text(f, fonts.label, t.label_size, x0 + 38, y + 24, t.ash, "LOADING", 0.26f);
        }
        if (v.locked && v.reason)
            paragraph(f, t, x0 + 14, y + 10 + 20 + style_y(PC_UI_STYLES) + 4, x1 - x0 - 28, t.gold, v.reason);
        else if (e.auto_valid) {
            if (e.style[v.style].ok && e.style[v.style].changes)
                out.hint(PC_PROMPT_CIRCLE, -1, "Equip all", PC_UI_CONFIRM);
            if (e.auto_undo)
                out.hint(PC_PROMPT_SQUARE, -1, "Put back", PC_UI_ALT);
        }
        out.hint(PC_PROMPT_L2, PC_PROMPT_R2, "Pages", PC_UI_SUB_NEXT);
        out.hint(PC_PROMPT_TRIANGLE, -1, "Exit menu", PC_UI_EXIT);
        break;
    }
    case PC_UI_EQ_QUICK: {
'''))

# ---- drops and chests: the scene stays in sight. Dark only behind the words, the list no wider than it needs, its rows blue and green bars as the original's,
# and the whole slides in from both sides
sub('pc/src/ui/ui_draw.cpp', ('''    art_fill(f, v0, v1, t.ground);
    const char* title = pc_ui_loot_model()->chest ? "CHEST" : "LOOT";
''', '''    // Vagrant Story Enhanced: see-through; `open` 0..1 as it opens
    static float open = 0;
    static ui::Theme clear;
    if (!direct_shown)
        open = 0;
    open = approach(open, 1, dt, 0.28f);
    clear = shown;
    clear.panel = fade(shown.panel, art() ? 0.92f : 0.86f);
    const ui::Theme& t = clear;
    auto shade = [&](float x0, float y0, float x1, float y1, float tl, float tr, float br, float bl) {
        auto c = [&](float a) { return fade(0xFF000000u | (shown.ground & 0x00FFFFFFu), a * open); };
        f.dl->AddRectFilledMultiColor(ImVec2(v0.x + (v1.x - v0.x) * x0, v0.y + (v1.y - v0.y) * y0), ImVec2(v0.x + (v1.x - v0.x) * x1, v0.y + (v1.y - v0.y) * y1), c(tl), c(tr), c(br), c(bl));
    };
    shade(0, 0, 1, 1, 0.12f, 0.12f, 0.12f, 0.12f);
    shade(0, 0, 1, 0.22f, 0.8f, 0.8f, 0, 0);
    shade(0, 0.84f, 1, 1, 0, 0, 0.85f, 0.85f);
    shade(0, 0, 0.4f, 1, 0.4f, 0, 0, 0.4f);
    const int first_vertex = f.dl->VtxBuffer.Size, first_command = f.dl->CmdBuffer.Size - 1;
    const char* title = pc_ui_loot_model()->chest ? "CHEST" : "LOOT";
'''), ('void draw_direct(const Frame& f, const ui::Theme& t, float dt)\n', 'void draw_direct(const Frame& f, const ui::Theme& shown, float dt)\n'),
    ('    draw_footer(f, t, out, false, m);\n    send_pointer(m);\n    direct_shown = true;\n', '''    draw_footer(f, t, out, false, m);
    if (open < 0.999f) { // the left half comes from the left, the right half from the right
        float off = (1 - open) * f.s(90), mid = (v0.x + v1.x) * 0.5f;
        for (int i = first_vertex; i < f.dl->VtxBuffer.Size; ++i) {
            ImDrawVert& v = f.dl->VtxBuffer[i];
            v.pos.x += v.pos.x < mid ? -off : off;
            v.col = fade(v.col, open);
        }
        for (int i = first_command; i < f.dl->CmdBuffer.Size; ++i)
            f.dl->CmdBuffer[i].ClipRect.x -= off, f.dl->CmdBuffer[i].ClipRect.z += off;
    }
    send_pointer(m);
    direct_shown = true;
'''))
sub('pc/src/ui/ui_loot_draw.cpp', ('    float y = meters(f, t, x0, x1, top, g, v, m);\n', '    float y = meters(f, t, x0, x1, top, g, v, m);\n    x1 = std::fmin(x1, x0 + 404); // Vagrant Story Enhanced: the middle is left to the scene\n'),
    ('    if (count > 0)\n        focus_band(f, t, x0, anim.list_y, x1, anim.list_y + ROW_H);\n', '''    if (art()) // the original's blue rows, so that names can be read over the scene (under the chosen one's green)
        for (int i = 0; i < count; ++i) {
            float ry = y0 + (i - anim.scroll) * ROW_H;
            art_bar(f, f.p(x0, ry + 1), f.p(x1, ry + ROW_H), 0.82f, false);
        }
    if (count > 0)
        focus_band(f, t, x0, anim.list_y, x1, anim.list_y + ROW_H);
'''))

# ---- particles. documentation/32. Nothing here changes a picture:
# 1. before every group of particles the renderer looked through ALL polygons of the whole effect, whether their textures are up to date (so twice the particles cost four times), for each of the 60 pictures a second. The answer holds until a texture is written or filled
sub('pc/src/gpu_hw.c', ('''    int stopped = render_list_pages(list, tex_list_visit, NULL);
    if (!stopped)
''', '''    /* Vagrant Story Enhanced: a list's answer is kept while nothing was written (the versions' epoch) and no resource moved */
    static struct { uint32_t list, epoch; unsigned long long fills; int count, pin, stopped; } kept[64];
    typeof(kept[0])* k = &kept[list & 63];
    const int count = render_list_instances(list);
    int stopped;
    if (list && k->list == list && k->epoch == texture_versions.epoch && k->fills == (unsigned long long)tex_stat_fills && k->count == count && k->pin == tex_pin.slot)
        stopped = k->stopped;
    else {
        stopped = render_list_pages(list, tex_list_visit, NULL);
        k->list = list, k->epoch = texture_versions.epoch, k->fills = (unsigned long long)tex_stat_fills, k->count = count, k->pin = tex_pin.slot, k->stopped = stopped;
    }
    if (!stopped)
'''))
# 2. each particle's pose and vertices were worked out for its outline, its solid texels and its glowing ones, and all it needs sent twice: once now, the second draw sends only the settings that differ
sub('pc/src/vk_render.inc', ('''/* Uniforms, palette and vertex buffer for one instance, pushed (as
 * use_instance); returns its mesh. */
''', '''/* Vagrant Story Enhanced: what the draws of one translucent instance share (vk_draw_translucent; off elsewhere) */
static struct {
    int on, posed, blended, morph_known, sent, rest_bones;
    const draw_list* list;
    const list_instance* in;
    render_transform palette[RENDER_MAX_BONES];
    mesh_vertex* morphed;
    vk_slice bones, morph;
} vk_share;
static void vk_share_reset(int on, const draw_list* list, const list_instance* in)
{
    free(vk_share.morphed);
    vk_share.morphed = NULL;
    vk_share.on = on, vk_share.posed = vk_share.morph_known = vk_share.sent = 0;
    vk_share.list = list, vk_share.in = in;
}
static int vk_instance_palette(const draw_list* list, const list_instance* in, float t, render_transform* out)
{
    const int shared = vk_share.on && vk_share.list == list && vk_share.in == in;
    if (shared && vk_share.posed) {
        memcpy(out, vk_share.palette, (size_t)in->bones * sizeof *out);
        return vk_share.blended;
    }
    int blended = instance_palette(list, in, t, out);
    if (shared)
        memcpy(vk_share.palette, out, (size_t)in->bones * sizeof *out), vk_share.blended = blended, vk_share.posed = 1;
    return blended;
}
static mesh_vertex* vk_morph_vertices(const list_instance* in, const mesh_slot* mesh, const render_target* target)
{
    if (!vk_share.on || vk_share.in != in)
        return morph_vertices(in, mesh, target);
    if (!vk_share.morph_known)
        vk_share.morphed = morph_vertices(in, mesh, target), vk_share.morph_known = 1;
    return vk_share.morphed;
}
static void vk_morph_free(mesh_vertex* v)
{
    if (v != vk_share.morphed)
        free(v);
}
/* The same instance again, only the settings changed: everything else that vk_use_instance pushed and bound is still in place. */
static int vk_use_again(vk_draw_state* s)
{
    vk_slice ubo = vk_arena(sizeof s->ubo, s->ubo_alignment);
    if (!ubo.data)
        return 0;
    memcpy(ubo.data, &s->ubo, sizeof s->ubo);
    vk_descriptors d = { 0 };
    vk_descriptors_buffer(&d, 0, VK_DESCRIPTOR_TYPE_UNIFORM_BUFFER, ubo.buffer, ubo.offset, sizeof s->ubo);
    vk_descriptors_push(&d, VK_PIPELINE_BIND_POINT_GRAPHICS, vk_native_layout);
    return 1;
}
/* Uniforms, palette and vertex buffer for one instance, pushed (as
 * use_instance); returns its mesh. */
'''), ('    if (instance_palette(list, in, target->t, palette) && pass == 0)\n', '    if (vk_instance_palette(list, in, target->t, palette) && pass == 0)\n'),
    ('    if (!vk_palette(s, cam, palette, in->bones, !list->rules.objects, &bones))\n        return NULL;\n', '    const int again = vk_share.on && vk_share.list == list && vk_share.in == in && vk_share.sent;\n    if (again)\n        bones = vk_share.bones, rest_bones = vk_share.rest_bones;\n    else if (!vk_palette(s, cam, palette, in->bones, !list->rules.objects, &bones))\n        return NULL;\n'),
    ('    if (rest_bones) {\n        vk_slice grown', '    if (rest_bones && again)\n        u->detail[3] = (float)(in->bones * 4);\n    else if (rest_bones) {\n        vk_slice grown'),
    ('    mesh_vertex* morphed = morph_vertices(in, mesh, target);\n    vk_slice morph = { 0 };\n    if (morphed) {\n', '    mesh_vertex* morphed = vk_morph_vertices(in, mesh, target);\n    vk_slice morph = { 0 };\n    if (again)\n        morph = vk_share.morph;\n    else if (morphed) {\n'),
    ('            memcpy(morph.data, morphed, bytes);\n        free(morphed);\n', '            memcpy(morph.data, morphed, bytes);\n        vk_morph_free(morphed);\n'),
    ('    if (morph.data)\n        vkCmdBindVertexBuffers(', '    if (vk_share.on && vk_share.list == list && vk_share.in == in)\n        vk_share.bones = bones, vk_share.morph = morph, vk_share.rest_bones = rest_bones, vk_share.sent = 1;\n    if (morph.data)\n        vkCmdBindVertexBuffers('),
    ('    instance_palette(list, in, target->t, palette);\n    mesh_vertex* morphed = morph_vertices(in, mesh, target);\n', '    vk_instance_palette(list, in, target->t, palette);\n    mesh_vertex* morphed = vk_morph_vertices(in, mesh, target);\n'),
    ('            mesh = lookup(in->mesh);\n            current = instance;\n', '            mesh = lookup(in->mesh);\n            current = instance;\n            vk_share_reset(1, list, in);\n'),
    ('            if (vk_use_instance(&s, list, in, target, cam, 1, &interpolated))\n                vkCmdDrawIndexed(cmd, (uint32_t)(run - k) * 4, 1, (uint32_t)k * 4, 0, 0);\n        }\n        drawn += run - k;\n', '            if (used && vk_use_again(&s))\n                vkCmdDrawIndexed(cmd, (uint32_t)(run - k) * 4, 1, (uint32_t)k * 4, 0, 0);\n        }\n        drawn += run - k;\n'),
    ('        if (vk_use_instance(&s, list, in, target, cam, 0, &interpolated))\n            vkCmdDrawIndexed(cmd, (uint32_t)(run - k) * 4, 1, (uint32_t)k * 4, 0, 0);\n        /* ...then', '        const int used = vk_use_instance(&s, list, in, target, cam, 0, &interpolated) != NULL;\n        if (used)\n            vkCmdDrawIndexed(cmd, (uint32_t)(run - k) * 4, 1, (uint32_t)k * 4, 0, 0);\n        /* ...then'),
    ('        if (!vk_hw_viewport_scissor(target->clip))\n            return drawn;\n', '        if (!vk_hw_viewport_scissor(target->clip)) {\n            vk_share_reset(0, NULL, NULL);\n            return drawn;\n        }\n'),
    ('    if (target->count_stats) {\n        if (effects == RENDER_EFFECTS_SHADOWS) {\n', '    vk_share_reset(0, NULL, NULL);\n    if (target->count_stats) {\n        if (effects == RENDER_EFFECTS_SHADOWS) {\n'))
p = R / 'pc/src/vk_render.inc'; t = p.read_text(encoding='utf-8'); i = t.index('static int (*vk_polygon_bounds('); j = t.index('\n}\n', i); body = t[i:j]; assert body.count('free(morphed);') == 2, body.count('free(morphed);'); p.write_text(t[:i] + body.replace('free(morphed);', 'vk_morph_free(morphed);') + t[j:], encoding='utf-8', newline='\n')
# 3. the soft light's own pictures and programs were made at the first glow of a spell, 30 ms and more: with the targets now
sub('pc/src/vk_hw.c', ('    if (make_target(&vk_hw.ui)) { /* Vagrant Story Enhanced: now, not when the menu opens */\n', '''    {
        extern int pc_enh_soft_light;
        if (pc_enh_soft_light && hdr_target && vk.fragment_stores && make_blend_background(0))
            linear_make_pipelines(1);
    }
    if (make_target(&vk_hw.ui)) { /* Vagrant Story Enhanced: now, not when the menu opens */
'''), ('static int make_layer(vk_layer* l, VkFormat color_format);\nstatic int make_targets(', 'static int make_layer(vk_layer* l, VkFormat color_format);\nstatic int make_blend_background(int ms);\nstatic int linear_make_pipelines(int samples);\nstatic int make_targets('))

# ---- the ghost of the abandoned mines. It is two bodies in one place: 1B.SHP, solid, with a shimmer of one scrolling line of colours, and 1A.SHP, see-through, with the real skin, before it. The game sorts the first 12 steps back and the
# second 4 (their polygons' flags); by true depth they are equal, and the solid one hid the other: a striped figure. A model whose polygons are ALL marked back counts as that much further away (4 units a step) to what is drawn over it; every other model has unmarked polygons and stays as it was
sub('pc/src/render.c', ('    int rest_bones;\n    int retiring;', '    int rest_bones;\n    int back; /* Vagrant Story Enhanced: the least ordering-table bias of its polygons (the whole model is sorted that far back) */\n    int retiring;'),
    ('    memcpy(cpu, polygons, (size_t)count * sizeof *cpu);\n    mesh_slot* slot = slot_at(index);\n', '    memcpy(cpu, polygons, (size_t)count * sizeof *cpu);\n    mesh_slot* slot = slot_at(index);\n    slot->back = polygons[0].bias;\n    for (int i = 1; i < count; i++)\n        slot->back = polygons[i].bias < slot->back ? polygons[i].bias : slot->back;\n'))
sub('pc/src/vk_render.inc', ('u->override_texture[2] = in->override & RENDER_OVERRIDE_TEXTURE ? 1 : 0, u->override_texture[3] = 0;', 'u->override_texture[2] = in->override & RENDER_OVERRIDE_TEXTURE ? 1 : 0, u->override_texture[3] = list->rules.objects && mesh->back > 0 ? mesh->back * 4 : 0;'))
sub('pc/shaders/vulkan/native_common.glsl', ('    ivec4 override_texture; // 128: tpage, clut, on', '    ivec4 override_texture; // 128: tpage, clut, on, how far back the whole model is sorted (GTE units; Vagrant Story Enhanced)'))
p = R / 'pc/shaders/vulkan/native_frag.glsl'; t = p.read_text(encoding='utf-8')
for a, b, n in (('    float own_depth = depth;\n', '    float own_depth = depth;\n    float back = float(u.override_texture.w) / 65536.0; // Vagrant Story Enhanced: a model sorted back as a whole (the ghost\'s inner body)\n', 1),
                ('if (u.depth_pass != 0 && u.painter == 0 && tested > texelFetch(surface_depth', 'if (u.depth_pass != 0 && u.painter == 0 && tested + back > texelFetch(surface_depth', 1), ('u.surface_test == 1 ? tested > surface_z', 'u.surface_test == 1 ? tested + back > surface_z', 1),
                ('u.layer_slack == 2 ? tested : u.depth_pass != 0 ? own_depth : depth;', '(u.layer_slack == 2 ? tested : u.depth_pass != 0 ? own_depth : depth) + (u.translucent == 0 ? back : 0.0);', 2)): assert t.count(a) == n, (a, t.count(a)); t = t.replace(a, b)
p.write_text(t, encoding='utf-8', newline='\n')

# ---- which build this is: under every menu page, bottom left. The number is the newest one in README_PLAY.txt
import re
BUILD = re.search(r'^BUILDS\r?\n  (\d+) \(', (H / 'README_PLAY.txt').read_text(encoding='utf-8'), re.M).group(1)
sub('pc/src/ui/ui_draw.cpp', ('    // the crumb: what fits left of the hints (the tail always shows)\n    float x = t.margin_x;\n', f'''    // Vagrant Story Enhanced: which build this is
    text(f, fonts.label, t.hint_size, t.margin_x, f.H - 22, t.dim, "BUILD {BUILD}", 0.18f);
    // the crumb: what fits left of the hints (the tail always shows)
    float x = t.margin_x;
'''))

# ---- lightning over the whole picture: at its peak the picture is white on the PlayStation; here black speckles stayed on roofs and joints, because the relief's cavities and the
# shading in corners darkened the finished pixel, flash included. While a sheet covers the screen they darken the surface alone, and what was drawn over it is added as it is
sub('pc/src/gpu_hw.c', ('        if (!render_list_sheet(list))\n            render_list_translucent_triangles(', '        if (render_list_sheet(list))\n            sheet_vsync = sheet_clock(), sheet_seen = 1;\n        else\n            render_list_translucent_triangles('),
    ('static GLuint hw_target(void);\nstatic GLuint present_ui(GLuint source);\n', 'static unsigned sheet_clock(void) { return PH_VSYNC(); }\nint pc_hw_sheet_now(void) { return sheet_seen && PH_VSYNC() - sheet_vsync <= 8; } /* Vagrant Story Enhanced: a sheet over the whole screen in the last frames */\nstatic GLuint hw_target(void);\nstatic GLuint present_ui(GLuint source);\n'))
p = R / 'pc/src/gpu_hw.c'; t = p.read_text(encoding='utf-8'); a = 'static int rsuppress;\n'; assert t.count(a) == 1
p.write_text(t.replace(a, a + 'static unsigned sheet_vsync; /* Vagrant Story Enhanced: when a sheet covered the screen last (the lightning) */\nstatic int sheet_seen;\nstatic unsigned sheet_clock(void);\n'), encoding='utf-8', newline='\n')
sub('pc/src/vk_present.c', ('    u->quality1[1] = pc_ph()->ssao[gi ? 1 : 0];\n', '    u->quality1[1] = pc_ph()->ssao[gi ? 1 : 0];\n    extern int pc_hw_sheet_now(void) __attribute__((weak));\n    u->quality1[3] = pc_hw_sheet_now && pc_hw_sheet_now(); /* Vagrant Story Enhanced: lightning covers the screen */\n'))
sub('pc/shaders/vulkan/scaled.frag', ('            vec3 bsh = baked_shadow(vertex_light, shade.a, n.a); // (sun and sky, indirect, lights)\n', """            vec3 over = vec3(0.0); // Vagrant Story Enhanced: lightning drawn over this surface, not darkened by its relief and corners
            if (u.quality1.w != 0) {
                over = max(c - min(shade.a > 0.75 ? albedo * vertex_light : shade.rgb, vec3(1.0)), vec3(0.0));
                c -= over;
            }
            vec3 bsh = baked_shadow(vertex_light, shade.a, n.a); // (sun and sky, indirect, lights)
"""), ('            if (em_px) c = max(c, em);\n            c = rim_over(c, rim);\n            lit_done = true;\n', '            c += over;\n            if (em_px) c = max(c, em);\n            c = rim_over(c, rim);\n            lit_done = true;\n'))

# ---- the changes of scene in the opening. A frame that draws no background keeps the last picture on the PlayStation: a title card stays while the next room loads.
# When a room is left the game draws two frames with the transition alone; kind 3 of it draws nothing, so the picture stays. The port drew what the frame before had left there: the first of the two went black, the second showed the old speech bubble on black
sub(B + 'vs_render_presentFieldFrame.zig', ('// Resolve host drawing hooks after the field wait.\n', """/// Vagrant Story Enhanced: a frame that draws nothing: the buffers flip, the picture they hold stays.
pub noinline fn held() void {
    c.vs_main_showFrame(v.g.vs_main_frameBuf().*);
    c.vs_main_commitClut();
    c.pc_battle_frame_complete();
}

// Resolve host drawing hooks after the field wait.
"""))
sub(B + 'battle_exec.zig', ('                    field_frame.draw(room_unload.fadeOrderingTable());\n', """                    switch (v.g.vs_battle_screenTransitionEffect().*) { // Vagrant Story Enhanced: the kinds that draw (draw_screen_transition.zig)
                        0, 1, 2, 4, 5 => field_frame.draw(room_unload.fadeOrderingTable()),
                        else => field_frame.held(),
                    }
"""))
# back to the title: the game darkens the picture it kept. That picture was black already, but the black is a layer here, not in the picture, and with the layer gone the scene stood there again for twelve pictures
sub('pc/src/draw_items.c', ("""    pc_ui_record record = { .kind = PC_UI_SCREEN_FADE,
        .dialogue.fade = { .level = level, .white = white, .flat = flat } };
""", """    kept_black = !white && level >= 255, kept_vsync = pc_vsync_count(); /* Vagrant Story Enhanced */
    pc_ui_record record = { .kind = PC_UI_SCREEN_FADE,
        .dialogue.fade = { .level = level, .white = white, .flat = flat } };
"""), ('void pc_screen_fade(int item, int level, int white, int flat)\n{\n', """extern unsigned pc_vsync_count(void);
static int kept_black __attribute__((section(".data.rood_host"))); /* Vagrant Story Enhanced: the last fade was full black, and when */
static unsigned kept_vsync __attribute__((section(".data.rood_host")));
void pc_screen_fade(int item, int level, int white, int flat)
{
"""), ("""void pc_screen_fade_step(int level, int white)
{
    if (!pc_screen_fade_present_on())
        return;
""", """void pc_screen_fade_step(int level, int white)
{
    if (!pc_screen_fade_present_on())
        return;
    if (kept_black && pc_vsync_count() - kept_vsync <= 8) { /* Vagrant Story Enhanced: the kept picture is black, as it was seen */
        static const int both[4] = { 0, 0, 640, 224 };
        pc_hwc_frame_background(PC_VIEW_BACKGROUND_SKY, both);
        kept_vsync = pc_vsync_count();
    }
"""))

# ---- a door right before the lens. As with characters: the PlayStation never enlarges more than twice, and the shot is framed with that (a man
# looks through a half-open door 20 units before the camera). Room polygons that lie wholly in that zone, in the scenes that let walls come so near (their near limit is below the game's usual 64), are projected as there
sub('pc/shaders/vulkan/native.geom', ('float z_near = 0.0; // sprites', 'bool at_lens = false; // Vagrant Story Enhanced: a room polygon projected as the PlayStation does right at the lens, see main\nfloat z_near = 0.0; // sprites'), ('vec2 gte(vec3 q) {\n    float k = q.z * 2.0 > u.projection.y ? u.projection.y / q.z : 2.0;\n', 'vec2 gte(vec3 q) {\n    float k = at_lens || q.z * 2.0 > u.projection.y ? u.projection.y / q.z : 2.0;\n'),
    ('    int pieces = 0;\n    // Sort depth: the largest vertex SZ (the GTE saturates to 0..65535).\n', """    int pieces = 0;
    float stop = u.projection.y * 0.5;
    if (u.actor_window.w > 0.0 && u.rules.x < 64 && max(max(p[0].z, p[1].z), max(p[2].z, quad ? p[3].z : p[2].z)) < stop) {
        at_lens = true;
        for (int i = 0; i < 4; i++) {
            float z = max(p[i].z, 1.0);
            p[i] = vec3(p[i].xy * (z / stop), z);
        }
    }
    // Sort depth: the largest vertex SZ (the GTE saturates to 0..65535).
"""),
    ('(lost ? 512 : 0);\n', '(lost ? 512 : 0) | (at_lens ? 1024 : 0);\n'))
# (its texture lies flat, as there: the place on the screen no longer goes with the depth)
sub('pc/shaders/vulkan/native_frag.glsl', ('    vec2 relief_uv = u.perspective != 0 ?', '    vec2 relief_uv = (v_cut & 1024) != 0 ? v_uv_affine : u.perspective != 0 ?'), ('    vec3 v_color = u.perspective != 0 ?', '    vec3 v_color = (v_cut & 1024) != 0 ? v_color_affine : u.perspective != 0 ?'),
    ('    vec2 v_uv = u.perspective != 0 ?', '    vec2 v_uv = (v_cut & 1024) != 0 ? v_uv_affine : u.perspective != 0 ?'))

# ---- finer textures on people and rooms. smooth_textures 2: where a texel is larger than a pixel, the twelve around the place are weighed by a kernel that is turned and stretched along the edge there,
# so blocks go and edges stay sharp. After AMD FidelityFX Super Resolution 1.0, EASU (MIT licence, pc/licenses/fsr1.txt), here on the texture itself instead of the picture; see-through texels take no part, cut-outs keep their outline
sub('pc/shaders/vulkan/native_frag.glsl', ('        if (u.filtering != 0) {\n            vec2 q = v_uv - 0.5 + sh;\n', """        if (u.filtering == 2 && texel_size < 0.8) { // Vagrant Story Enhanced: fine textures
            vec2 q = v_uv - 0.5 + sh, f = fract(q);
            ivec2 base = ivec2(floor(q)), low = ivec2(floor(vec2(v_bounds.xy) + sh)), high = ivec2(floor(vec2(v_bounds.zw) + sh));
            vec3 C[16];
            float L[16], solid = 0.0, cover = 0.0;
            bool A[16];
            vec3 mean = vec3(0.0);
            for (int i = 0; i < 16; i++) {
                ivec2 o = ivec2(i & 3, i >> 2) - 1;
                A[i] = false;
                C[i] = vec3(0.0);
                if ((o.x == -1 || o.x == 2) && (o.y == -1 || o.y == 2)) continue; // (the corners take no part)
                ivec2 s = clamp(base + o, low, high);
                if (moving) s = uv_wrap(s, e, k);
                uint tk = texel_choice(uint(s.x) & 255u, uint(s.y) & 255u, tpage, clut, u.window);
                if (tk == 0u) continue;
                A[i] = true;
                C[i] = rgb(tk);
                mean += C[i];
                solid += 1.0;
                if (o.x >= 0 && o.x < 2 && o.y >= 0 && o.y < 2) cover += (o.x == 1 ? f.x : 1.0 - f.x) * (o.y == 1 ? f.y : 1.0 - f.y);
            }
            if (cover < 0.5) discard;
            mean /= solid;
            for (int i = 0; i < 16; i++) {
                if (!A[i]) C[i] = mean;
                L[i] = C[i].g + 0.5 * (C[i].r + C[i].b);
            }
            vec2 dir = vec2(0.0);
            float len = 0.0;
            vec3 least = vec3(31.0), most = vec3(0.0);
            for (int j = 0; j < 4; j++) { // the direction and the strength of the edge at the four texels around the place
                int m = 5 + (j & 1) + (j >> 1) * 4;
                float w = ((j & 1) != 0 ? f.x : 1.0 - f.x) * ((j >> 1) != 0 ? f.y : 1.0 - f.y);
                float dx = L[m + 1] - L[m - 1], dy = L[m + 4] - L[m - 4];
                float lx = clamp(abs(dx) / max(max(abs(L[m + 1] - L[m]), abs(L[m] - L[m - 1])), 1e-3), 0.0, 1.0);
                float ly = clamp(abs(dy) / max(max(abs(L[m + 4] - L[m]), abs(L[m] - L[m - 4])), 1e-3), 0.0, 1.0);
                dir += vec2(dx, dy) * w;
                len += (lx * lx + ly * ly) * w;
                least = min(least, C[m]), most = max(most, C[m]);
            }
            float dd = dot(dir, dir);
            dir = dd < 1e-4 ? vec2(1.0, 0.0) : dir * inversesqrt(dd);
            len *= 0.5;
            len *= len;
            float stretch = 1.0 / max(abs(dir.x), abs(dir.y)), lob = 0.5 - 0.29 * len, reach = 1.0 / lob;
            vec2 scale = vec2(1.0 + (stretch - 1.0) * len, 1.0 - 0.5 * len);
            vec3 sum = vec3(0.0);
            float weights = 0.0;
            for (int i = 0; i < 16; i++) {
                if (!A[i]) continue;
                vec2 o = vec2(float((i & 3) - 1), float((i >> 2) - 1)) - f;
                o = vec2(dot(o, dir), dot(o, vec2(-dir.y, dir.x))) * scale;
                float d2 = min(dot(o, o), reach), wb = 0.4 * d2 - 1.0, wa = lob * d2 - 1.0;
                float w = (1.5625 * wb * wb - 0.5625) * wa * wa;
                sum += C[i] * w, weights += w;
            }
            texel = clamp(sum / max(weights, 1e-3), least, most);
            if (t == 0u) t = 0x7fffu;
        } else if (u.filtering != 0) {
            vec2 q = v_uv - 0.5 + sh;
"""), ('    vec3 c = v_color, albedo = v_color;\n    vec4 shade = vec4(v_color, 0.5);\n', '    float texel_size = max(length(dFdx(v_uv)), length(dFdy(v_uv))); // Vagrant Story Enhanced: texels to a pixel\n    vec3 c = v_color, albedo = v_color;\n    vec4 shade = vec4(v_color, 0.5);\n'))
sub('pc/src/ui/ui_settings.cpp', ('    static const char* const posts[] = {"Off", "FXAA", "SMAA"};\n', '    static const char* const posts[] = {"Off", "FXAA", "SMAA"};\n    static const char* const textures[] = {"Pixels", "Soft", "Fine"}; // Vagrant Story Enhanced\n'),
    ('    g.push_back(toggle("smooth_textures", "Smooth textures", "Bilinear filtering on 3D textures. Off: the PS1\'s texels.",\n        &pc_hw_texture_filter)\n', '    g.push_back(choice("smooth_textures", "Textures", "On people and rooms. Pixels: as on the PlayStation. Soft: blurred. Fine: without blocks, edges stay sharp; costs a little more.",\n        &pc_hw_texture_filter, textures, 3)\n'))

# the last step to the screen's size, the same way (Handheld draws 448 lines, the Deck has 800; it went over 560 with two plain filters): the light is worked out at the 3D picture's own size, SMAA finds its edges there, and twelve pixels are weighed along the edge. Fewer pixels to light, fewer steps in outlines
sub('pc/src/vk_present.c', ('            int lit_w = view_w, lit_h = view_h, ssaa = 0;\n', '            int lit_w = view_w, lit_h = view_h, ssaa = 0, fine_scale = 0;\n'), ('                downsample_push push = { { (float)lit_w, (float)lit_h }, { (float)view_w, (float)view_h },\n                    pc_ph()->aa_downsample };\n', '                downsample_push push = { { (float)lit_w, (float)lit_h }, { (float)view_w, (float)view_h },\n                    fine_scale ? 4 : pc_ph()->aa_downsample };\n'))
sub('pc/shaders/vulkan/downsample.glsl', ('vec3 downsample(sampler2D src, vec2 st, vec2 src_size, vec2 dst_size, int filter_) {\n', """// Vagrant Story Enhanced, filter 4: enlarged along the edges, after EASU of AMD FidelityFX Super Resolution 1.0 (MIT licence, licenses/fsr1.txt)
vec3 fine_enlarge(sampler2D src, vec2 st, vec2 src_size) {
    vec2 q = st * src_size - 0.5, f = fract(q);
    ivec2 base = ivec2(floor(q)), last = ivec2(src_size) - 1;
    vec3 C[16];
    float L[16];
    for (int i = 0; i < 16; i++) {
        ivec2 o = ivec2(i & 3, i >> 2) - 1;
        if ((o.x == -1 || o.x == 2) && (o.y == -1 || o.y == 2)) continue;
        C[i] = texelFetch(src, clamp(base + o, ivec2(0), last), 0).rgb;
        L[i] = C[i].g + 0.5 * (C[i].r + C[i].b);
    }
    vec2 dir = vec2(0.0);
    float len = 0.0;
    vec3 least = vec3(1e9), most = vec3(-1e9);
    for (int j = 0; j < 4; j++) {
        int m = 5 + (j & 1) + (j >> 1) * 4;
        float w = ((j & 1) != 0 ? f.x : 1.0 - f.x) * ((j >> 1) != 0 ? f.y : 1.0 - f.y);
        float dx = L[m + 1] - L[m - 1], dy = L[m + 4] - L[m - 4];
        float lx = clamp(abs(dx) / max(max(abs(L[m + 1] - L[m]), abs(L[m] - L[m - 1])), 1e-5), 0.0, 1.0);
        float ly = clamp(abs(dy) / max(max(abs(L[m + 4] - L[m]), abs(L[m] - L[m - 4])), 1e-5), 0.0, 1.0);
        dir += vec2(dx, dy) * w;
        len += (lx * lx + ly * ly) * w;
        least = min(least, C[m]), most = max(most, C[m]);
    }
    float dd = dot(dir, dir);
    dir = dd < 1.0 / 32768.0 ? vec2(1.0, 0.0) : dir * inversesqrt(dd);
    len *= 0.5;
    len *= len;
    float stretch = 1.0 / max(abs(dir.x), abs(dir.y)), lob = 0.5 - 0.29 * len, reach = 1.0 / lob;
    vec2 scale = vec2(1.0 + (stretch - 1.0) * len, 1.0 - 0.5 * len);
    vec3 sum = vec3(0.0);
    float weights = 0.0;
    for (int i = 0; i < 16; i++) {
        ivec2 c = ivec2(i & 3, i >> 2) - 1;
        if ((c.x == -1 || c.x == 2) && (c.y == -1 || c.y == 2)) continue;
        vec2 o = vec2(c) - f;
        o = vec2(dot(o, dir), dot(o, vec2(-dir.y, dir.x))) * scale;
        float d2 = min(dot(o, o), reach), wb = 0.4 * d2 - 1.0, wa = lob * d2 - 1.0, w = (1.5625 * wb * wb - 0.5625) * wa * wa;
        sum += C[i] * w, weights += w;
    }
    return clamp(sum / max(weights, 1e-4), least, most);
}
vec3 downsample(sampler2D src, vec2 st, vec2 src_size, vec2 dst_size, int filter_) {
    if (filter_ == 4) return fine_enlarge(src, st, src_size);
"""))


# ---- the 92 story scenes the port's list lacks, against the PlayStation
# a room polygon that is only partly in the zone at the lens left its neighbour that is wholly in it (above): a step went through the tree beside Ashley. As there, every corner in the zone is projected with the limit, whatever the others do, so shared corners stay together
sub('pc/shaders/vulkan/native.geom', ('bool at_lens = false; //', 'bool near_lens = false; // (one with at least a corner there)\nbool at_lens = false; //'), ('    float k = at_lens || q.z', '    float k = near_lens || q.z'),
    ('u.rules.x < 64 && max(max(p[0].z, p[1].z), max(p[2].z, quad ? p[3].z : p[2].z)) < stop) {\n        at_lens = true;\n', 'u.rules.x < 64 && min(min(p[0].z, p[1].z), min(p[2].z, quad ? p[3].z : p[2].z)) < stop) {\n        near_lens = true;\n        at_lens = max(max(p[0].z, p[1].z), max(p[2].z, quad ? p[3].z : p[2].z)) < stop;\n'),
    ('            float z = max(p[i].z, 1.0);\n            p[i] = vec3(p[i].xy * (z / stop), z);\n        }\n    }\n    // Sort depth', '            float z = max(p[i].z, 1.0);\n            if (p[i].z < stop) p[i] = vec3(p[i].xy * (z / stop), z);\n        }\n    }\n    // Sort depth'),
    # the lightning's sheet is a little wider than the PlayStation's screen; on a wide one a dark strip stayed at the left edge
    ('    z_near = r > 160.0 ? 0.0 :', """    vec2 lo = vec2(1e9), hi = vec2(-1e9);
    for (int i = 0; i < 4; i++) {
        vec2 q = p[i].xy * u.projection.y / c.z + vec2(160.0, 112.0);
        lo = min(lo, q), hi = max(hi, q);
    }
    if (lo.x <= 32.0 && hi.x >= 288.0 && lo.y <= 32.0 && hi.y >= 192.0) // Vagrant Story Enhanced: it covers the screen, a wide one too
        for (int i = 0; i < 4; i++) p[i].x += sign(p[i].x - (lo.x + hi.x - 320.0) * 0.5 * c.z / u.projection.y) * 64.0 * c.z / u.projection.y;
    z_near = r > 160.0 ? 0.0 :"""))
# lamps, window glass and other glowing texels were drawn at full strength whatever colour the game gives their polygon ("never darkened"): stained glass white behind a dark stair, lamps white in a red flash and in a fade. They are as bright as the game draws them; the new light still leaves them alone
sub('pc/shaders/vulkan/emissive.glsl', ('    vec3 em = emissive_texel(u, v, tpage, win, t, scope);\n', '    vec3 em = min(emissive_texel(u, v, tpage, win, t, scope), c); // Vagrant Story Enhanced: never brighter than the game draws the texel\n'))
# spells, glows and flashes were added as light adds up: two half-bright layers gave 69 %, not white as on the PlayStation, so ice, bubbles, shock waves and breath were pale. "Soft light effects" is off now unless chosen (enhanced.c), and without it
# the picture needs no storage above full brightness either (half the memory traffic of every translucent draw)
sub('pc/src/vk_hw.c', ('    int world = settings.style[0], screen = settings.style[1];\n    return world == PC_BLEND_LINEAR', '    extern int pc_enh_soft_light; /* Vagrant Story Enhanced */\n    int world = settings.style[0], screen = settings.style[1];\n    if (!pc_enh_soft_light && world == PC_BLEND_MODERN)\n        world = PC_BLEND_CLASSIC;\n    if (!pc_enh_soft_light && screen == PC_BLEND_MODERN)\n        screen = PC_BLEND_CLASSIC;\n    return world == PC_BLEND_LINEAR'))
# a fade from or to white skips the flat (2D) pixels, for the display over it; while an echo of the last picture covers the screen, all of it counts as flat, so the white was missing at the start of several scenes (only a shadow turned white). Then the white is for the flat pixels too
sub('pc/src/gpu_hw.c', ('        capture_tpage = own_tpage, capture_clut = own_clut;\n    }\n#endif\n', '        capture_tpage = own_tpage, capture_clut = own_clut;\n        if (capture_taken && w[2] - w[0] >= 63 && w[3] - w[1] >= 220)\n            echo_vsync = sheet_clock(), echo_seen = 1; /* Vagrant Story Enhanced: a strip of the screen drawn over the screen */\n    }\n#endif\n'),
    ('static int sheet_seen;\n', 'static int sheet_seen;\nstatic unsigned echo_vsync; /* (and when a copy of the picture did) */\nstatic int echo_seen;\n'),
    ('    if (!pc_hw_active || !fade_held)\n        return 0.0f;\n    return fade_image_on ? fade_image : present_fade;\n', '    if (!pc_hw_active)\n        return 0.0f;\n    const float level = fade_image_on ? fade_image : present_fade;\n    if (level < 0.0f && echo_seen && sheet_clock() - echo_vsync <= 8) /* Vagrant Story Enhanced */\n        return level;\n    return fade_held ? level : 0.0f;\n'))
# textures right at the lens: the places followed the PlayStation's limit, the texture the true depth, so the nearest corner's colour filled a sword held at the camera (white instead of patterned steel). A corner nearer than the limit now counts as lying at it: the same place,
# and its texture even, as there; its depth for hiding stays the true one. The rooms' own flat texture for such polygons (above) is not needed any more
sub('pc/shaders/vulkan/native.geom', ('bool near_lens = false; //', 'float lens_stop = 0.0; // Vagrant Story Enhanced: > 0: corners nearer than this lie at it (their place is made for that already)\nbool near_lens = false; //'),
    ('    vec3 q = p[i];\n    // Vulkan clip depth', '    vec3 q = p[i], e = q.z < lens_stop ? vec3(q.xy * (lens_stop / q.z), lens_stop) : q;\n    // Vulkan clip depth'),
    ('    gl_Position = vec4((u.projection.z * q.z + u.projection.x * q.x) / 512.0 - q.z,\n                       (u.projection.w * q.z + u.projection.y * q.y) / 256.0 - q.z,\n                       u.clip_z.y * (q.z - u.clip_z.x) / (u.clip_z.y - u.clip_z.x), q.z);\n',
     '    gl_Position = vec4((u.projection.z * e.z + u.projection.x * e.x) / 512.0 - e.z,\n                       (u.projection.w * e.z + u.projection.y * e.y) / 256.0 - e.z,\n                       u.clip_z.y * (e.z - u.clip_z.x) / (u.clip_z.y - u.clip_z.x), e.z);\n'),
    ('v_color_persp *= q.z, v_uv_persp *= q.z;', 'v_color_persp *= e.z, v_uv_persp *= e.z;'),
    ('            float stop = u.projection.y * 0.5;\n            if (p[i].z < stop) {\n', '            float stop = u.projection.y * 0.5;\n            if (p[i].z < stop) {\n                lens_stop = stop;\n'),
    ('        near_lens = true;\n        at_lens = max(max(p[0].z, p[1].z), max(p[2].z, quad ? p[3].z : p[2].z)) < stop;\n', '        near_lens = true;\n        lens_stop = stop;\n'))
# lamps that are out: the light put into the rooms' lamps shone in a crypt whose lanterns do not burn (orange walls where the PlayStation shows black). The game paints a burning lamp's light into the corners of the walls around it, so a lamp with nothing bright near it is out
sub('pc/src/lights.cpp', ('extern "C" int pc_lights_world(float position[][4], float color[][4], float direction[][4],\n    float extent_right[][4], float extent_up[][4], int shadows[], int max)\n{\n    PC_PRESENT_GUARD("pc_lights_world");\n', """/* Vagrant Story Enhanced: how much of a lamp's light is on (0..1): by the brightest twentieth of the room's own colours within reach of it. */
static float lamp_lit(const float at[3])
{
    struct Seen { float p[3], lit; };
    static std::vector<Seen> seen;
    static int serial = -1;
    if (serial != pc_scene_serial())
        serial = pc_scene_serial(), seen.clear();
    for (const Seen& s : seen)
        if (fabsf(s.p[0] - at[0]) + fabsf(s.p[1] - at[1]) + fabsf(s.p[2] - at[2]) < 1.0f)
            return s.lit;
    int count = 0;
    const scene_triangle* tri = pc_scene_triangle_data(&count);
    std::vector<int> bright;
    for (int i = 0; tri && i < count; i++)
        for (const scene_vertex& v : tri[i].vertex) {
            const float x = v.position[0] - at[0], y = v.position[1] - at[1], z = v.position[2] - at[2];
            if (x * x + y * y + z * z < 400.0f * 400.0f)
                bright.push_back(std::max({ (int)v.rgb[0], (int)v.rgb[1], (int)v.rgb[2] }));
        }
    float lit = 1.0f;
    if (bright.size() >= 12) { /* (else nothing to judge by) */
        std::sort(bright.begin(), bright.end());
        const float top = (float)bright[bright.size() * 19 / 20], x = fminf(fmaxf((top - 100.0f) / 50.0f, 0.0f), 1.0f);
        lit = x * x * (3.0f - 2.0f * x);
        if (getenv("ENH_LAMP_LOG"))
            fprintf(stderr, "[lamp] %d/%d at %.0f %.0f %.0f: %d corners, brightest %.0f, middle %d, lit %.2f\\n", zone, room, at[0], at[1], at[2], (int)bright.size(), top, bright[bright.size() / 2], lit);
    }
    if (tri && count > 0)
        seen.push_back({ { at[0], at[1], at[2] }, lit });
    return lit;
}
extern "C" int pc_lights_world(float position[][4], float color[][4], float direction[][4],
    float extent_right[][4], float extent_up[][4], int shadows[], int max)
{
    PC_PRESENT_GUARD("pc_lights_world");
"""), ('            candidates.push_back({ from_eval(e), e.light_size, importance, e.shadow_skip, key });\n', """            const float lit = actors[i].id.empty() ? 1.0f : lamp_lit(actors[i].position); /* Vagrant Story Enhanced */
            if (lit <= 0.0f)
                continue;
            candidates.push_back({ from_eval(e), e.light_size, importance, e.shadow_skip, key });
            candidates.back().l.intensity *= lit;
"""))
# smoothed see-through pictures (splinters, dust, smoke): a place whose own texel is empty but which its neighbours fill counted as solid, so it was drawn over the scene instead of added to it: black specks and dark rims. It is as see-through as the neighbours that fill it
sub('pc/shaders/vulkan/native_frag.glsl', ('            float L[16], solid = 0.0, cover = 0.0;\n', '            float L[16], solid = 0.0, cover = 0.0;\n            uint through = 0u; // Vagrant Story Enhanced: the neighbours\' see-through bit\n'),
    ('if (o.x >= 0 && o.x < 2 && o.y >= 0 && o.y < 2) cover += (o.x == 1 ? f.x : 1.0 - f.x) * (o.y == 1 ? f.y : 1.0 - f.y);', 'if (o.x >= 0 && o.x < 2 && o.y >= 0 && o.y < 2) cover += (o.x == 1 ? f.x : 1.0 - f.x) * (o.y == 1 ? f.y : 1.0 - f.y), through |= tk & 0x8000u;'),
    ('            texel = clamp(sum / max(weights, 1e-3), least, most);\n            if (t == 0u) t = 0x7fffu;\n', '            texel = clamp(sum / max(weights, 1e-3), least, most);\n            if (t == 0u) t = 0x7fffu | through;\n'),
    ('            vec3 sum = vec3(0.0);\n            float cover = 0.0;\n            for (int i = 0; i < 4; i++) {\n', '            vec3 sum = vec3(0.0);\n            float cover = 0.0;\n            uint through = 0u; // Vagrant Story Enhanced\n            for (int i = 0; i < 4; i++) {\n'),
    ('                if (tk != 0u) { sum += rgb(tk) * w; cover += w; }\n', '                if (tk != 0u) { sum += rgb(tk) * w; cover += w; through |= tk & 0x8000u; }\n'),
    ('            texel = sum / cover;\n            if (t == 0u) t = 0x7fffu;\n', '            texel = sum / cover;\n            if (t == 0u) t = 0x7fffu | through;\n'))
sub('pc/shaders/vulkan/hw_frag.glsl', ('            vec3 sum = vec3(0.0);\n            float cover = 0.0;\n            for (int k = 0; k < 4; k++) {\n', '            vec3 sum = vec3(0.0);\n            float cover = 0.0;\n            uint through = 0u; // Vagrant Story Enhanced\n            for (int k = 0; k < 4; k++) {\n'),
    ('                if (tk != 0u) { sum += rgb(tk) * w; cover += w; }\n', '                if (tk != 0u) { sum += rgb(tk) * w; cover += w; through |= tk & 0x8000u; }\n'), ('            if (t == 0u) t = 0x7fffu;\n', '            if (t == 0u) t = 0x7fffu | through;\n'))
# many faint layers over each other (the burning city: some 155 pictures at a tenth of their brightness): the PlayStation has 32 steps a channel, so in each layer the weak green and blue fall away and red stays; here every fraction was added, yellow clouds.
# Its dither runs from -4 to 3 before the last three bits are cut, on average exactly 4 of 248 less a layer (nothing below that): the same here, without its steps
sub('pc/shaders/vulkan/native_frag.glsl', ('    color = vec4(c, float(mask));\n', '    if (semi && ((tpage >> 5) & 3u) != 0u && (code & 5u) == 4u) c = max(c - (((tpage >> 5) & 3u) == 3u ? 16.0 : 4.0) / 248.0, vec3(0.0)); // Vagrant Story Enhanced: what the PlayStation cuts off a layer (B + F / 4 is cut twice)\n    color = vec4(c, float(mask));\n'))
sub('pc/shaders/vulkan/hw_frag.glsl', ('    color = vec4(c, float(mask));\n', '    if (semi && v_normal.w > 0.5 && ((tpage >> 5) & 3u) != 0u && (flags & 3u) == 1u) c = max(c - (((tpage >> 5) & 3u) == 3u ? 16.0 : 4.0) / 248.0, vec3(0.0)); // Vagrant Story Enhanced: as native_frag.glsl\n    color = vec4(c, float(mask));\n'))
# the soft end of the bright range is for the light we add: a colour the game itself draws up to white stays as it is (white effects had become a light grey)
sub('pc/shaders/vulkan/scaled.frag', ('&& !blend_hdr) c = mix(c, 1.0 - shoulder.y * exp(-(c - shoulder.x) / shoulder.y), step(shoulder.x, c));', '&& !blend_hdr) c = max(mix(c, 1.0 - shoulder.y * exp(-(c - shoulder.x) / shoulder.y), step(shoulder.x, c)), min(c, min(s.c, vec3(1.0))));'))
# Game Over, wide picture: for one frame the picture stood 26 pixels to the left, with texture memory as coloured noise at the right edge. Where the new picture lies is found from the areas the two were drawn in; when a frame holds nothing but 2D clipped to the 4:3 middle,
# its area begins 26 pixels further in. The two buffers lie a whole picture apart
sub('pc/src/gpu_hw.c', ('    const int dx = b_area->clip[0] - a_area->clip[0], dy = b_area->clip[1] - a_area->clip[1];\n    if (display_rect[0] + dx < 0', """    int dx = b_area->clip[0] - a_area->clip[0];
    const int dy = b_area->clip[1] - a_area->clip[1];
    if (display_rect[2] > 0) { /* Vagrant Story Enhanced */
        const int w = display_rect[2], whole = (dx + (dx < 0 ? -w / 2 : w / 2)) / w * w;
        if (abs(dx - whole) <= w / 4)
            dx = whole;
    }
    if (display_rect[0] + dx < 0"""))
# an event script that links a character who is not in the room (found when a test ran one in the wrong room): the PlayStation reads empty memory and goes on, here the game stopped
sub(B + 'vs_actors_attachActorToParentBone.zig', ('    const temp_a0: *v.D_800F4538_t = psx.at(v.g.vs_actors_actorRecords(), arg0).*.?;\n', '    if (arg0 < 0 or arg0 > 16) return; // Vagrant Story Enhanced: nobody there\n    const temp_a0: *v.D_800F4538_t = psx.at(v.g.vs_actors_actorRecords(), arg0).* orelse return;\n'))
sub(B + 'vs_battle_detachActor.zig', ('    const temp_a0: *v.D_800F4538_t = v.g.vs_actors_actorRecords()[@intCast(arg0)].?;\n', '    if (arg0 < 0 or arg0 > 16) return -1; // Vagrant Story Enhanced: nobody there\n    const temp_a0: *v.D_800F4538_t = v.g.vs_actors_actorRecords()[@intCast(arg0)] orelse return -1;\n'),
    ('    const nBones: c_int = @as(c_int, v.g.vs_actors_actorRecords()[@intCast(temp_v1)].?.instance.nBones);\n', '    const parent = v.g.vs_actors_actorRecords()[@intCast(temp_v1)] orelse return -1;\n    const nBones: c_int = @as(c_int, parent.instance.nBones);\n'))
# dark smoke that comes out of a body covered it: a sprite is tested at its nearest point, so that flames do not cut into their wall, and that lifted each puff out of the body. The PlayStation sorts it by its centre: so a darkening one over a character does here (over the room as before)
sub('pc/src/vk_render.inc', ('    if (effects)\n        s.ubo.surface = 0.0f; /* unlit: effects light nothing up themselves */\n', """    if (effects)
        s.ubo.surface = 0.0f; /* unlit: effects light nothing up themselves */
    if (effects == RENDER_EFFECTS_SPRITES && vk_room_keyed == set) { /* Vagrant Story Enhanced: which of the surfaces are still the room's */
        const vk_image* room = vk_hw_depth(vk_hw_token_samples(target->fbo) > 1 ? VK_TOKEN_MS_ROOM_ONLY : VK_TOKEN_ROOM_ONLY);
        if (room)
            s.room_only = room->view, s.ubo.occl_soft[2] = 1;
    }
"""))
sub('pc/shaders/vulkan/native.geom', ('(at_lens ? 1024 : 0);\n    v_bary = vec3(corner == 0 ? 1.0 : 0.0, corner == 1 ? 1.0 : 0.0, corner == 2 ? 1.0 : 0.0);\n', '(at_lens ? 1024 : 0) | (own_piece && ((tpage >> 5) & 3u) == 2u ? 2048 : 0);\n    v_bary = own_piece ? vec3(z_near) : vec3(corner == 0 ? 1.0 : 0.0, corner == 1 ? 1.0 : 0.0, corner == 2 ? 1.0 : 0.0);\n'),
    ('float lens_stop = 0.0; //', 'bool own_piece = false; // Vagrant Story Enhanced: a sprite\nfloat lens_stop = 0.0; //'), ('    n = vec3(0.0, 0.0, -1.0);\n    triangle(0, 1, 2);\n    triangle(1, 3, 2);\n}\n// A ribbon', '    n = vec3(0.0, 0.0, -1.0);\n    own_piece = true;\n    triangle(0, 1, 2);\n    triangle(1, 3, 2);\n}\n// A ribbon'))
sub('pc/shaders/vulkan/native_frag.glsl', ('    uint code = v_state.x, tpage = v_state.y, clut = v_state.z;\n', """    if ((v_cut & 2048) != 0 && u.occl_soft.z != 0) { // Vagrant Story Enhanced: a darkening sprite over a character: by its centre
        float there = texelFetch(surface_depth, ivec2(gl_FragCoord.xy), 0).r;
        if (there < 1.0 && there != texelFetch(room_only, ivec2(gl_FragCoord.xy), 0).r && v_z + v_bary.x > there * 65536.0) discard;
    }
    uint code = v_state.x, tpage = v_state.y, clut = v_state.z;
"""))
# the same in the other functions a script calls with a character's number: those that return nothing leave a missing one alone
for name in ('beginActorJumpMovement', 'drawActorModelWhileHidden', 'playActorAnimationAtFrame', 'rotateActorByAtRate', 'rotateActorToAtRate', 'setActorRotation', 'startActorAppearanceTransition', 'turnActorToAtRate', 'turnActorTowardTileAtRate'):
    f = R / B / f'vs_actors_{name}.zig'; t = f.read_text(encoding='utf-8'); m = re.search(r'callconv\(\.c\) (\w+) \{', t); n = 0
    if m[1] in ('void', 'c_int'):
        t, n = re.subn(r'(psx\.at\(v\.g\.vs_actors_actorRecords\(\), \w+\)\.\*)\.\?;', r'\1 orelse return%s; // Vagrant Story Enhanced: nobody there' % (' 0' if m[1] == 'c_int' else ''), t)
    assert n >= 1, (name, m[1]); f.write_text(t, encoding='utf-8', newline='\n')

# rings, grids and cloud surfaces against the room (the last boss's "Bloody Sin": the tower was missing behind its clouds, documentation/46): they were drawn over all of the room. On the PlayStation each of their pieces has a slot in the
# ordering table and every room polygon in a nearer slot is painted after it. The room's slot at each dot is kept already (VK_TOKEN_ROOM_KEY), so a piece now leaves out the dots where the room's own surface lies in a nearer slot than its own.
# Also: a piece with a corner past the table's far end was left out, though the game had kept it by the mean of its corners: a cloud dome had straight cut edges
sub('pc/src/draw_items.h', ('    const struct pc_grid* grid;\n} pc_patch;', '    const struct pc_grid* grid;\n    const short* slots; /* Vagrant Story Enhanced: the ordering table slot of each cell (pc_prim_patch) */\n} pc_patch;'))
sub('pc/src/prim_native.inc', ("""            int drawn = 0, depth;
            for (int k = 0; k < cells; k++)
                if (prim_patch_depth(r, k, &depth))
                    keys[drawn++] = (long long)depth * 256 + k;
""", """            int drawn = 0, depth;
            short slots[PRIM_MAX_CELLS] = { 0 }; /* Vagrant Story Enhanced */
            for (int k = 0; k < cells; k++)
                if (prim_patch_depth(r, k, &depth)) {
                    keys[drawn++] = (long long)depth * 256 + k;
                    slots[k] = (short)(depth < 0 ? 0 : depth);
                }
            pc_patch placed = *p;
            placed.slots = slots;
"""), ('            if (pc_effect_patch_native(p, order, &list, &first)) {', '            if (pc_effect_patch_native(&placed, order, &list, &first)) {'))
sub('pc/src/effect_native.c', ("""                q->flags = RENDER_POLY_QUAD | RENDER_POLY_DOUBLE_SIDED;
                cell_entry[r * ncols + c]""", """                q->flags = RENDER_POLY_QUAD | RENDER_POLY_DOUBLE_SIDED;
                const int slot = p->slots ? p->slots[r * ncols + c] : 0; /* Vagrant Story Enhanced: 0: before the whole room */
                q->bias = (uint8_t)slot, q->uv_effect = (uint8_t)(slot >> 8);
                cell_entry[r * ncols + c]"""),
    ('    static uint32_t cell_entry[PATCH_POINTS * 2], entries[PATCH_POINTS * 2];\n', '    static uint32_t cell_entry[PATCH_POINTS * 2], entries[PATCH_POINTS * 2];\n    static uint8_t kept[PATCH_POINTS * 2]; /* Vagrant Story Enhanced: which cells are drawn is the game\'s decision */\n    memset(kept, RENDER_TRANSLUCENT_DECIDED, sizeof kept);\n'),
    ('render_list_translucent(patch_list, entries, NULL, cells);', 'render_list_translucent(patch_list, entries, kept, cells);'),
    ('            cell_entry[c0 + k] = (uint32_t)instance << 16 | (uint32_t)k;\n', '            const int slot = c->slot < 0 || c->slot > 0x7ff ? 0 : c->slot; /* Vagrant Story Enhanced */\n            q->bias = (uint8_t)slot, q->uv_effect = (uint8_t)(slot >> 8);\n            cell_entry[c0 + k] = (uint32_t)instance << 16 | (uint32_t)k;\n'),
    ('    static uint32_t cell_entry[4096], entries[4096];\n', '    static uint32_t cell_entry[4096], entries[4096];\n    static uint8_t kept[4096]; /* Vagrant Story Enhanced */\n    memset(kept, RENDER_TRANSLUCENT_DECIDED, sizeof kept);\n'),
    ('render_list_translucent(list, entries, NULL, count);', 'render_list_translucent(list, entries, kept, count);'))
sub('pc/src/vk_render.inc', ('            s.room_only = room->view, s.ubo.occl_soft[2] = 1;\n    }\n', """            s.room_only = room->view, s.ubo.occl_soft[2] = 1;
    }
    if (effects == RENDER_EFFECTS_OVERLAY && vk_room_keyed == set) { /* Vagrant Story Enhanced: the room's polygons in nearer slots stay before it */
        const int many = vk_hw_token_samples(target->fbo) > 1;
        const vk_image* key = vk_hw_depth(many ? VK_TOKEN_MS_ROOM_KEY : VK_TOKEN_ROOM_KEY);
        const vk_image* room = vk_hw_depth(many ? VK_TOKEN_MS_ROOM_ONLY : VK_TOKEN_ROOM_ONLY);
        if (key && room)
            s.room_key = key->view, s.room_only = room->view, s.ubo.surface_test = 5;
    }
"""))
sub('pc/shaders/vulkan/native.geom', ('    if ((flags & 8u) != 0u) { sprite_main(); return; }\n', '    if (u.surface_test == 5) order_key = g_bias[0] | (g_effect[0] << 8); // Vagrant Story Enhanced: an effect piece\'s slot (effect_native.c)\n    if ((flags & 8u) != 0u) { sprite_main(); return; }\n'))
sub('pc/shaders/vulkan/native_frag.glsl', ('            : u.surface_test == 3 ? surface_z < 1.0 && v_z > surface_z * 65536.0 * 1.02 + 8.0\n', """            : u.surface_test == 3 ? surface_z < 1.0 && v_z > surface_z * 65536.0 * 1.02 + 8.0
            // Vagrant Story Enhanced: rings, grids, clouds: where the room's own surface lies in a nearer slot
            : u.surface_test == 5 ? surface_z < 1.0 && surface_z == texelFetch(room_only, ivec2(gl_FragCoord.xy), 0).r
                && (uint(texelFetch(room_key, ivec2(gl_FragCoord.xy), 0).r * 16777215.0 + 0.5) >> 10) < v_order
"""))

# a foe that dies flashed white for one picture (documentation/47): the game turns his palette white in the same step in which it begins to draw him see-through and dark. The pictures in between two steps of the game draw the last step's
# people again, but with the palettes as they are by then. 2D already goes back to the versions it was drawn with; people, foes and weapons do now too
sub('pc/src/gpu_hw.c', ("""static void photo_place_opaque(recording* rec, uint32_t list);
static void record_native(""", """static void photo_place_opaque(recording* rec, uint32_t list);
typedef struct {
    recording* rec;
    uint32_t epoch;
    int binds;
} native_binds;
static int native_bind_visit(void* context, unsigned tpage, unsigned clut)
{
    native_binds* n = context;
    tex_use(tpage, clut, n->epoch, n->rec->binds + n->rec->bind_count, MAX_BINDS - n->rec->bind_count, &n->binds);
    return 0;
}
static void record_native("""), ("""    op->fill = 2;
    op->order = 0;
    memcpy(op->clip, clip, sizeof op->clip);
    op->first = (int)list, op->count = ox, op->blend = oy;
    op->window = window, op->mask = (unsigned)mask;
""", """    op->fill = 2;
    op->order = 0;
    memcpy(op->clip, clip, sizeof op->clip);
    op->first = (int)list, op->count = ox, op->blend = oy;
    op->window = window, op->mask = (unsigned)mask;
    op->bind_first = rec->bind_count, op->bind_count = 0;
    if (render_list_objects(list) == 1) { /* Vagrant Story Enhanced: what the models were drawn with */
        static uint32_t epoch = 1u << 31; /* (apart from the batches' own) */
        native_binds n = { rec, ++epoch, 0 };
        render_list_pages(list, native_bind_visit, &n);
        if (n.binds <= MAX_BINDS - rec->bind_count)
            op->bind_count = n.binds, rec->bind_count += n.binds;
    }
"""), ("""static int draw_native(GLuint fbo, uint32_t list, const int* clip, int ox, int oy, unsigned window, int mask,
    const render_camera* camera, float t)
{
""", """static const res_bind* native_replay_binds; /* Vagrant Story Enhanced: the versions a replayed list of models was drawn with */
static int native_replay_bind_count;
static int draw_native(GLuint fbo, uint32_t list, const int* clip, int ox, int oy, unsigned window, int mask,
    const render_camera* camera, float t)
{
"""), ("""        target.window |= WINDOW_RESOURCE; /* every page the list samples is a current pure-upload resource (a replay's lists too: they have no history) */
    }
""", """        target.window |= WINDOW_RESOURCE; /* every page the list samples is a current pure-upload resource */
        if (native_replay_bind_count > 0)
            tex_rebind(native_replay_binds, native_replay_bind_count); /* (tex_restore before the next one) */
    }
"""), ("""            } else
                draw_native(replay.fbo, (uint32_t)op->first, op->clip, op->count, op->blend, op->window, (int)op->mask,
                    &camera, t);
            continue;
""", """            } else {
                native_replay_binds = b->binds + op->bind_first, native_replay_bind_count = op->bind_count;
                draw_native(replay.fbo, (uint32_t)op->first, op->clip, op->count, op->blend, op->window, (int)op->mask,
                    &camera, t);
                native_replay_bind_count = 0;
            }
            continue;
"""))
# the disc as it is or inside a zip, found by its checksum (user's rule of 30 December 2026; enh_disc.c). What it does is shown in a window of its own, drawn without the graphics card: the game's window is not there yet
shutil.copy(H / 'enh_disc.c', R / 'pc/src/enh_disc.c')
p = R / 'pc/tools/build_boot.py'; t = p.read_text(encoding='utf-8'); assert t.count('"enhanced",') == 2; p.write_text(t.replace('"enhanced",', '"enhanced", "enh_disc",'), encoding='utf-8', newline='\n')
sub('pc/src/boot_runtime.c', ("    pc_window_init(window, fast); /* loads the settings (dev_overlay.cpp) */\n", """    if (!studio_app) { /* Vagrant Story Enhanced */
        extern int pc_enh_disc_ready(void);
        extern int pc_enh_disc_shown;
        pc_enh_disc_shown = window;
        const int disc = pc_enh_disc_ready();
        if (disc != 1)
            return disc == 0; /* (left by the player: no error) */
    }
    pc_window_init(window, fast); /* loads the settings (dev_overlay.cpp) */
"""))
shutil.copy(H / 'enh_disc_window.inc', R / 'pc/src/enh_disc_window.inc')
sub('pc/src/boot_window.c', ("void pc_window_init(int enabled, int run_fast)\n{\n", '#include "enh_disc_window.inc" /* Vagrant Story Enhanced */\nvoid pc_window_init(int enabled, int run_fast)\n{\n'))

# the title screen says how to open the menu and how to leave the game (enhanced.c pc_enh_title_hint); one push of the stick is one line in every menu: a direction ends only when the stick is clearly back, so a stick that trembles
# at the threshold no longer counts twice (a second pad or a key sent along never did: one pad is active, and all of it is one word)
sub('pc/src/boot_controller.c', ("""    unsigned result = 0;
    int x = s->axes[SDL_GAMEPAD_AXIS_LEFTX], y = s->axes[SDL_GAMEPAD_AXIS_LEFTY];
    if (x < -12000)
        result |= 1u << 15;
    if (x > 12000)
        result |= 1u << 13;
    if (y < -12000)
        result |= 1u << 12;
    if (y > 12000)
        result |= 1u << 14;
    return result;
""", """    unsigned result = 0;
    static unsigned held; /* Vagrant Story Enhanced: the directions as they were */
    int x = s->axes[SDL_GAMEPAD_AXIS_LEFTX], y = s->axes[SDL_GAMEPAD_AXIS_LEFTY];
    const int way[4][2] = { { 15, -x }, { 13, x }, { 12, -y }, { 14, y } };
    for (int i = 0; i < 4; i++)
        if (way[i][1] > (held >> way[i][0] & 1 ? 7000 : 12000))
            result |= 1u << way[i][0];
    return held = result;
"""))
sub('pc/src/boot_gamepad.c', ("""static void log_pad(const char* what, SDL_Gamepad* gamepad)
""", """/* Vagrant Story Enhanced: what the button bound to the game's `button` (the pad word's bit) is called on what the player holds: the pad in use, else the keyboard. */
void pc_enh_button_word(int button, char* out, int size)
{
    if (button < 0 || button >= PC_PAD_BUTTONS)
        return;
    if (!pad) {
        const char* key = pc_bind_keys[button][0] ? SDL_GetKeyName(pc_bind_keys[button][0]) : "";
        if (*key)
            snprintf(out, (size_t)size, "%s", key);
        return;
    }
    const int e = pc_bind_pad[button];
    const SDL_GamepadType type = SDL_GetGamepadType(pad);
    const int ps = type == SDL_GAMEPAD_TYPE_PS3 || type == SDL_GAMEPAD_TYPE_PS4 || type == SDL_GAMEPAD_TYPE_PS5;
    static const char* const labels[] = { "", "A", "B", "X", "Y", "Cross", "Circle", "Square", "Triangle" };
    const char* word = NULL;
    if (e == PC_PAD_AXIS(SDL_GAMEPAD_AXIS_LEFT_TRIGGER))
        word = ps ? "L2" : "LT";
    else if (e == PC_PAD_AXIS(SDL_GAMEPAD_AXIS_RIGHT_TRIGGER))
        word = ps ? "R2" : "RT";
    else if (e == SDL_GAMEPAD_BUTTON_BACK)
        word = type == SDL_GAMEPAD_TYPE_PS5 ? "Create" : type == SDL_GAMEPAD_TYPE_PS4 ? "Share" : ps ? "Select" : "Back (View)";
    else if (e == SDL_GAMEPAD_BUTTON_START)
        word = ps ? "Options" : "Start (Menu)";
    else if (e == SDL_GAMEPAD_BUTTON_LEFT_SHOULDER)
        word = ps ? "L1" : "LB";
    else if (e == SDL_GAMEPAD_BUTTON_RIGHT_SHOULDER)
        word = ps ? "R1" : "RB";
    else if (e >= 0 && e < SDL_GAMEPAD_BUTTON_COUNT) {
        const int label = SDL_GetGamepadButtonLabel(pad, (SDL_GamepadButton)e);
        word = label > 0 && label < (int)(sizeof labels / sizeof *labels) ? labels[label] : SDL_GetGamepadStringForButton((SDL_GamepadButton)e);
    }
    if (word && *word)
        snprintf(out, (size_t)size, "%s", word);
}

static void log_pad(const char* what, SDL_Gamepad* gamepad)
"""))
sub('pc/src/savestate_notice.cpp', ("""extern "C" void pc_savestate_notice_draw(void)
{
""", """// Vagrant Story Enhanced: the title screen's two lines (enhanced.c pc_enh_title_hint), small, below the copyright.
extern "C" int pc_enh_title_hint(char* menu, char* leave, int size) __attribute__((weak));
static void title_hint_draw(void)
{
    static char line[2][160];
    if (!pc_enh_title_hint || !pc_enh_title_hint(line[0], line[1], sizeof line[0]) || pc_gl_view[2] <= 0 || pc_gl_view[3] <= 0)
        return;
    ensure_fonts(ui::theme());
    Frame f;
    f.dl = ImGui::GetForegroundDrawList();
    f.W = pc_view_logical_w(pc_view_n());
    f.k = std::fmin(pc_gl_view[2] / f.W, pc_gl_view[3] / 720.0f);
    f.ox = pc_gl_view[0] + (pc_gl_view[2] - f.W * f.k) * 0.5f, f.oy = (float)pc_gl_view[1];
    for (int i = 0; i < 2; ++i) {
        float x = (f.W - uidraw::measure(f, fonts.label, 22.0f, line[i])) * 0.5f, y = 646.0f + 29.0f * i;
        outline(2.2f, [&](float dx, float dy) { uidraw::text(f, fonts.label, 22.0f, x + dx, y + dy, 0xE0000000u, line[i], 0.0f); });
        uidraw::text(f, fonts.label, 22.0f, x, y, 0xFFC4D6E0u, line[i], 0.0f);
    }
}
extern "C" void pc_savestate_notice_draw(void)
{
    title_hint_draw();
"""))
# The opening film's song on the sound's own clock. The film handed its song over field by field with a lead of 33 ms: any stall of the game (Start: the
# title menu is made ready) ran it dry, and each time it did 33 ms of silence went in as a new lead, so the song that plays on over the menu broke up.
# With a sound device the next sectors now come whenever the sound needs them, as the ending's music does. While pictures run it may get half a second
# ahead of them at most; after them (skipped, or the last one shown) nothing holds it. Recordings by fields (tests) stay as they were.
sub('pc/src/xa_audio.c', ('static void play_sector(int asset, int index, const unsigned char* sector, const unsigned char atv[4], int ending)\n{', 'static int no_lead_in; /* Vagrant Story Enhanced: the sound asked for this sector (pc_movie_fill): no silence before it */\nstatic void play_sector(int asset, int index, const unsigned char* sector, const unsigned char atv[4], int ending)\n{'),
    ('    if (!ending)\n        prime_cd();', '    if (!ending && !no_lead_in)\n        prime_cd();'),
    ('    play_sector(asset, index, sector, atv, 0);\n}\n', '    play_sector(asset, index, sector, atv, 0);\n}\nvoid pc_xa_play_sector_now(int asset, int index, const unsigned char* sector, const unsigned char a[4])\n{\n    no_lead_in = 1;\n    play_sector(asset, index, sector, a, 0);\n    no_lead_in = 0;\n}\n'))
sub('pc/src/movie.c', ('    int held_sector, staged_sector, shown_sector;\n} m;', '    int held_sector, staged_sector, shown_sector;\n    int sounding, pictures_over; /* Vagrant Story Enhanced (pc_movie_fill): its sound has begun; no picture follows */\n} m;'),
    ('            pc_xa_play_sector(m.asset, m.audio_index, sector, atv);\n        }\n    }\n    pc_sound_unlock();\n}\n', '''            pc_xa_play_sector(m.asset, m.audio_index, sector, atv);
            m.sounding = 1;
        }
    }
    pc_sound_unlock();
}

/* Vagrant Story Enhanced: before each slice of the audio thread, under the sound lock: the song's next sectors once the CD input does not hold
 * the slice, whatever the game thread is doing. pc_movie_tick passes over what was played here. */
void pc_xa_play_sector_now(int asset, int index, const unsigned char* sector, const unsigned char atv[4]);
void pc_movie_fill(int frames)
{
    if (!m.active || !m.playing || !m.sounding)
        return;
    while (pc_spu_cd_pending() < frames && (m.pictures_over || m.audio_index < due() + SECTORS_A_SECOND / 2)) {
        unsigned char sector[SECTOR];
        if (!pc_asset_stream_sector(m.asset, m.audio_index, sector)) {
            pc_xa_close(m.asset);
            m.playing = 0;
            break;
        }
        if (sector[2] & 4) {
            unsigned char atv[4];
            pc_xa_attenuation_get(atv);
            pc_xa_play_sector_now(m.asset, m.audio_index, sector, atv);
        }
        ++m.audio_index;
    }
}
'''),
    ('            return PC_MOVIE_LIMIT;', '            return m.pictures_over = 1, PC_MOVIE_LIMIT;'), ('            return PC_MOVIE_SKIP;', '            return m.pictures_over = 1, PC_MOVIE_SKIP;'))
sub('pc/src/audio_libspu.c', ('void pc_audio_slice(short* out, int frames)\n{', 'extern void pc_movie_fill(int frames); /* movie.c */\nvoid pc_audio_slice(short* out, int frames)\n{'),
    ('    pc_xa_stream_fill(frames);\n', '    pc_xa_stream_fill(frames);\n    if (pc_audio_device_clocked())\n        pc_movie_fill(frames);\n'))
sub('pc/src/movie.c', ('void pc_movie_start(int asset)\n{\n', 'void pc_movie_start(int asset)\n{\n    pc_sound_lock(); /* Vagrant Story Enhanced: not in the middle of pc_movie_fill */\n'), ('    pc_xa_reset(asset);\n}', '    pc_xa_reset(asset);\n    pc_sound_unlock();\n}'),
    ('void pc_movie_stop(void)\n{\n', 'void pc_movie_stop(void)\n{\n    pc_sound_lock();\n'), ('    m.active = 0;\n    pc_spu_clear_cd();\n', '    m.active = 0;\n    pc_spu_clear_cd();\n    pc_sound_unlock();\n'))
# 28 Dec 2026: a saved session continued in a new process (the graphics device was lost: the game saves, starts again and goes on) or loaded into a running one
# lacks the length of the room's script section (event_scripts.cpp's own static): every script of the room was refused, and what should have started it (a foe's
# fall, a door's answer) started it again at every frame, for ever. The length only guards edited scripts; the next room load sets it again.
sub('pc/src/snapshot.c', ('extern void pc_window_resumed(unsigned vsync) __attribute__((weak));', 'extern void pc_event_door_section(unsigned len) __attribute__((weak)); /* Vagrant Story Enhanced: event_scripts.cpp */\nextern int pc_enh_states_loaded __attribute__((weak)); /* ... ui/loot_bridge.c */\nextern void pc_window_resumed(unsigned vsync) __attribute__((weak));'),
    ('    char* stack_image = apply(&p, path, 1, &stack_bytes);\n', '    char* stack_image = apply(&p, path, 1, &stack_bytes);\n    if (pc_event_door_section)\n        pc_event_door_section(0x8000); /* the offsets in the section are 15-bit */\n    if (&pc_enh_states_loaded)\n        ++pc_enh_states_loaded;\n'),
    ('    char* stack_image = apply(&pending, pending_path, 0, &stack_bytes);\n', '    char* stack_image = apply(&pending, pending_path, 0, &stack_bytes);\n    if (pc_event_door_section)\n        pc_event_door_section(0x8000);\n    if (&pc_enh_states_loaded)\n        ++pc_enh_states_loaded;\n'))
# A save state made in the chest (loot) window: the game's side of the session is in the state, the window itself is not. Without this the window stayed away and the game waited for it for ever (documentation/44).
sub('pc/src/ui/loot_bridge.c', ('int pc_ui_loot_frame(const pc_ui_input* in)\n{\n    pc_ui_request r;\n    if (!L.active)\n        return 1;\n    if (L.closing)\n        return close_step();\n', '''int pc_enh_states_loaded __attribute__((section(".data.rood_host"))); /* Vagrant Story Enhanced: counted by snapshot.c, not saved state */
int pc_ui_loot_frame(const pc_ui_input* in)
{
    static int seen __attribute__((section(".data.rood_host")));
    pc_ui_request r;
    if (!L.active)
        return 1;
    if (L.closing)
        return close_step();
    if (seen != pc_enh_states_loaded) { /* a save state was loaded: the window shows this session's list afresh (what was taken is taken, in the state) */
        seen = pc_enh_states_loaded;
        bag_close();
        vs_main_bzero(&snap, sizeof snap);
        pc_ui_loot_open();
        fill_texts();
        L.dirty = 1;
        L.focus = -2;
        fill();
        fill();
    }
'''))
sub('pc/src/ui/menu_bridge.c', ('    /* the game left a direct session\'s menu */\n', '    if (!direct.menu && pc_ui_loot_visible()) /* Vagrant Story Enhanced: a save state without this session was loaded while the window showed */\n        pc_ui_loot_close();\n    /* the game left a direct session\'s menu */\n'))
# the storage container's question ("Check the container?"): the same, put back as pc_ui_container_frame puts back the lists
sub('pc/src/ui/container_bridge.c', ('    if (!*m7->framed)\n        return;\n    m->stamp = now();\n', '    if (!*m7->framed)\n        return;\n    if (!m->latched) { /* Vagrant Story Enhanced: a save state brought the run back, not the host model */\n        m->latched = 1;\n        m->run = F.run;\n        m->dir = -1;\n        m->phase = PC_UI_CTR_PH_BUSY;\n        m->hide_saved = F.hide_saved;\n    }\n    m->stamp = now();\n'))

# ---- the balloon over a foe (30 December 2026, documentation/45): its signs (one to three dots, then "!" just before he acts) were missing whenever the balloon moved between two game frames. The element that is drawn at the
# display's rate took the game's own pieces in the order of the list; the game adds each at the head of its slot, so the last one added, the balloon, is drawn first and gives the signs their texture page
sub('pc/src/hud/hud_bridge.c', ('''/* An element of cells that moves as one: lifted by (dx, dy) between the frames. */
''', '''static int hud_cells_reversed HUD_HOST; /* Vagrant Story Enhanced: the game's own pieces of one slot: the last added is drawn first */
/* An element of cells that moves as one: lifted by (dx, dy) between the frames. */
'''), ('''    if (!hud_cells(first, &end, stop, &ui.hud))
        return 0;
    for (int i = 0; i < ui.hud.count; ++i)
        ui.hud.lift[i][0] = dx, ui.hud.lift[i][1] = dy;
    return hud_publish(&ui, key, first, end, ramp);
''', '''    if (!hud_cells(first, &end, stop, &ui.hud))
        return 0;
    for (int i = 0, j = ui.hud.count - 1; hud_cells_reversed && i < j; ++i, --j) {
        const pc_ui_cell cell = ui.hud.cell[i];
        const unsigned char word = ui.hud.word[i], item = ui.hud.item[i];
        ui.hud.cell[i] = ui.hud.cell[j], ui.hud.word[i] = ui.hud.word[j], ui.hud.item[i] = ui.hud.item[j];
        ui.hud.cell[j] = cell, ui.hud.word[j] = word, ui.hud.item[j] = item;
    }
    for (int i = 0; i < ui.hud.count; ++i)
        ui.hud.lift[i][0] = dx, ui.hud.lift[i][1] = dy;
    return hud_publish(&ui, key, first, end, ramp);
'''), ('''    classic_finish(PC_HUD_EMOTE, &f, first, end, &slot, 1, 0);
''', '''    const int by_plugin = classic_finish(PC_HUD_EMOTE, &f, first, end, &slot, 1, 0) == 2;
'''), ('''    if (emote->draw == 1)
        publish_hud_moved(PC_HUD_EMOTE,''', '''    hud_cells_reversed = !by_plugin, hud_cells_mode = by_plugin ? 0 : 0x17; /* (the balloon's page, which it leaves set) */
    if (emote->draw == 1)
        publish_hud_moved(PC_HUD_EMOTE,'''), ('''(float)(was[1] - emote->y), 0, 0);
''', '''(float)(was[1] - emote->y), 0, 0);
    hud_cells_reversed = 0, hud_cells_mode = 0;
'''))

# ==== the settings in the layout all projects share, and Reduced flashing (29 December 2026; WSL-DIRECTOR/STANDARDS.md "A shared options UI": layout only, our own code)
# ---- Reduced flashing: the last stage of the picture (where the brightness setting works) lets no large part of it brighten quickly: flash_level.frag, flash_apply.frag. Off unless the player turns it on
for f in ('flash_level.frag', 'flash_apply.frag'): shutil.copy(H / f, R / 'pc/shaders/vulkan' / f)
sub('pc/src/vk_present.c', ('    if (pc_ph()->present_brightness == 50 || state < 0 || view_w <= 0 || view_h <= 0)\n        return 0;\n', '    if ((pc_ph()->present_brightness == 50 && !flash_on()) || state < 0 || view_w <= 0 || view_h <= 0)\n        return 0;\n'),
    ('static int brightness_on(int view_w, int view_h)\n{\n    static int state; /* 0 not yet, 1 ready, -1 failed */\n', '''/* Vagrant Story Enhanced: Reduced flashing (setting enh_reduced_flash). Two small pictures, the last frame's levels and this one's: 8 x 5 regions, their colours above, their caps below. */
extern int pc_enh_reduced_flash __attribute__((weak)); /* enhanced.c */
enum { FLASH_W = 8, FLASH_H = 10 };
static vk_image flash_levels[2];
static VkPipelineLayout flash_layout;
static VkPipeline flash_level_pipeline, flash_apply_pipeline;
static int flash_state, flash_now, flash_fresh = 1; /* state: 0 not made yet, 1 ready, -1 failed; now: the levels written last */
static unsigned flash_vsync;
static int flash_on(void)
{
    if (!&pc_enh_reduced_flash || !pc_enh_reduced_flash || flash_state < 0) {
        flash_fresh = 1;
        return 0;
    }
    if (!flash_state) {
        VkShaderModule vs = VK_SHADER(fullscreen_vert), level = VK_SHADER(flash_level_frag), apply = VK_SHADER(flash_apply_frag);
        flash_layout = make_layout(triple_set, 16);
        if (vs && level && apply && flash_layout) {
            flash_level_pipeline = fullscreen(vs, level, flash_layout, VIEW_FORMAT);
            flash_apply_pipeline = fullscreen(vs, apply, flash_layout, WINDOW_FORMAT);
        }
        VkShaderModule modules[3] = { vs, level, apply };
        for (int i = 0; i < 3; i++)
            if (modules[i])
                vkDestroyShaderModule(vk.device, modules[i], NULL);
        flash_state = flash_level_pipeline && flash_apply_pipeline ? 1 : -1;
        for (int i = 0; i < 2 && flash_state > 0; i++)
            if (!vk_image_create(&flash_levels[i], FLASH_W, FLASH_H, VIEW_FORMAT, VK_IMAGE_USAGE_COLOR_ATTACHMENT_BIT | VK_IMAGE_USAGE_SAMPLED_BIT))
                flash_state = -1;
        if (flash_state < 0) {
            fprintf(stderr, "[vk] Reduced flashing unavailable (its pipelines did not build)\\n");
            return 0;
        }
    }
    return 1;
}
static void flash_pass(VkPipeline pipeline, VkImageView levels, const void* push)
{
    VkCommandBuffer cmd = vk_cmd();
    vkCmdBindPipeline(cmd, VK_PIPELINE_BIND_POINT_GRAPHICS, pipeline);
    vk_descriptors d = { 0 };
    vk_descriptors_image(&d, 0, brightness_input.image.view, vk.nearest);
    vk_descriptors_image(&d, 1, levels, vk.nearest);
    vk_descriptors_image(&d, 2, levels, vk.nearest);
    vk_descriptors_push(&d, VK_PIPELINE_BIND_POINT_GRAPHICS, flash_layout);
    vkCmdPushConstants(cmd, flash_layout, VK_SHADER_STAGE_VERTEX_BIT | VK_SHADER_STAGE_FRAGMENT_BIT, 0, 16, push);
    vkCmdDraw(cmd, 3, 1, 0, 0);
}
/* brightness_input into the window's view, no large part of it brighter than it may be this soon (instead of brightness_draw) */
/* A cut of the camera just happened: the new picture may appear at once, once a second at most (pictures that alternate faster are a flicker). */
static int flash_cut(unsigned now)
{
    extern unsigned pc_enh_picture_cut; /* gpu_hw.c */
    static unsigned used;
    if (now - pc_enh_picture_cut >= 12 || (pc_enh_picture_cut != used && pc_enh_picture_cut - used < 60))
        return 0;
    used = pc_enh_picture_cut;
    return 1;
}
static void flash_draw(int view_x, int view_y, int view_w, int view_h)
{
    unsigned now = pc_ph_vsync();
    int frames = (int)(now - flash_vsync); /* (a state loaded: back in time) */
    flash_vsync = now;
    struct {
        int size[2];
        float dt, fresh;
    } level = { { view_w, view_h }, (frames < 0 ? 0 : frames > 6 ? 6 : frames) / 60.0f, flash_fresh ? 1.0f : flash_cut(now) ? 0.5f : 0.0f };
    vk_section("flash");
    begin_single(&flash_levels[!flash_now], 0, 0, FLASH_W, FLASH_H);
    flash_pass(flash_level_pipeline, flash_levels[flash_now].view, &level);
    flash_now = !flash_now, flash_fresh = 0;
    begin_single(&window_image, view_x, view_y, view_w, view_h);
    struct {
        int origin[2];
        float factor, on;
    } push = { { view_x, view_y }, powf(2.5f, (pc_ph()->present_brightness - 50) / 50.0f), pc_ph()->present_brightness != 50 };
    flash_pass(flash_apply_pipeline, flash_levels[flash_now].view, &push);
}
static int brightness_on(int view_w, int view_h)
{
    static int state; /* 0 not yet, 1 ready, -1 failed */
'''),
    ('            brightness_draw(view_x, view_y, view_w, view_h);\n', '            (flash_on() ? flash_draw : brightness_draw)(view_x, view_y, view_w, view_h);\n'))
# ---- its setting, and the pages. Their ids stay (plugins and saved settings know them); titles, order and three rows change:
# Look, Picture (was Display), Widescreen, Graphics, Accessibility, Interface, Volume (was Audio), Controls, Bindings, Game options (was Gameplay), Enhanced balance, Enhanced help
# (a new picture, not a flash: the camera jumped, or the room's picture begins or ends; noted where the smooth motion finds the jump)
sub('pc/src/gpu_hw.c', ('    matching = matching && turn < 0.2f && move < 0.04f * size + 64.0f * 64.0f;\n', '''    matching = matching && turn < 0.2f && move < 0.04f * size + 64.0f * 64.0f;
    static unsigned judged;
    if (judged != arrival[newest] && !matching && (a->valid || b->valid))
        pc_enh_picture_cut = PH_VSYNC();
    judged = arrival[newest];
'''), ('unsigned pc_hw_history_cut;\n', 'unsigned pc_hw_history_cut;\nunsigned pc_enh_picture_cut; /* the vsync of the last cut (Reduced flashing, vk_present.c) */\n'))
sub('pc/src/project_settings.cpp', ('    I("enh_fine_scale", pc_enh_fine_scale),\n', '    I("enh_fine_scale", pc_enh_fine_scale),\n    I("enh_reduced_flash", pc_enh_reduced_flash),\n    I("enh_god", pc_enh_god),\n'), ('int pc_qol_skip_charging, pc_qol_skip_charging_who;\n', 'extern int pc_enh_reduced_flash, pc_enh_god; /* enhanced.c */\nint pc_qol_skip_charging, pc_qol_skip_charging_who;\n'))
W_HELP, A_HELP = "The shape of the picture, and how it fills the screen.", "Less flashing, larger text, God mode."
P_HELP, V_HELP = "Smooth motion, the window, full screen and brightness.", "How loud the game is, stereo or mono."
FLASH = '''    // Accessibility (Vagrant Story Enhanced)
    std::vector<Row>& ac = homes[HOME_ACCESS];
    ac.push_back(toggle("enh_reduced_flash", "Reduced flashing",
        "Lightning, spells and films light up slowly and stay darker, instead of flashing. It helps against flashes, but is no medical protection.", &pc_enh_reduced_flash)
                     .grey([](const Row&) -> const char* { return &pc_vk_active && pc_vk_active ? nullptr : "Needs the Vulkan renderer"; }));
'''
GOD = '''    ac.push_back(toggle("enh_god", "God mode (testing)",
        "For quick test runs: Ashley loses no HP and cannot die, and a fall puts him back at the door. Status effects, wear and RISK stay. Off: the normal game.", &pc_enh_god));
'''
sub('pc/src/ui/ui_settings.cpp', ('extern int pc_qol_skip_charging, pc_qol_skip_charging_who;', 'extern int pc_enh_reduced_flash, pc_enh_god; /* enhanced.c */\nextern int pc_qol_skip_charging, pc_qol_skip_charging_who;'),
    ('HOME_ENHANCED, HOME_ENHANCED_HELP, HOMES };', 'HOME_ENHANCED, HOME_ENHANCED_HELP, HOME_WIDESCREEN, HOME_ACCESS, HOMES };'),
    ('"rood.options/enhanced", "rood.options/enhanced_help"};', '"rood.options/enhanced", "rood.options/enhanced_help", "rood.options/widescreen", "rood.options/accessibility"};'),
    ('{"Graphics", "Display", "Audio", "Interface",', '{"Graphics", "Picture", "Volume", "Interface",'), ('    "Gameplay", "Hole around Ashley",', '    "Game options", "Hole around Ashley",'), ('"Enhanced balance", "Enhanced help"};', '"Enhanced balance", "Enhanced help", "Widescreen", "Accessibility"};'),
    ('    d.push_back(choice("view_aspect",', '    std::vector<Row>& ws = homes[HOME_WIDESCREEN];\n    ws.push_back(choice("view_aspect",'), ('    d.push_back(choice("aspect",', '    ws.push_back(choice("aspect",'),
    ('    u.push_back(fslider("ui_text_min",', FLASH + GOD + '    ac.push_back(fslider("ui_text_min",'),
    ('Its look is set on Gameplay > See-through circle.', 'Its look is set on Game options > See-through circle.'), ('"Needs Gameplay > Save states on"', '"Needs Game options > Save states on"'),
    *((f'    eh.push_back(toggle("enh_{k}",', f'    g.push_back(toggle("enh_{k}",') for k in ('soft_light', 'small_light', 'fine_scale')))
import re
def pages(rel, start, end, edits, new, wanted):
    """reorders the entries `  { id = "x"` / `    {"rood.options/x"` between two marks; one entry of ours is added"""
    p = R / rel; t = p.read_text(encoding='utf-8'); a = t.index(start) + len(start); b = t.index(end, a); body = t[a:b]
    head = '  { id = "' if rel.endswith('.lua') else '    {"rood.options/'
    parts = [head + x for x in body.split(head)[1:]]; assert body == ''.join(parts), rel
    parts = {x[len(head):].split('"')[0]: x for x in parts + new}
    for k, x, y in edits: assert parts[k].count(x) == 1, (rel, k, x); parts[k] = parts[k].replace(x, y)
    assert sorted(parts) == sorted(wanted), (rel, sorted(parts))
    p.write_text(t[:a] + ''.join(parts[k] for k in wanted) + t[b:], encoding='utf-8', newline='\n')
ORDER = ['display', 'widescreen', 'graphics', 'accessibility', 'interface', 'audio', 'controls', 'bindings', 'gameplay', 'walls_cut', 'walls_fade', 'see_player', 'walls_circle', 'enhanced', 'enhanced_help']
pages('pc/plugins/rood.options/main.lua', 'M.pages = {\n', '}\n\n-- The look of the pages',
    [('display', 'title = "Display", help = "Widescreen, scaling, the window and brightness."', f'title = "Picture", help = "{P_HELP}"'), ('display', '"view_aspect", "aspect", ', ''), ('audio', 'title = "Audio", help = "Volume and the game\'s sound output."', f'title = "Volume", help = "{V_HELP}"'),
     ('gameplay', 'title = "Gameplay"', 'title = "Game options"'), ('interface', ' "ui_text_min",', ''), ('enhanced_help', ', "enh_soft_light", "enh_small_light", "enh_fine_scale"', ''), ('graphics', '      "occlusion_tint_enemy",\n', '      "occlusion_tint_enemy",\n      "enh_soft_light", "enh_small_light", "enh_fine_scale",\n')],
    [f'  {{ id = "widescreen", title = "Widescreen", help = "{W_HELP}",\n    rows = {{ "view_aspect", "aspect" }} }},\n', f'  {{ id = "accessibility", title = "Accessibility", help = "{A_HELP}",\n    rows = {{ "enh_reduced_flash", "ui_text_min", "enh_god" }} }},\n'], ORDER)
pages('pc/src/ui/option_pages.cpp', 'const FallbackPage FALLBACK[] = {\n', '};\n\nvoid define_fallback()',
    [('display', '"Display", "Widescreen, scaling, the window and brightness."', f'"Picture", "{P_HELP}"'), ('audio', '"Audio", "Volume and the game\'s sound output."', f'"Volume", "{V_HELP}"'), ('gameplay', '"Gameplay"', '"Game options"')],
    [f'    {{"rood.options/widescreen", "Widescreen", "{W_HELP}", nullptr}},\n', f'    {{"rood.options/accessibility", "Accessibility", "{A_HELP}", nullptr}},\n'], ORDER)
# ---- the base's own checks of the pages know the new layout
p = R / 'pc/tests/option_pages_probe.cpp'; t = p.read_text(encoding='utf-8')
top = 'rood.options/gameplay,rood.options/enhanced,rood.options/enhanced_help,rood.options/display,rood.options/graphics,rood.options/audio,"\n                             "rood.options/interface,rood.options/controls'
assert t.count(top) == 2; new_top = ','.join('rood.options/' + k for k in ORDER if k not in ('bindings', 'walls_cut', 'walls_fade', 'see_player', 'walls_circle'))
t = t.replace(top, new_top).replace('pc_option_pages_count() == 13', 'pc_option_pages_count() == 15').replace('pc_option_pages_count() == 14', 'pc_option_pages_count() == 16').replace('pc_option_pages_info(13, &p)', 'pc_option_pages_info(15, &p)').replace('catalog_homes() == 13', 'catalog_homes() == 15').replace('catalog_home(13, &title)', 'catalog_home(15, &title)')
t = t.replace('same(r.id, "view_aspect") && same(r.home, "rood.options/display")', 'same(r.id, "view_aspect") && same(r.home, "rood.options/widescreen")').replace('same(r.row.label, "Aspect ratio") && same(r.row.home, "rood.options/display")', 'same(r.row.label, "Aspect ratio") && same(r.row.home, "rood.options/widescreen")')
t = t.replace('    int display = pc_option_pages_index("rood.options/display");\n', '    int display = pc_option_pages_index("rood.options/widescreen");\n'); p.write_text(t, encoding='utf-8', newline='\n')
p = R / 'pc/tests/ui_settings_probe.cpp'; t = p.read_text(encoding='utf-8')
a = t.index('    const char* titles[] = {"Gameplay",'); b = t.index('};', a); t = t[:a] + '    const char* titles[] = {"Picture", "Widescreen", "Graphics", "Accessibility", "Interface", "Volume", "Controls", "Bindings", "Game options", "Cut whole walls",\n        "Fade whole walls", "Hole around Ashley", "See-through circle", "Enhanced balance", "Enhanced help"' + t[b:]
t = re.sub(r'(pages\(\) == |p < |page_title\(|pc_ui_settings_rows\()13\b', lambda m: m[1] + '15', t); t = re.sub(r'\bD, (find\(D, )?"(view_)?aspect"', lambda m: m[0].replace('D, ', 'WS, '), t)
t = t.replace('"{\\"page\\":\\"display\\",\\"title\\":\\"Display\\""', '"{\\"page\\":\\"display\\",\\"title\\":\\"Picture\\""').replace('#ifdef UI_SETTINGS_PROBE_HOOKS\nconst bool game', '#define WS pc_ui_settings_page_index("rood.options/widescreen")\n#ifdef UI_SETTINGS_PROBE_HOOKS\nconst bool game', 1)
p.write_text(t, encoding='utf-8', newline='\n')
sub('pc/tests/ui_settings_stubs.cpp', ('int pc_qol_confirm_cross, pc_qol_field_cross_attack, pc_shortcut_menu;\n', 'int pc_qol_confirm_cross, pc_qol_field_cross_attack, pc_shortcut_menu;\nint pc_enh_reduced_flash, pc_enh_god, pc_enh_menu_art = 1;\n'))
sub('pc/tests/ui_settings_probe.cpp', ('pc_ui_settings_rows(G) == 22)', 'pc_ui_settings_rows(G) == 25)'), ('pc_ui_settings_rows(D) == 13)', 'pc_ui_settings_rows(D) == 11)'), ('pc_ui_settings_rows(D) == 12)', 'pc_ui_settings_rows(D) == 10)'),
    ('find(I, "ui_container_split") == 1 && find(I, "list_page_step") == 2 && find(I, "ui_scale") == 4\n        && find(I, "ui_text_min") == 5)', 'find(I, "ui_container_split") == 2 && find(I, "list_page_step") == 3 && find(I, "ui_scale") == 5\n        && find(I, "ui_text_min") < 0 && pc_ui_settings_rows(pc_ui_settings_page_index("accessibility")) == 3\n        && value(pc_ui_settings_page_index("accessibility"), "enh_reduced_flash") == "Off"\n        && value(pc_ui_settings_page_index("accessibility"), "enh_god") == "Off")'),
    ('find(D, "present_rate") == 4)', 'find(D, "present_rate") == 2)'), ('fp == D && fr == 4)', 'fp == D && fr == 2)'), ('pc_ui_settings_pages() == 14)', 'pc_ui_settings_pages() == 16)'), ('t == 13 && ', 't == 15 && '), ('!std::strcmp(r.value, "Display")', '!std::strcmp(r.value, "Picture")'),
    ('    CHECK(std::strstr(buf, "\\"id\\":\\"view_aspect\\",', '    char wide[4096];\n    pc_ui_settings_json(WS, wide, sizeof wide);\n    CHECK(std::strstr(wide, "\\"id\\":\\"view_aspect\\",'))

# ---- The settings in the standard rows all our projects share: Picture, Widescreen, Accessibility, Volume, Controls, Game options, Save states, Reset game, Resume, Quit game. The other pages stand inside
# them: Look, Graphics, Interface in Picture; Bindings in Controls; Enhanced balance, Enhanced help, Plugins and the walls' pages in Game options. Page ids and setting keys stay.
S_HELP = "Save and load the whole game at any moment, in ten slots."
G_HELP = "God mode, our changes, quality-of-life options and the game's own."
ORDER = ['display', 'graphics', 'interface', 'widescreen', 'accessibility', 'audio', 'controls', 'bindings', 'gameplay', 'enhanced', 'enhanced_help', 'walls_cut', 'walls_fade', 'see_player', 'walls_circle', 'savestates']
A_NEW = "Less flashing, larger text."
pages('pc/plugins/rood.options/main.lua', 'M.pages = {\n', '}\n\n-- The look of the pages',
    [('display', """      "filter", "interpolate", "present_rate", "present_pacing", "window_mode", "display", "fullscreen_mode",
      "vsync", "remember_window", "brightness", "renderer",
""", """      "window_mode", "display", "fullscreen_mode", "remember_window", "vsync",
      { page = "enhanced.look/look" }, { page = "graphics" }, { page = "interface" },
      "brightness", "filter", "interpolate", "present_rate", "present_pacing", "renderer",
"""),
     ('graphics', '    rows = {\n', '    parent = "display",\n    rows = {\n'), ('interface', '    rows = {\n', '    parent = "display",\n    rows = {\n'),
     ('enhanced', '    rows = {\n', '    parent = "gameplay",\n    rows = {\n'), ('enhanced_help', '    rows = {\n', '    parent = "gameplay",\n    rows = {\n'),
     ('accessibility', A_HELP, A_NEW), ('accessibility', ', "enh_god"', ''),
     ('controls', '    rows = {\n', '    rows = {\n      { page = "bindings" }, "analog_dead_zone", "enh_menu_ok",\n'), ('controls', '"analog_move", "analog_dead_zone", ', '"analog_move", '), ('controls', '      -- the classic screen reaches Bindings from here; the modern list shows it as an entry\n      { page = "bindings", where = "classic" },\n', ''),
     ('gameplay', 'help = "Quality-of-life options and the game\'s own options."', f'help = "{G_HELP}"'),
     ('gameplay', '    rows = {\n', '    rows = {\n      "enh_god", { page = "enhanced" }, { page = "enhanced_help" }, { page = "plugins" },\n'), ('gameplay', '      "save_states",\n', '      "enh_start_screen",\n'),
     *(('gameplay', f'{{ page = "{k}", where = "classic" }}', f'{{ page = "{k}" }}') for k in ('walls_cut', 'walls_fade', 'see_player', 'walls_circle'))],
    [f'  {{ id = "savestates", title = "Save states", help = "{S_HELP}",\n    rows = {{ "state_slot", "state_what", "state_save", "state_load", "save_states" }} }},\n'], ORDER)
sub('pc/plugins/rood.options/main.lua', ('return { id = "plugins", title = "Plugins",', 'return { id = "plugins", parent = "gameplay", title = "Plugins",'))
sub('pc/plugins/enhanced.look/main.lua', ('group = "system", before = "rood.options/display",', 'parent = "rood.options/display", before = "rood.options/graphics",'))
pages('pc/src/ui/option_pages.cpp', 'const FallbackPage FALLBACK[] = {\n', '};\n\nvoid define_fallback()',
    [(k, ', nullptr}', ', "rood.options/display"}') for k in ('graphics', 'interface')] + [(k, ', nullptr}', ', "rood.options/gameplay"}') for k in ('enhanced', 'enhanced_help')]
    + [('accessibility', A_HELP, A_NEW), ('gameplay', "Quality-of-life options and the game's own options.", G_HELP)],
    [f'    {{"rood.options/savestates", "Save states", "{S_HELP}", nullptr}},\n'], ORDER)
sub('pc/src/ui/option_pages.cpp', ("""                // the classic Option screen reaches each Walls choice's page from Gameplay, after the Cutaway angle
                if (!std::strcmp(r.id, "gameplay_walls_angle"))
                    for (const char* page : {"rood.options/walls_cut", "rood.options/walls_fade", "rood.options/see_player",
                             "rood.options/walls_circle"})
                        rows.push_back({PC_OPT_LINK, page, nullptr, nullptr, PC_UI_WHERE_CLASSIC, 0});
""", ''), ("""        // The classic Option screen reaches Bindings from Controls; the modern
        // System list shows it as an entry of its own.
        if (!std::strcmp(f.id, "rood.options/controls"))
            rows.push_back({PC_OPT_LINK, "rood.options/bindings", nullptr, nullptr, PC_UI_WHERE_CLASSIC, 0});
""", ''), ("""        std::vector<pc_option_row_def> rows;
        for (int i = 0, n = pc_ui_settings_catalog_count(); i < n; i++) {
""", """        std::vector<pc_option_row_def> rows;
        for (const FallbackPage& inside : FALLBACK) // the pages inside it first
            if (inside.parent && !std::strcmp(inside.parent, f.id))
                rows.push_back({PC_OPT_LINK, inside.id, nullptr, nullptr, 0, 0});
        for (int i = 0, n = pc_ui_settings_catalog_count(); i < n; i++) {
"""))
# words: the ones of the shared menu; nothing of the base's plans is shown
sub('pc/src/ui/ui_settings.cpp', ('const char* const COMING = "Coming in this phase";', 'const char* const COMING = "Not available here";'), ('choice("window_mode", "Window", "Windowed,', 'choice("window_mode", "Display", "A window,'), ('base("display", "Display", "The screen the window', 'base("display", "Screen", "The screen the window'),
    ('base("vsync", "Vertical sync",', 'base("vsync", "VSync",'), ('fslider("camera_stick_deadzone", "Dead zone",', 'fslider("camera_stick_deadzone", "Camera dead zone",'), ('islider("analog_dead_zone", "Analog dead zone",', 'islider("analog_dead_zone", "Stick dead zone",'),
    ('"No text in the modern menus smaller than this share of the picture\'s height (0: as designed).",\n        &pc_ui_text_min, 0, 3, 0.1f, "%.1f%%")\n                    .nopeek()); // the menus\' text\n', '"No text in the game\'s menus smaller than this share of the picture\'s height. Off: as designed.",\n        &pc_ui_text_min, 0, 3, 0.1f, "%.1f%%")\n                    .nopeek()); // the menus\' text\n    ac.back().zero = "Off";\n'),
    ('"Lightning, spells and films light up slowly and stay darker, instead of flashing. It helps against flashes, but is no medical protection."', '"Lightning, spells and films light up slowly instead of flashing. A help, not a medical protection."'),
    ('{"south", "South"}, {"east", "East"}, {"west", "West"}, {"north", "North"}, {"back", "Back"},', '{"south", "A/Cross"}, {"east", "B/Circle"}, {"west", "X/Square"}, {"north", "Y/Triangle"}, {"back", "Select/Back"},'),
    ('{"leftshoulder", "Left shoulder"}, {"rightshoulder", "Right shoulder"},', '{"leftshoulder", "L1/LB"}, {"rightshoulder", "R1/RB"},'), ('{"start", "Start"}, {"leftstick", "Left stick"}, {"rightstick", "Right stick"},', '{"start", "Start/Options"}, {"leftstick", "L3"}, {"rightstick", "R3"},'),
    ('{"lefttrigger", "Left trigger"}, {"righttrigger", "Right trigger"},', '{"lefttrigger", "L2/LT"}, {"righttrigger", "R2/RT"},'))
sub('pc/src/ui/ui_settings.cpp', ('    std::vector<Row>& b = homes[HOME_BINDINGS];\n', '''    for (const char* first : {"enh_menu_ok", "analog_dead_zone"}) // the shared menu's rows of Controls stand first
        for (size_t i = 1; i < c.size(); ++i)
            if (!std::strcmp(c[i].id, first))
                std::rotate(c.begin(), c.begin() + (long)i, c.begin() + (long)i + 1);
    std::vector<Row>& b = homes[HOME_BINDINGS];
'''))
# the rows of Save states; God mode moves to Game options
SAVES = '''    {
        Row r = base("enh_start_screen", "Start screen", "The screen with Play before the title, at every start. Without a disc it comes in any case.", PC_UI_SET_TOGGLE);
        r.names = OFF_ON, r.count = 2, r.saved = false, r.no_preview = true;
        r.get = [](const Row&) { return pc_enh_start_skip ? !pc_enh_start_skip(-1) : 1; };
        r.set = [](const Row&, int i) { if (pc_enh_start_skip) pc_enh_start_skip(!i); };
        p.push_back(r);
    }
    // Save states (Vagrant Story Enhanced; savestate_slots.c). Save and load close the panel first.
    std::vector<Row>& sv = homes[HOME_SAVES];
    static const char* const slots[] = {"1", "2", "3", "4", "5", "6", "7", "8", "9", "10"};
    static const Why no_states = [](const Row&) -> const char* {
        return pc_savestate_menu && pc_snapshot_available && pc_snapshot_available() ? nullptr : "Not available here";
    };
    Row at = choice("state_slot", "Slot", "The slot that Save and Load use.", nullptr, slots, 10);
    at.get = [](const Row&) { return pc_savestate_slot_get ? pc_savestate_slot_get() : 0; };
    at.set = [](const Row&, int i) { if (pc_savestate_slot_set) pc_savestate_slot_set(i); };
    at.saved = false;
    sv.push_back(at.grey(no_states).nopeek());
    Row what = base("state_what", "In this slot", "A state loads only in the build that made it. Your memory card saves are separate and stay.", PC_UI_SET_INFO);
    what.info = [](const Row&, char* out, int size) { if (pc_savestate_slot_text) pc_savestate_slot_text(out, size); else *out = 0; };
    sv.push_back(what);
    sv.push_back(action("state_save", "Save now", "Saves the whole game to this slot. What was in it is replaced.",
        [](const Row&) { if (pc_savestate_menu) pc_savestate_menu(1), pc_enh_menu_resume = 1; }).grey(no_states));
    sv.push_back(action("state_load", "Load now", "Goes back to the moment in this slot. What you did since is lost.",
        [](const Row&) { if (pc_savestate_menu) pc_savestate_menu(2), pc_enh_menu_resume = 1; }).grey([](const Row& r) -> const char* {
            const char* no = no_states(r);
            return no ? no : pc_savestate_slot_usable && !pc_savestate_slot_usable() ? "Nothing to load in this slot" : nullptr;
        }));
    sv.push_back(toggle("save_states", "Shortcuts",
        "Save and load without the menu: F5 saves, F9 loads, F6 and F7 choose the slot. Other keys and buttons: Controls > Bindings.", &pc_save_states).nopeek());
'''
p = R / 'pc/src/ui/ui_settings.cpp'; t = p.read_text(encoding='utf-8'); assert t.count(GOD) == 1; t = t.replace(GOD, ''); p.write_text(t, encoding='utf-8', newline='\n')
sub('pc/src/ui/ui_settings.cpp', ('extern int pc_enh_reduced_flash, pc_enh_god; /* enhanced.c */\n', '''extern int pc_enh_reduced_flash, pc_enh_god, pc_enh_menu_ok; /* enhanced.c */
extern int pc_enh_start_skip(int) __attribute__((weak)); /* enh_disc.c */
extern int pc_snapshot_available(void) __attribute__((weak));
extern int pc_savestate_slot_get(void) __attribute__((weak)), pc_savestate_slot_usable(void) __attribute__((weak));
extern void pc_savestate_slot_set(int) __attribute__((weak)), pc_savestate_slot_text(char*, int) __attribute__((weak)), pc_savestate_menu(int) __attribute__((weak)); /* savestate_slots.c */
int pc_enh_menu_resume; /* a row asks for the panel to close (enh_panel.c) */
'''),
    ('HOME_WIDESCREEN, HOME_ACCESS, HOMES };', 'HOME_WIDESCREEN, HOME_ACCESS, HOME_SAVES, HOMES };'), ('"rood.options/widescreen", "rood.options/accessibility"};', '"rood.options/widescreen", "rood.options/accessibility", "rood.options/savestates"};'),
    ('"Enhanced balance", "Enhanced help", "Widescreen", "Accessibility"};', '"Enhanced balance", "Enhanced help", "Widescreen", "Accessibility", "Save states"};'),
    ('    c.push_back(toggle("qol_confirm_cross", "Cross confirms",\n        "Menus and dialogues confirm with Cross and cancel with Circle. Field actions keep their buttons.",', '''    {
        static const char* const accepts[] = {"A/Cross", "B/Circle"};
        c.push_back(choice("enh_menu_ok", "Menu accepts", "The button that accepts in these settings and on the disc screen; the other one goes back. The game's own menus: see Cross confirms.", &pc_enh_menu_ok, accepts, 2).nopeek());
    }
    c.push_back(toggle("qol_confirm_cross", "Cross confirms",
        "The game's own menus and dialogues confirm with Cross and cancel with Circle. Field actions keep their buttons.",'''),
    ('    std::vector<Row>& p = homes[HOME_GAMEPLAY];\n', '    std::vector<Row>& p = homes[HOME_GAMEPLAY];\n' + GOD.replace('    ac.push_back', '    p.push_back')),
    ('''    p.push_back(toggle("save_states", "Save states",
        "Save and load the whole game at any moment, as an emulator does (keys in Bindings: F5 saves, F9 loads, "
        "F6 and F7 choose the slot). Separate from your memory card saves; a state loads only in the version of "
        "the game that made it.",
        &pc_save_states));
''', SAVES), ('"Needs Game options > Save states on"', '"Needs Save states > Shortcuts on"'))
sub('pc/src/savestate_slots.c', ('/* dev_rpc.c\'s poll, inside pc_tick at the vsync boundary. */\nvoid pc_savestate_poll(void)\n{\n', '''/* Vagrant Story Enhanced: the settings panel's page Save states. Its save and load wait until the panel is gone and the game has run on for a moment. */
extern int pc_enh_panel_is_open(void); /* enh_panel.c */
static int menu_request, menu_gone;
static char slot_about[40];
static int slot_state; /* 0 empty, 1 loads here, 2 another build */
static double slot_looked = -1;
static void slot_look(void)
{
    char path[64], why[160];
    struct stat st;
    if (slot_looked >= 0 && now_seconds() - slot_looked < 1)
        return;
    slot_looked = now_seconds();
    slot_path(path, sizeof path);
    slot_state = stat(path, &st) ? 0 : pc_snapshot_check(path, why, (int)sizeof why) ? 1 : 2;
    snprintf(slot_about, sizeof slot_about, "%s", slot_state ? "Made by another build" : "Empty");
    if (slot_state == 1) {
        time_t t = st.st_mtime;
        struct tm* tm = localtime(&t);
        if (!tm || !strftime(slot_about, sizeof slot_about, "%Y-%m-%d %H:%M", tm))
            snprintf(slot_about, sizeof slot_about, "A saved state");
    }
}
int pc_savestate_slot_get(void) { return slot - 1; }
void pc_savestate_slot_set(int i) { slot = i < 0 ? 1 : i >= SLOTS ? SLOTS : i + 1, slot_looked = -1; }
int pc_savestate_slot_usable(void) { return slot_look(), slot_state == 1; }
void pc_savestate_slot_text(char* out, int size) { slot_look(), snprintf(out, (size_t)size, "%s", slot_about); }
void pc_savestate_menu(int what) { menu_request = what == 1 ? SAVE : LOAD, menu_gone = 0; }

/* dev_rpc.c's poll, inside pc_tick at the vsync boundary. */
void pc_savestate_poll(void)
{
    if (menu_request) {
        menu_gone = pc_enh_panel_is_open() ? 0 : menu_gone + 1;
        if (menu_gone > 3)
            request = menu_request, menu_request = NONE, slot_looked = -1;
    }
'''))
# the game's own menus have one entry for all of it: Settings opens the panel
sub('pc/src/ui/ui_shell.cpp', ("""    {"quit_title", "Quit to title", "Back to the title screen, as a soft reset does (L1 + L2 + R1 + R2 + Select + Start).",
        PC_QUIT_TITLE},
    {"quit_desktop", "Quit to desktop", "Close the game. Settings are saved, as when the window is closed.",
        PC_QUIT_DESKTOP},
""", """    {"settings", "Settings", "Picture, sound, controls, game options, save states, quit game. At any time: hold Select + Start, or press Esc.", 0},
"""), ('const QuitDef SYSTEM_QUIT[] = {', 'extern "C" void pc_enh_panel_open(void) __attribute__((weak)); // enh_panel.c (Vagrant Story Enhanced)\nconst QuitDef SYSTEM_QUIT[] = {'),
    ('    return sys_games(g) + pc_ui_settings_pages() + SYSTEM_QUITS;', '    return sys_games(g) + SYSTEM_QUITS;'), ('    return sys_games(g) + pc_ui_settings_pages();', '    return sys_games(g);'),
    ('    int games = sys_games(g);\n    return item >= games && item < games + pc_ui_settings_pages() ? item - games : -1;', '    (void)g, (void)item;\n    return -1; // (the pages are the panel\'s)'),
    ('        if (pc_quit_ask)\n            pc_quit_ask(SYSTEM_QUIT[s.sys.item - sys_quit_first()].to);', '        if (pc_enh_panel_open)\n            pc_enh_panel_open();'), ('    int pages = pc_ui_settings_pages();\n    if (i < 0 || i >= games + pages + SYSTEM_QUITS)', '    int pages = 0;\n    if (i < 0 || i >= games + pages + SYSTEM_QUITS)'))
sub('pc/src/ui/ui_system_draw.cpp', ('            if (n == 0 || n == v.games || n == v.quit_first)\n', '            if (n == 0)\n'), ('        if (i == 0 || i == v.games || i == v.quit_first) {\n', '        if (i == 0) {\n'),
    ('i < v.games ? "Game" : i < v.quit_first ? "Settings" : "Exit", t.dim);', 'v.games ? "Game" : "Settings", t.dim);'),
    ('bool quit = !std::strncmp(focus_id, "quit_", 5);  // asks first (quit_options.h)', 'bool quit = false, settings = !std::strcmp(focus_id, "settings"); // (the panel)'),
    ('"Read here, or on the game\'s own screen" : "Opens the game\'s own screen",', '"Read here, or on the game\'s own screen" : settings ? "Opens over the game" : "Opens the game\'s own screen",'))
sub('pc/src/ui/classic_options.c', ('#define QUIT_ENTRIES 2\n', '#define QUIT_ENTRIES 1 /* (Vagrant Story Enhanced: Settings, the panel) */\nextern void pc_enh_panel_open(void); /* enh_panel.c */\n'), ('{ "Quit to title", "Quit to desktop" };', '{ "Settings" };'),
    ('{ "Back to the title screen, as a soft reset does.",\n    "Close the game. Settings are saved." };', '{ "Picture, sound, controls, game options, save states, quit game." };'), ('{ "quit_title", "quit_desktop" };', '{ "settings" };'),
    ('n = pc_option_pages_children(-1, pages, PC_OPTIONS_ENTRIES - QUIT_ENTRIES), i;', 'n = 0, i;'), ('    int pages[PC_OPTIONS_ENTRIES], n = pc_option_pages_children(-1, pages, PC_OPTIONS_ENTRIES);\n', '    int pages[PC_OPTIONS_ENTRIES] = { 0 }, n = 0;\n'),
    ('k = pc_option_pages_children(-1, pages, PC_OPTIONS_ENTRIES - QUIT_ENTRIES);', 'k = 0;'),
    ('        S.quit = entry - n == 0 ? PC_QUIT_TITLE : PC_QUIT_DESKTOP;\n        S.confirm_focus = 1; /* NO */\n        S.info_key[0] = 0;\n        S.state = S_QUIT_WAIT;\n', '        pc_enh_panel_open(); /* (no rows of its own: the screen goes back to its list by itself) */\n'))
# ---- the panel itself (enh_panel.c), over the held game: the shared rows, words, look and buttons
for f in ('enh_panel.c', 'enh_panel.h'):
    shutil.copy(H / f, R / 'pc/src' / f)
sub('pc/src/dev_rpc.c', ('static int focus_holding(void) { return pc_window_focus_hold && pc_window_focus_hold(); }', 'extern int pc_enh_panel_is_open(void), pc_enh_panel_take_change(void); /* enh_panel.c: the settings hold the game as a lost focus does, wherever it is */\nstatic int focus_holding(void) { return (pc_window_focus_hold && pc_window_focus_hold()) || pc_enh_panel_is_open(); }'),
    ('                if ((review || shaders) && pc_hw_redraw_present)', '                int setting = pc_enh_panel_take_change(); /* (what was changed shows behind the panel) */\n                if ((review || shaders || setting) && pc_hw_redraw_present)'))
sub('pc/src/boot_window.c', ('    static const char title[] = "rood-boi | native title diagnostic | arrows, Enter, Z; F1 overlay, F2 editor";', '    static const char title[] = "Vagrant Story Enhanced";'),
    ('unsigned pc_window_buttons(void)\n{\n', 'extern unsigned pc_enh_settings_buttons(unsigned); /* enhanced.c */\nstatic unsigned window_buttons(void);\nunsigned pc_window_buttons(void) { return pc_enh_settings_buttons(window_buttons()); } /* (its shortcut is taken out of what the game sees) */\nstatic unsigned window_buttons(void)\n{\n'),
    ('        /* The photo mode\'s safety (photo.cpp): Escape gives a plugin\'s input capture or pause back. */\n', '        if (panel_event(&event)) /* the settings, or Escape that opens them */\n            continue;\n        /* The photo mode\'s safety (photo.cpp): Escape gives a plugin\'s input capture or pause back. */\n'),
    ('void pc_window_poll_events(void)\n{\n', """/* Vagrant Story Enhanced: the settings panel (enh_panel.c): its keys, and the pad and its stick as one word with them. */
#include "enh_panel.h"
extern unsigned pc_enh_panel_pad(void); /* boot_gamepad.c */
extern int pc_photo_holding(void) __attribute__((weak));
static unsigned panel_keys, panel_taps; /* held now; pressed since the last look, let go again or not */
static SDL_Keycode panel_key; /* the key that closed the panel, still held: its repeats are not the game's */
static unsigned panel_keybit(SDL_Keycode key)
{
    return key == SDLK_UP ? PC_ENH_PANEL_UP : key == SDLK_DOWN ? PC_ENH_PANEL_DOWN : key == SDLK_LEFT ? PC_ENH_PANEL_LEFT : key == SDLK_RIGHT ? PC_ENH_PANEL_RIGHT
        : key == SDLK_RETURN || key == SDLK_KP_ENTER || key == SDLK_SPACE ? PC_ENH_PANEL_OK : key == SDLK_ESCAPE || key == SDLK_BACKSPACE ? PC_ENH_PANEL_BACK : 0;
}
static int panel_event(const SDL_Event* e)
{
    const int down = e->type == SDL_EVENT_KEY_DOWN;
    if (!down && e->type != SDL_EVENT_KEY_UP)
        return 0;
    if (!down && e->key.key == panel_key)
        panel_key = 0;
    if (down && panel_key && e->key.key == panel_key)
        return 1;
    if (!down) {
        panel_keys &= ~panel_keybit(e->key.key);
        return 0; /* (the game hears every key let go) */
    }
    if (pc_enh_panel_is_open()) {
        if (!e->key.repeat && panel_keybit(e->key.key))
            panel_keys |= panel_keybit(e->key.key), panel_taps |= panel_keybit(e->key.key), panel_key = e->key.key;
        return 1;
    }
    if (e->key.key != SDLK_ESCAPE || e->key.repeat || !focused || keybit(SDLK_ESCAPE) || (pc_photo_holding && pc_photo_holding()))
        return 0; /* (Escape as one of the game's buttons stays that) */
    panel_key = SDLK_ESCAPE;
    pc_enh_panel_open();
    return 1;
}
static void panel_tick(void)
{
    static int was;
    const int open = pc_enh_panel_is_open();
    if (open != was) { /* nothing held goes from one to the other */
        buttons = camera_keys = travel_key = fast_forward_key = 0;
        pad_swallow = ~0u;
        panel_taps = 0;
        if (!open)
            panel_keys = 0;
        was = open;
    }
    if (open)
        pc_enh_panel_tick(focused ? panel_keys | panel_taps | pc_enh_panel_pad() : 0, (long long)SDL_GetTicks());
    panel_taps = 0;
}
void pc_window_poll_events(void)
{
"""), ('void pc_window_tick(void)\n{\n    pc_window_poll_events();\n', 'void pc_window_tick(void)\n{\n    pc_window_poll_events();\n    panel_tick();\n'))
sub('pc/src/boot_gamepad.c', ('    left_stick[0] = state.axes[SDL_GAMEPAD_AXIS_LEFTX] / 32767.0f;\n    left_stick[1]', """    { /* Vagrant Story Enhanced: Select + Start, or Select + the left stick's click, as they are on the pad: the settings (enhanced.c). The game sees none of them until all are let go. */
        extern int pc_enh_chord_pad;
        static int kept;
        const int b = state.buttons[SDL_GAMEPAD_BUTTON_BACK], s = state.buttons[SDL_GAMEPAD_BUTTON_START], l = state.buttons[SDL_GAMEPAD_BUTTON_LEFT_STICK];
        const int other = state.buttons[SDL_GAMEPAD_BUTTON_LEFT_SHOULDER] || state.buttons[SDL_GAMEPAD_BUTTON_RIGHT_SHOULDER] || state.buttons[SDL_GAMEPAD_BUTTON_RIGHT_STICK]
            || state.axes[SDL_GAMEPAD_AXIS_LEFT_TRIGGER] > PC_TRIGGER_PRESSED || state.axes[SDL_GAMEPAD_AXIS_RIGHT_TRIGGER] > PC_TRIGGER_PRESSED;
        pc_enh_chord_pad = b && (s || l) && !other;
        kept = pc_enh_chord_pad || (kept && (b || s || l));
        if (kept) {
            mask &= ~(element_bits(SDL_GAMEPAD_BUTTON_BACK) | element_bits(SDL_GAMEPAD_BUTTON_START) | element_bits(SDL_GAMEPAD_BUTTON_LEFT_STICK));
            travel = 0;
            for (int i = 0; i < PC_BIND_SLOTS; i++)
                if (chords[i].held && pc_bind_pad_mod[i] == SDL_GAMEPAD_BUTTON_BACK)
                    chords[i].fired = 1; /* (no late tap of Select) */
        }
    }
    left_stick[0] = state.axes[SDL_GAMEPAD_AXIS_LEFTX] / 32767.0f;
    left_stick[1]"""),
    ('    if (!pad) {\n        mask = 0;\n        travel = 0;\n', '    if (!pad) {\n        extern int pc_enh_chord_pad;\n        pc_enh_chord_pad = 0;\n        mask = 0;\n        travel = 0;\n'),
    ("/* Vagrant Story Enhanced: what the button bound to the game's", """int pc_enh_pad_there(void) { return pad != NULL; }
/* The settings panel's buttons as they are on the pad, however the game's are bound: the d-pad and the left stick, A/Cross, B/Circle. */
#include "enh_panel.h"
unsigned pc_enh_panel_pad(void)
{
    static unsigned stick;
    if (!pad)
        return stick = 0;
    const int x = SDL_GetGamepadAxis(pad, SDL_GAMEPAD_AXIS_LEFTX), y = SDL_GetGamepadAxis(pad, SDL_GAMEPAD_AXIS_LEFTY);
    const struct { unsigned bit; int way; } ways[4] = { { PC_ENH_PANEL_UP, -y }, { PC_ENH_PANEL_DOWN, y }, { PC_ENH_PANEL_LEFT, -x }, { PC_ENH_PANEL_RIGHT, x } };
    unsigned now = 0;
    for (int i = 0; i < 4; i++)
        if (ways[i].way > (stick & ways[i].bit ? 9000 : 18000) && ways[i].way + 2000 >= (abs(x) > abs(y) ? abs(x) : abs(y)))
            now |= ways[i].bit;
    stick = now;
    now |= SDL_GetGamepadButton(pad, SDL_GAMEPAD_BUTTON_DPAD_UP) ? PC_ENH_PANEL_UP : 0;
    now |= SDL_GetGamepadButton(pad, SDL_GAMEPAD_BUTTON_DPAD_DOWN) ? PC_ENH_PANEL_DOWN : 0;
    now |= SDL_GetGamepadButton(pad, SDL_GAMEPAD_BUTTON_DPAD_LEFT) ? PC_ENH_PANEL_LEFT : 0;
    now |= SDL_GetGamepadButton(pad, SDL_GAMEPAD_BUTTON_DPAD_RIGHT) ? PC_ENH_PANEL_RIGHT : 0;
    now |= SDL_GetGamepadButton(pad, SDL_GAMEPAD_BUTTON_SOUTH) ? PC_ENH_PANEL_SOUTH : 0;
    now |= SDL_GetGamepadButton(pad, SDL_GAMEPAD_BUTTON_EAST) ? PC_ENH_PANEL_EAST : 0;
    now |= SDL_GetGamepadButton(pad, SDL_GAMEPAD_BUTTON_START) ? PC_ENH_PANEL_CLOSE : 0;
    return now;
}
/* Vagrant Story Enhanced: what the button bound to the game's"""))
sub('pc/src/savestate_notice.cpp', ("""extern "C" void pc_savestate_notice_draw(void)
{
""", """// The settings panel (enh_panel.c) over the darkened picture, its dots enlarged by a whole number.
#include "enh_panel.h"
#include "imgui_internal.h" // RegisterUserTexture, ImTextureDataQueueUpload
extern "C" void pc_enh_panel_draw(void)
{
    static ImTextureData* tex;
    static ImGuiContext* owner;
    ImGuiContext* context = ImGui::GetCurrentContext();
    if (!context || !pc_enh_panel_is_open())
        return;
    const ImVec2 size = ImGui::GetIO().DisplaySize;
    int w, h, fresh;
    const uint32_t* dots = pc_enh_panel_picture((int)size.x, (int)size.y, &w, &h, &fresh);
    if (!tex || owner != context || tex->Width != w || tex->Height != h) {
        if (tex && owner == context) {
            ImGui::UnregisterUserTexture(tex);
            tex->WantDestroyNextFrame = true;
        }
        tex = IM_NEW(ImTextureData)();
        tex->Create(ImTextureFormat_RGBA32, w, h);
        std::memcpy(tex->Pixels, dots, (size_t)w * h * 4);
        ImGui::RegisterUserTexture(tex);
        owner = context;
    } else if (fresh) {
        std::memcpy(tex->Pixels, dots, (size_t)w * h * 4);
        ImTextureDataQueueUpload(tex, 0, 0, w, h);
    }
    ImDrawList* dl = ImGui::GetForegroundDrawList();
    const ImVec2 at((float)(((int)size.x - w) / 2), (float)(((int)size.y - h) / 2));
    dl->AddRectFilled(ImVec2(0, 0), size, IM_COL32(0, 0, 0, 120));
    dl->AddImage(tex->GetTexRef(), at, ImVec2(at.x + w, at.y + h));
}
extern "C" void pc_savestate_notice_draw(void)
{
"""))
sub('pc/src/dev_overlay.cpp', ('extern "C" void pc_savestate_notice_draw(void);\n', 'extern "C" void pc_savestate_notice_draw(void);\nextern "C" void pc_enh_panel_draw(void);\n'),
    ("    pc_hud_panels((float)dt, pc_gl_view[2], pc_gl_view[3]); /* plugins' panels (a photo mode's card): over everything but the editor's */\n", "    pc_hud_panels((float)dt, pc_gl_view[2], pc_gl_view[3]); /* plugins' panels (a photo mode's card): over everything but the editor's */\n    pc_enh_panel_draw(); /* the settings, over all of it */\n"))
# ---- the base's own checks of the pages know this layout: links to the pages inside stand first, then the page's own rows
new_top = ','.join('rood.options/' + k for k in ORDER if k in ('display', 'widescreen', 'accessibility', 'audio', 'controls', 'gameplay', 'savestates'))
p = R / 'pc/tests/option_pages_probe.cpp'; t = p.read_text(encoding='utf-8')
old_top = 'rood.options/display,rood.options/widescreen,rood.options/graphics,rood.options/accessibility,rood.options/interface,rood.options/audio,rood.options/controls,rood.options/gameplay,rood.options/enhanced,rood.options/enhanced_help'
assert t.count(old_top) == 2 and t.count('pc_option_pages_count() == 15)') == 2 and t.count('pc_option_pages_count() == 16)') == 1
t = t.replace(old_top, new_top).replace('pc_option_pages_count() == 16)', 'pc_option_pages_count() == 17)').replace('pc_option_pages_count() == 15)', 'pc_option_pages_count() == 16)').replace('pc_option_pages_info(15, &p)', 'pc_option_pages_info(16, &p)').replace('catalog_homes() == 15', 'catalog_homes() == 16').replace('catalog_home(15, &title)', 'catalog_home(16, &title)')
p.write_text(t, encoding='utf-8', newline='\n')
sub('pc/tests/option_pages_probe.cpp', ('    int children[4];\n', '    int children[8];\n'), ('hole == gameplay + 3);', 'hole == gameplay + 5);'),
    ('pc_option_pages_children(gameplay, children, 4) == 4 && children[0] == cut && children[1] == fade\n        && children[2] == hole && children[3] == circle && cut == gameplay + 1);', 'pc_option_pages_children(gameplay, children, 8) == 6 && children[0] == pc_option_pages_index("rood.options/enhanced")\n        && children[1] == pc_option_pages_index("rood.options/enhanced_help") && children[2] == cut && children[3] == fade\n        && children[4] == hole && children[5] == circle && cut == gameplay + 3);'),
    ('        int n = (int)want.size();\n', '        int inside[8], links = pc_option_pages_children(page, inside, 8); // the pages inside it, first\n        for (int i = 0; i < links; i++) {\n            pc_option_row got;\n            CHECK(pc_option_page_row(page, PC_UI_WHERE_MODERN, i, &got) && got.form == PC_OPT_LINK && got.link == inside[i] && got.row.enabled);\n        }\n        int n = (int)want.size();\n'),
    ('pc_option_page_rows(page, PC_UI_WHERE_MODERN) != n)', 'pc_option_page_rows(page, PC_UI_WHERE_MODERN) != links + n)'), ('CHECK(pc_option_page_rows(page, PC_UI_WHERE_MODERN) == n && pc_ui_settings_rows(page) == n);', 'CHECK(pc_option_page_rows(page, PC_UI_WHERE_MODERN) == links + n && pc_ui_settings_rows(page) == links + n);'),
    ('i < n && i < pc_option_page_rows(page, PC_UI_WHERE_MODERN); i++)', 'i < n && links + i < pc_option_page_rows(page, PC_UI_WHERE_MODERN); i++)'), ('CHECK(pc_option_page_row(page, PC_UI_WHERE_MODERN, i, &got));', 'CHECK(pc_option_page_row(page, PC_UI_WHERE_MODERN, links + i, &got));'),
    ('CHECK(pc_ui_settings_row(page, i, &sys));', 'CHECK(pc_ui_settings_row(page, links + i, &sys));'), ('CHECK(pc_option_page_find_row(page, PC_UI_WHERE_MODERN, want_row.id) == i);', 'CHECK(pc_option_page_find_row(page, PC_UI_WHERE_MODERN, want_row.id) == links + i);'),
    ('classic.back() == "rood.options/bindings");\n    CHECK(classic.size() == modern.size()); // vibration out, the link in\n    int last = pc_option_page_rows(controls, PC_UI_WHERE_CLASSIC) - 1;', 'classic.front() == "rood.options/bindings" && modern.front() == classic.front());\n    CHECK(classic.size() + 1 == modern.size()); // vibration out\n    int last = 0; // (the link)'),
    ('r.row.where == PC_UI_WHERE_CLASSIC);', 'r.row.where == PC_UI_WHERE_ALL);'), ('PC_UI_WHERE_MODERN, "rood.options/bindings") == -1);', 'PC_UI_WHERE_MODERN, "rood.options/bindings") == last);'), ('PC_UI_WHERE_ALL) == (int)modern.size() + 1);', 'PC_UI_WHERE_ALL) == (int)modern.size());'))
p = R / 'pc/tests/ui_settings_probe.cpp'; t = p.read_text(encoding='utf-8')
a = t.index('    const char* titles[] = {"Picture",'); b = t.index('};', a); t = t[:a] + '    const char* titles[] = {"Picture", "Graphics", "Interface", "Widescreen", "Accessibility", "Volume", "Controls", "Bindings", "Game options", "Enhanced balance", "Enhanced help",\n        "Cut whole walls", "Fade whole walls", "Hole around Ashley", "See-through circle", "Save states"' + t[b:]
t = t.replace('pc_ui_settings_pages() == 16)', 'pc_ui_settings_pages() == 17)').replace('pc_ui_settings_pages() == 15)', 'pc_ui_settings_pages() == 16)').replace('p < 15; p++', 'p < 16; p++').replace('page_title(15)', 'page_title(16)').replace('pc_ui_settings_rows(15)', 'pc_ui_settings_rows(16)').replace('t == 15 && ', 't == 16 && ')
p.write_text(t, encoding='utf-8', newline='\n')
SV = 'pc_ui_settings_page_index("savestates")'
sub('pc/tests/ui_settings_probe.cpp', ('pc_ui_settings_rows(D) == 11)', 'pc_ui_settings_rows(D) == 13)'), ('pc_ui_settings_rows(D) == 10)', 'pc_ui_settings_rows(D) == 12)'), ('find(D, "present_rate") == 2)', 'find(D, "present_rate") == 4)'), ('fp == D && fr == 2)', 'fp == D && fr == 4)'),
    ('pc_ui_settings_rows(pc_ui_settings_page_index("accessibility")) == 3', 'pc_ui_settings_rows(pc_ui_settings_page_index("accessibility")) == 2'), ('value(pc_ui_settings_page_index("accessibility"), "enh_god") == "Off")', 'value(P, "enh_god") == "Off")'),
    ('pc_ui_settings_rows(C) == (game ? 31 : 30))', 'pc_ui_settings_rows(C) == (game ? 33 : 32))'), ('find(P, "save_states") >= 0 && value(P, "save_states") == "Off")', f'pc_ui_settings_rows({SV}) == 5 && value({SV}, "save_states") == "Off" && find(P, "save_states") < 0)'),
    ('pc_ui_settings_rows(P) == (game ? 20 : 13))', 'pc_ui_settings_rows(P) == (game ? 27 : 20))'), ('pc_ui_settings_rows(P) == (game ? 21 : 14)', 'pc_ui_settings_rows(P) == (game ? 28 : 21)'))
p = R / 'pc/tools/build_boot.py'; t = p.read_text(encoding='utf-8'); assert t.count('"enh_disc",') == 2; p.write_text(t.replace('"enh_disc",', '"enh_disc", "enh_panel",'), encoding='utf-8', newline='\n')
sub('pc/src/project_settings.cpp', ('    I("enh_god", pc_enh_god),\n', '    I("enh_god", pc_enh_god),\n    I("enh_menu_ok", pc_enh_menu_ok),\n'), ('extern int pc_enh_reduced_flash, pc_enh_god; /* enhanced.c */\n', 'extern int pc_enh_reduced_flash, pc_enh_god, pc_enh_menu_ok; /* enhanced.c */\n'))
sub('pc/tests/ui_settings_stubs.cpp', ('int pc_enh_reduced_flash, pc_enh_god, pc_enh_menu_art = 1;\n', 'int pc_enh_reduced_flash, pc_enh_god, pc_enh_menu_ok, pc_enh_menu_art = 1;\n'))
p = R / 'pc/tests/ui_settings_probe.cpp'; t = p.read_text(encoding='utf-8'); assert t.count('Coming in this phase') == 2 and t.count(' / East"') == 2 and t.count('find(C, "qol_map_controls") + 1') == 1 and t.count('find(C, "qol_map_controls") + 2') == 1 and t.count('c.pad, "East"') == 1
p.write_text(t.replace('Coming in this phase', 'Not available here').replace(' / East"', ' / B/Circle"').replace('c.pad, "East"', 'c.pad, "B/Circle"').replace('"bind_l2").pad, "Left trigger"', '"bind_l2").pad, "L2/LT"').replace('"bind_r2").pad, "Left stick"', '"bind_r2").pad, "L3"'), encoding='utf-8', newline='\n')
p = R / 'pc/src/ui/ui_settings.cpp'; t = p.read_text(encoding='utf-8'); a = t.index('#include <'); p.write_text(t[:a] + '#include <algorithm>\n' + t[a:], encoding='utf-8', newline='\n')
sub('pc/src/lua/lua_api_menu.cpp', ('MAX_PAGES = 16,', 'MAX_PAGES = 32,'))   # (one plugin has 17 now)
sub('pc/src/ui/classic_options.c', ('            PUT(",");\n            TEXT_(QUIT_ID[q]);', '            PUT("%s", q ? "," : ""); /* (no pages stand before it) */\n            TEXT_(QUIT_ID[q]);'))
