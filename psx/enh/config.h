/* Balance settings of the enhanced build. 0 turns a feature off (stock behaviour). */
#define ENH_FLOOR_PERCENT 10    /* weakest hit by Ashley, as % of attack power */
#define ENH_IMMUNE_AT 100       /* a limb resistance this high is an intended immunity: no floor */
#define ENH_RISK_CUT 20         /* % less RISK for Ashley's own actions; the long-chain surcharge is not reduced */
/* Chain input window: original value (0-10, row position) -> new value. The game steps by 2, so only even limits matter.
   Normal starts at 8, Easy at 10; both lose 1 every 3 links, down to 2. Longest links (2-4) are left alone. */
#define ENH_CHAIN_TABLE 0, 1, 2, 3, 4, 6, 6, 8, 10, 10, 10
/* Break Arts (actions 184-223), option C. Rosencrantz, Neesa and Tieger use the same table, so only Ashley gets these.
   HP cost by tier: Ashley's, and the stock ones enemies keep (only used to verify the data). */
#define ENH_ART_COSTS 20, 30, 40, 55
#define ENH_ART_STOCK_COSTS 25, 40, 55, 75
/* Power of Ashley's first strike in steps of 10% over a normal attack, four tiers per weapon class (stock is in the table) */
#define ENH_ART_POWER \
    2, 3, 2, 7, /* dagger (tier 3 strikes twice) */ \
    2, 3, 5, 7, /* sword */ \
    2, 3, 2, 7, /* great sword (tier 3 strikes twice) */ \
    2, 3, 5, 7, /* axe, mace */ \
    2, 3, 5, 7, /* great axe */ \
    2, 3, 5, 7, /* staff */ \
    2, 3, 2, 4, /* heavy mace (tiers 3 and 4 strike twice) */ \
    2, 3, 5, 7, /* polearm */ \
    1, 2, 2, 4, /* crossbow (all strike twice) */ \
    3, 4, 3, 9  /* bare hands: keeps its stock lead (tier 3 strikes twice) */
#define ENH_WEAR_CUT 25         /* % less wear on Ashley's weapon per hit landed; armor, shield and enemies are stock */
#define ENH_HINT 1              /* 1 = say why a hit is weak on the targeting screen, 0 = stock text */
#define ENH_HINT_MIN_CUT 8      /* a single cause is named if it costs at least this % of attack; otherwise "TOUGH" */
#define ENH_SWITCH 1            /* 1 = in the L2 ring, R1/L1 choose a carried weapon and releasing L2 equips it; 0 = stock */
#define ENH_MAGIC_FLOOR_PERCENT 10 /* A6: like ENH_FLOOR_PERCENT, for Ashley's spells; 0 = stock damage */
#define ENH_COMPARE 1           /* 1 = equip lists compare the highlighted item with the one worn; 0 = stock */
#define ENH_CRAFT 1             /* 1 = the workshop shows the result while choosing the second item (hold L1: the item itself); 0 = stock */
#define ENH_CHAIN_TEXT 1        /* 1 = "SAME BUTTON!" and clearer colors for FAST/SLOW; 0 = stock */
#define ENH_PP_DRAIN_CUT 50     /* % less Phantom Point drain on Ashley's drawn weapon and shield; enemies are stock; 0 = stock */
#define ENH_CAMERA 1            /* 1 = the right stick steers the camera (left/right turn, up/down tilt) instead of opening the first-person view; 0 = stock */
#define ENH_CAMERA_SPEED 45     /* fastest turn per 1/30 s; 4096 = full circle (45 = 119 degrees a second) */
#define ENH_CAMERA_INVERT_X 0   /* 1 = right turns the view left */
#define ENH_CAMERA_INVERT_Y 0   /* 1 = up looks down */
