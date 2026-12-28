"""Integer model of getPhysicalAttackDamage (rood-reverse b96d28f, BATTLE.PRG/146C.c).
Inputs below are ILLUSTRATIVE, not read from the game. Random part is excluded."""
def cdiv(a, b):                       # C division truncates toward zero
    q = abs(a) // abs(b); return q if (a < 0) == (b < 0) else -q
def damage(st, typ, aff, cls, tstr, limb_type, limb_aff, armor=0, armor_f=0, risk=0,
           dp=1.0, statf=0, neg_atk=1.0, neg_def=1.0):
    soft = lambda v: int(v * neg_atk) if v < 0 else v
    hard = lambda v: int(v * neg_def) if v > 0 else v   # positive resistance hurts the attacker
    w = cdiv(typ + soft(aff) + soft(cls) - int((1 - dp) * 100), 4) + 100
    attack = cdiv(cdiv(st * w, 100) * (statf * 10 + 100), 100)
    f = 100 + hard(limb_type) + hard(limb_aff)
    defense = cdiv((tstr - 20) * f + armor * (100 + armor_f), risk // 2 + 100)
    return attack, defense, max(0, attack - defense)
if __name__ == "__main__":
    print("case: (attack, defense, damage before the random +)")
    for name, k in {
        "neutral":                 dict(aff=0,   cls=0,   limb_type=0,  limb_aff=0),
        "bad weapon affinity":     dict(aff=-50, cls=-30, limb_type=0,  limb_aff=0),
        "resistant limb":          dict(aff=0,   cls=0,   limb_type=20, limb_aff=30),
        "both":                    dict(aff=-50, cls=-30, limb_type=20, limb_aff=30)}.items():
        b = dict(st=130, typ=10, tstr=120, **k)
        print(f"{name:22} stock {damage(**b)}  A1 as specified {damage(**b, neg_atk=.7)}"
              f"  resistance x0.7 {damage(**b, neg_def=.7)}")
