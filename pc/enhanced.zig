//! Vagrant Story Enhanced: the balance changes, each behind its setting (pc/src/enhanced.c). All concern Ashley (actor 0) only; with a
//! setting off its function is the original's. The same rules as the PlayStation patch (psx/enh/*.c), checked against its machine code.
const std = @import("std");
const psx = @import("common").psx;
const v = @import("views_146C");
const c = @import("c_146C");
const physical_damage = @import("physical_attack_damage.zig");
const magic_damage = @import("get_magic_attack_damage.zig");

const first_art = 184;
const arts = 40;

fn on(comptime name: []const u8) bool {
    return psx.Global(c_int, name).ptr().* != 0;
}

fn isArt(id: c_uint) bool {
    return id >= first_art and id < first_art + arts;
}

/// The whole points of `amount * percent / 100`, the rest kept in the named carry.
fn saved(comptime carry_name: []const u8, amount: c_int, percent: c_int) c_int {
    const carry = psx.Global(c_int, carry_name).ptr();
    carry.* += amount * percent;
    const whole = @divTrunc(carry.*, 100);
    carry.* -= whole * 100;
    return whole;
}

/// God mode (a testing option, off by default): whether actor `id` is Ashley and loses no HP.
pub fn god(id: c_int) bool {
    return id == 0 and on("pc_enh_god");
}

/// A hit about to take HP from Ashley takes none in God mode, from the whole or from a body part; an instant death is such a hit too.
/// What else it does (status, wear, MP) stays.
pub fn shield(hit: *v._hitEntity_t) void {
    const effect: c_int = psx.getBits(hit, "hpEffect");
    if ((effect != 1 and effect != 3) or !god(hit.target.targetActor)) return;
    hit.target.hp = 0;
    for (0..6) |i| hit.limbs[i].effects.value0 = 0;
}

/// The HP a fall into a pit costs before Ashley is put back at the door.
pub fn fallCost(id: c_int) c_int {
    return if (god(id)) 0 else 20;
}

const immune_at = 100; // a limb resistance this high is an intended immunity
const floor_percent = 10;

fn note(value: c_int, attack: c_int, damage_type: c_int, affinity: c_int) void {
    psx.Global([4]c_int, "pc_enh_last").ptr().* = .{ value, attack, damage_type, affinity };
}

fn atLeast(value: c_int, attack: c_int) c_int {
    return @max(value, @divTrunc(attack * floor_percent, 100));
}

/// Attack less defense for a physical hit, before gems: a Break Art's first strike made stronger, then the minimum.
pub fn physical(action: *v.vs_action_t, attacker: *v.vs_battle_actor2, defender: *v.vs_battle_actor2, attack_: c_int, defense: c_int, limb: c_int, damage_type: c_int, affinity: c_int, hit: c_int) c_int {
    var attack = attack_;
    if (attacker.actorId != 0 or defender.actorId == 0) return attack -% defense;
    if (on("pc_enh_break_arts") and isArt(action.id) and hit == 0) {
        const power = psx.GlobalMany(c_int, "pc_enh_art_power").ptr()[action.id - first_art];
        attack = @divTrunc(attack * (10 + power), 10 + @as(c_int, psx.getBits(&action.hitParams[0], "statFactor")));
    }
    const value = attack -% defense;
    note(value, attack, damage_type, affinity);
    if (!on("pc_enh_damage_floor")) return value;
    const l = psx.at(&defender.limbs, limb);
    if (psx.at(&l.types, damage_type).* >= immune_at or psx.at(&l.affinities, affinity).* >= immune_at) return value;
    return atLeast(value, attack);
}

/// The same minimum for a spell; type 0 has no resistance.
pub fn magic(attacker: *v.vs_battle_actor2, defender: *v.vs_battle_actor2, attack: c_int, defense: c_int, limb: c_int, damage_type: c_int, affinity: c_int) c_int {
    const value = attack -% defense;
    note(value, attack, damage_type, affinity);
    if (!on("pc_enh_spell_floor") or attacker.actorId != 0 or defender.actorId == 0) return value;
    const l = psx.at(&defender.limbs, limb);
    if (damage_type != 0 and psx.at(&l.types, damage_type).* >= immune_at) return value;
    if (psx.at(&l.affinities, affinity).* >= immune_at) return value;
    return atLeast(value, attack);
}

/// What `actor` pays for action `id`: Ashley's own Break Art prices. Enemies share the table and their AI reads it.
pub fn actionCost(id: c_uint, actor: ?*v.vs_battle_actor2, stock: c_int) c_int {
    if (!isArt(id) or !on("pc_enh_break_arts")) return stock;
    const a = actor orelse return stock;
    if (a.actorId != 0) return stock;
    return psx.GlobalMany(c_int, "pc_enh_art_costs").ptr()[(id - first_art) % 4];
}

/// The action paid for: 20% of its RISK handed back, but not of the surcharge from the 10th hit of a chain on.
pub fn payActionCost(id: c_uint, actor: ?*v.vs_battle_actor2, update: c_int) callconv(.c) c_int {
    const stats = actor.?;
    const before: c_int = stats.risk;
    const hp = stats.currentHP;
    const result = c._getActionCost(id, @ptrCast(stats), update);
    if (god(stats.actorId)) stats.currentHP = hp; // (a Break Art is paid in HP)
    if (update != 0 and on("pc_enh_risk") and stats.actorId == 0 and ((result >> 16) & 0xFF) == c.actionTypeAbility) {
        const action = psx.at(v.g.actions(), id);
        const base: c_int = if (@as(c_int, psx.getBits(action, "type")) == c.actionTypeBaseAttack) stats.weapon.risk else action.cost;
        const after = before + (result & 0xFFFF) - saved("pc_enh_risk_carry", base, 20);
        stats.risk = psx.conv(u16, @min(after, 100));
    }
    return result;
}

/// The wear of a hit: 25% less on Ashley's weapon; shields, armor and enemies as in the original.
pub fn adjustDpPp(action: ?*v.vs_action_t, source: ?*v.vs_battle_actor2, target: ?*v.vs_battle_actor2, amount: c_int) callconv(.c) void {
    const stats = source.?;
    const before: c_int = stats.weapon.currentDp;
    c._adjustDpPp(@ptrCast(action), @ptrCast(source), @ptrCast(target), amount);
    if (on("pc_enh_wear") and stats.actorId == 0 and amount > 0 and @as(c_int, psx.getBits(action.?, "type")) != c.actionTypeSpell) {
        stats.weapon.currentDp = psx.conv(u16, @max(0, before - amount + saved("pc_enh_wear_carry", amount, 25)));
    }
}

/// Whether actor `i`'s drawn weapon and shield lose their Phantom Point this time: every second time for Ashley.
pub fn drainsPp(i: c_int) bool {
    if (i != 0 or !on("pc_enh_pp_drain")) return true;
    return saved("pc_enh_pp_carry", 1, 50) != 0;
}

/// The timing window's margin on Ashley's own actions; his defense against enemies keeps the original's.
pub fn chainMargin(margin: c_int, acting: c_int) c_int {
    if (acting != 0 or !on("pc_enh_chain") or margin < 0 or margin > 10) return margin;
    return psx.GlobalMany(c_int, "pc_enh_chain_window").ptr()[@intCast(margin)];
}

/// Whether `button` may chain now, as the game answers; if only the link before stands in its way, SAME BUTTON! says so.
pub fn chainAllowed(button: c_int) c_int {
    const allowed = c.vs_battle_canTriggerBattleAbility(button);
    if (allowed == 0 and on("pc_enh_chain_text")) {
        const state = v.g.vs_battle_actionState().*.?;
        if (state.previousChainInput == button) {
            state.previousChainInput = 0; // ask again as if it were the first link
            if (c.vs_battle_canTriggerBattleAbility(button) != 0) _ = c.vs_battle_renderBattleAbilityTimingResult(5);
            state.previousChainInput = @intCast(button);
        }
    }
    return allowed;
}

const end = 0xE7;
const resists = [_]u8{ 0x1B, 0x0E, 0x1C, 0x12, 0x1C, 0x1D, 0x1C, 0x8F, end };
const immune = [_]u8{ 0x12, 0x16, 0x16, 0x1E, 0x17, 0x0E, 0x8F, 0x1D, 0x18, 0x8F, end };
const worn_weapon = [_]u8{ 0x20, 0x18, 0x1B, 0x17, 0x8F, 0x20, 0x0E, 0x0A, 0x19, 0x18, 0x17, end };
const tough = [_]u8{ 0x1D, 0x18, 0x1E, 0x10, 0x11, end };
const hint_min_cut = 8; // one cause is named if it costs at least this % of attack; otherwise TOUGH

/// Appends the game's text at `from` to the hint line; type names end in a slash.
fn put(at: usize, from: [*]const u8) usize {
    const line = psx.Global([64]u8, "pc_enh_hint_line").ptr();
    var i: usize = 0;
    while (from[i] != end and from[i] != 0xA1 and at + i < line.len - 1) : (i += 1) line[at + i] = from[i];
    line[at + i] = end;
    return at + i;
}

/// Attack less defense for this hit, before any minimum.
fn wouldDo(action: *v.vs_action_t, source: *v._hitEntity_t, target: *v._hitEntity_t) c_int {
    if (psx.getBits(&action.hitParams[0], "statCalculator") == 3) {
        _ = magic_damage.getMagicAttackDamage(action, source, target, 0, 0);
    } else {
        _ = physical_damage.getPhysicalAttackDamageWithStatusModifiers(action, source, target, 0, 0);
    }
    return psx.Global([4]c_int, "pc_enh_last").ptr()[0];
}

/// A resistance taken away for one question, and put back.
fn without(field: anytype) @TypeOf(field.*) {
    const kept = field.*;
    if (kept > 0) field.* = 0;
    return kept;
}

/// orig: pc_enh_target_hint (pc/src/game/BATTLE/BATTLE.PRG/146C.c)
/// For the highlighted row of the targeting sphere: why Ashley's hit is cancelled by defense, as the row's "HP ..." text; null when it is not.
/// The cause is found by asking the game's own damage function what the hit would do without each one.
pub fn targetHint(foe: c_int, limb_: c_int, effect: c_int) callconv(.c) ?[*]u8 {
    const state = v.g.vs_battle_actionState().* orelse return null;
    if (!on("pc_enh_hint") or state.selection.primaryTarget.target.targetActor != 0 or effect != 0x3A or foe <= 0 or foe >= 16) return null;
    const action = psx.at(v.g.actions(), state.selection.actionIndex);
    const calculator: c_int = psx.getBits(&action.hitParams[0], "statCalculator");
    if (calculator != 2 and calculator != 3 and calculator != 25) return null;
    const actors = v.g.vs_battle_actors();
    if (actors[0] == null or actors[@intCast(foe)] == null) return null;
    const us = psx.get(actors[0].?.stats) orelse return null;
    const them = psx.get(actors[@intCast(foe)].?.stats) orelse return null;
    const limb_index: c_int = if (limb_ >= 0x80) psx.getBits(them, "defaultTargetLimb") else limb_;
    if (limb_index < 0 or limb_index >= 6) return null;
    const limb = &them.limbs[@intCast(limb_index)];
    var source = entity(0, 0);
    var target = entity(@intCast(foe), limb_index);

    const raw = wouldDo(action, &source, &target);
    const last = psx.Global([4]c_int, "pc_enh_last").ptr().*;
    var attack = last[1];
    const damage_type: usize = @intCast(last[2]);
    const affinity: usize = @intCast(last[3]);
    if (raw >= @divTrunc(attack * floor_percent, 100)) return null;

    var at: usize = 11; // after "HP <damage>/<chance>%  "
    var by_affinity: bool = undefined;
    if (limb.affinities[affinity] >= immune_at or (damage_type != 0 and limb.types[damage_type] >= immune_at)) {
        at = put(at, &immune);
        by_affinity = limb.affinities[affinity] >= immune_at;
    } else {
        const a1 = &limb.affinities[affinity];
        const a2 = &limb.armor.classAffinityCurrent.affinity[0][affinity];
        const a3 = &them.shield.classAffinityCurrent.affinity[0][affinity];
        const k1 = without(a1);
        const k2 = without(a2);
        const k3 = without(a3);
        const from_affinity = wouldDo(action, &source, &target) - raw;
        a1.* = k1;
        a2.* = k2;
        a3.* = k3;
        var from_type: c_int = 0; // many spells have no type
        if (damage_type != 0) {
            const t1 = &limb.types[damage_type];
            const t2 = &limb.armor.types[damage_type];
            const t3 = &them.shield.types[damage_type];
            const m1 = without(t1);
            const m2 = without(t2);
            const m3 = without(t3);
            from_type = wouldDo(action, &source, &target) - raw;
            t1.* = m1;
            t2.* = m2;
            t3.* = m3;
        }
        const dp = us.weapon.currentDp;
        us.weapon.currentDp = us.weapon.maxDp;
        const from_wear = wouldDo(action, &source, &target) - raw;
        us.weapon.currentDp = dp;

        attack = @divTrunc(attack * hint_min_cut, 100);
        const line = psx.GlobalMany(u8, "pc_enh_hint_line").ptr();
        if (from_wear >= attack and from_wear > from_affinity and from_wear > from_type) {
            _ = put(at, &worn_weapon);
            return line;
        }
        if (from_affinity < attack and from_type < attack) {
            _ = put(at, &tough);
            return line;
        }
        by_affinity = from_affinity >= from_type;
        at = put(at, &resists);
    }
    const names = psx.GlobalMany(u16, "vs_battle_statusStrings").ptr();
    const index = if (by_affinity) 44 + affinity else 40 + damage_type;
    _ = put(at, @ptrCast(&names[names[index]]));
    return psx.GlobalMany(u8, "pc_enh_hint_line").ptr();
}

/// One recorded case for the tests (RPC enh_probe; written by tests/pc_cases.py).
const Record = extern struct {
    kind: c_int, // 0 physical, 1 spell, 2 price, 3 wear, 4 the targeting sphere's note (its text in out[1..])
    mask: c_int, // the settings under test (enhanced.c)
    action_id: c_uint,
    hit: c_int,
    limb: c_int,
    option: c_int, // physical: the attacker's statuses count; price: pay
    chain: c_uint,
    amount: c_int,
    source: c_int, // 0 Ashley attacks, 1 the enemy
    drawn: [2]c_int,
    adjust: [6]c_short,
    action: [52]u8,
    stats: [2][0x958]u8, // Ashley's, the enemy's
};
comptime {
    std.debug.assert(@sizeOf(Record) == 4892);
}

fn entity(slot: usize, limb: c_int) v._hitEntity_t {
    var e: v._hitEntity_t = undefined;
    @memset(std.mem.asBytes(&e), 0);
    e.target.targetActor = @intCast(slot);
    e.target.targetLimb = @intCast(limb);
    return e;
}

/// orig: pc_enh_probe (pc/src/game/BATTLE/BATTLE.PRG/146C.c)
/// Runs one case on Ashley and the first other actor, whose data is put back afterwards; 0 when there is none.
pub fn probe(record: *const anyopaque, out: [*]c_int) callconv(.c) c_int {
    const r: *const Record = @ptrCast(@alignCast(record));
    const actors = v.g.vs_battle_actors();
    var foe: usize = 1;
    while (foe < 16 and (actors[foe] == null or psx.get(actors[foe].?.stats) == null)) foe += 1;
    if (foe == 16 or actors[0] == null or v.g.vs_battle_actionState().* == null) return 0;
    const slots = [2]usize{ 0, foe };
    const adjust = v.g._armorDpAdjustmentAmounts();
    const state = v.g.vs_battle_actionState().*.?;
    var kept: [2][0x958]u8 = undefined;
    var kept_drawn: [2]@TypeOf(actors[0].?.weaponDrawn) = undefined;
    var kept_adjust: [6]c_short = undefined;
    const kept_chain = state.chainStep;
    var stats: [2]*v.vs_battle_actor2 = undefined;
    for (slots, 0..) |slot, i| {
        stats[i] = psx.get(actors[slot].?.stats).?;
        const bytes = std.mem.asBytes(stats[i])[0..0x958];
        kept[i] = bytes.*;
        kept_drawn[i] = actors[slot].?.weaponDrawn;
        bytes.* = r.stats[i];
        stats[i].actorId = @intCast(slot);
        actors[slot].?.weaponDrawn = @intCast(r.drawn[i]);
    }
    for (0..6) |i| {
        kept_adjust[i] = @intCast(adjust[i]);
        adjust[i] = @intCast(r.adjust[i]);
    }
    state.chainStep = r.chain;
    const from: usize = @intCast(r.source);
    const to = 1 - from;
    var action: v.vs_action_t = undefined;
    @memcpy(std.mem.asBytes(&action)[0..52], &r.action);
    var source = entity(slots[from], 0);
    var target = entity(slots[to], r.limb);
    switch (r.kind) {
        0 => out[0] = if (r.option != 0)
            physical_damage.getPhysicalAttackDamageWithStatusModifiers(&action, &source, &target, r.hit, 0)
        else
            physical_damage.getPhysicalAttackDamageWithoutStatusModifiers(&action, &source, &target, r.hit, 0),
        1 => out[0] = magic_damage.getMagicAttackDamage(&action, &source, &target, r.hit, 0),
        2 => out[0] = payActionCost(r.action_id, stats[from], r.option),
        4 => {
            const selection = &state.selection;
            const kept_index = selection.actionIndex;
            const kept_actor = selection.primaryTarget.target.targetActor;
            selection.actionIndex = @intCast(r.action_id);
            selection.primaryTarget.target.targetActor = @intCast(slots[from]);
            const text = targetHint(@intCast(slots[to]), r.option, r.amount);
            selection.actionIndex = kept_index;
            selection.primaryTarget.target.targetActor = kept_actor;
            if (text) |t| {
                out[0] = 1;
                const bytes: [*]u8 = @ptrCast(out + 1);
                var i: usize = 0;
                while (i < 51 and t[11 + i] != end) : (i += 1) bytes[i] = t[11 + i];
            }
        },
        else => adjustDpPp(&action, stats[from], stats[to], r.amount),
    }
    const s = stats[from];
    const t = stats[to];
    const after = [12]c_int{ s.risk, s.currentHP, s.currentMP, s.weapon.currentPp, s.weapon.currentDp, t.weapon.currentDp, t.shield.currentDp, t.limbs[0].armor.currentDp, t.limbs[1].armor.currentDp, t.limbs[2].armor.currentDp, t.limbs[3].armor.currentDp, t.limbs[5].armor.currentDp };
    if (r.kind != 4) {
        for (after, 1..) |x, i| out[i] = x;
    }
    for (slots, 0..) |slot, i| {
        std.mem.asBytes(stats[i])[0..0x958].* = kept[i];
        actors[slot].?.weaponDrawn = kept_drawn[i];
    }
    for (0..6) |i| adjust[i] = @intCast(kept_adjust[i]);
    state.chainStep = kept_chain;
    return 1;
}
