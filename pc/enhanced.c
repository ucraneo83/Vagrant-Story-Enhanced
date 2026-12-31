/* Vagrant Story Enhanced: the balance changes' settings (settings.cfg enh_*, Options > Enhanced balance; all on by default, 0 = the
 * original), their data and what the menus and the tests read. The rules are in game/battle/enhanced.zig. The numbers are those of
 * the PlayStation patch (psx/enh/config.h of the Vagrant Story Enhanced project), which documents why. */
#include <stdio.h>
#include <string.h>

int pc_enh_damage_floor = 1; /* Ashley's physical hits: at least 10% of attack power */
int pc_enh_spell_floor = 1;  /* the same for his attack spells */
int pc_enh_risk = 1;         /* 20% less RISK for his attacks and abilities */
int pc_enh_chain = 1;        /* wider chain timing window */
int pc_enh_break_arts = 1;   /* cheaper and stronger Break Arts */
int pc_enh_wear = 1;         /* 25% less weapon wear */
int pc_enh_pp_drain = 1;     /* Phantom Points of the drawn weapon and shield drain half as fast */

/* Options > Enhanced help */
int pc_enh_hint = 1;       /* the targeting sphere says why a hit is weak */
int pc_enh_switch = 1;     /* L2 held: R1 / L1 choose a carried weapon, letting go equips it */
int pc_enh_chain_text = 1; /* SAME BUTTON!, and early / late in clearer colors */
int pc_enh_compare = 1;    /* the original-style equip lists compare the highlighted item with the one worn */
int pc_enh_craft = 1;      /* the original-style workshop shows the result while the second item is chosen */

int pc_enh_fine_scale = 1; /* with small_light: the picture is enlarged along its edges (downsample.glsl) */
int pc_enh_reduced_flash = 0; /* Accessibility: no large part of the picture brightens quickly (vk_present.c); never on by itself */
int pc_enh_menu_ok = 0; /* Controls: Menu accepts: 0 A/Cross, 1 B/Circle, in the settings and on the disc screen (enh_panel.c) */
int pc_enh_god = 0; /* Game options: God mode, for test runs: Ashley loses no HP and cannot die (enhanced.zig); never on by itself */
int pc_enh_small_light = 0, pc_enh_small_light_percent = 125; /* the light at the 3D picture's size, not the window's (vk_present.c); its lines, percent of the 3D picture's */
int pc_enh_small_copy = 1; /* the pictures kept for the smooth motion: only what changed is copied (vk_hw.c); 0: whole, as the base does */
int pc_enh_menu_art = 1; /* the modern menus in the game's own artwork (ui/ui_art.cpp); 0: the base's plain look */
int pc_enh_camera_tilt = 1; /* the right stick up / down looks up / down (the base: zooms) */
int pc_enh_soft_light = 0; /* translucent effects add as light (the base look modern: paler, and slower); off: as the PlayStation adds (since build 13, documentation/35) */

/* The last hit computed: attack less defense, attack, damage type, affinity (enhanced.zig; the hint asks what it would be without a cause) */
int pc_enh_last[4];
/* "HP <damage>/<chance>%" with the game's print codes, then room for the hint (enhanced.zig; the game keeps a pointer to it) */
unsigned char pc_enh_hint_line[64] = { 0x11, 0x19, 0x8F, 0xFE, 0, 0xA1, 0xFE, 1, 0x94, 0x8F, 0x8F, 0xE7 };

/* Hundredths of a point saved but not yet given (the amounts are too small to round each time) */
int pc_enh_risk_carry, pc_enh_wear_carry, pc_enh_pp_carry;

/* Break Arts are actions 184..223: ten weapon classes of four. HP by tier, and the first strike's power in steps of 10% */
const int pc_enh_art_costs[4] = { 20, 30, 40, 55 };
const int pc_enh_art_power[40] = {
    2, 3, 2, 7, /* dagger */ 2, 3, 5, 7, /* sword */ 2, 3, 2, 7, /* great sword */ 2, 3, 5, 7, /* axe, mace */
    2, 3, 5, 7, /* great axe */ 2, 3, 5, 7, /* staff */ 2, 3, 2, 4, /* heavy mace */ 2, 3, 5, 7, /* polearm */
    1, 2, 2, 4, /* crossbow */ 3, 4, 3, 9 /* bare hands */
};
/* Chain window by the original's (0..10); the game steps by 2 */
const int pc_enh_chain_window[11] = { 0, 1, 2, 3, 4, 6, 6, 8, 10, 10, 10 };

/* The price Ashley pays for action `id`, for the menus; `stock` is the action's own */
int pc_enh_action_cost(int id, int stock)
{
    return pc_enh_break_arts && id >= 184 && id < 224 ? pc_enh_art_costs[(id - 184) % 4] : stock;
}

/* Tests (RPC enh_probe): runs a file of recorded cases (tests/pc_cases.py) through the game's own functions */
#define RECORD 4892
extern int pc_enh_probe(const void* record, int* out) __attribute__((weak));
static int* const switches[8] = { &pc_enh_damage_floor, &pc_enh_spell_floor, &pc_enh_risk, &pc_enh_chain, &pc_enh_break_arts, &pc_enh_wear,
    &pc_enh_pp_drain, &pc_enh_hint };
int pc_enh_run_cases(const char* in, const char* out)
{
    static _Alignas(8) unsigned char record[RECORD];
    FILE *f = fopen(in, "rb"), *g = f ? fopen(out, "wb") : NULL;
    int n = 0, saved[8], mask, result[14];
    if (!g || !pc_enh_probe) {
        if (f) fclose(f);
        if (g) fclose(g);
        return -1;
    }
    for (int i = 0; i < 8; i++) saved[i] = *switches[i];
    pc_enh_risk_carry = pc_enh_wear_carry = pc_enh_pp_carry = 0;
    while (fread(record, RECORD, 1, f) == 1) {
        for (int pass = 0; pass < 2; pass++) { /* the original, then ours */
            memcpy(&mask, record + 4, 4);
            for (int i = 0; i < 8; i++) *switches[i] = pass ? mask >> i & 1 : 0;
            memset(result, 0, sizeof result);
            if (!pc_enh_probe(record, result)) n = -2;
            fwrite(result, sizeof result, 1, g);
        }
        if (n < 0) break;
        n++;
    }
    for (int i = 0; i < 8; i++) *switches[i] = saved[i];
    fclose(f);
    fclose(g);
    return n;
}

#if defined(__linux__) && defined(__x86_64__)
/* Six float functions got a new version in the C library of 2026: with our own, the program also starts on older systems (Steam Deck). */
#include <math.h>
#include <xmmintrin.h>
float acosf(float x) { return (float)acos(x); }
float asinf(float x) { return (float)asin(x); }
float atan2f(float y, float x) { return (float)atan2(y, x); }
float log10f(float x) { return (float)log10(x); }
float remainderf(float x, float y) /* (remainder is new too: the processor's own, exact) */
{
    long double r = x, d = y;
    unsigned short status;
    do
        __asm__("fprem1\n\tfnstsw %1" : "+t"(r), "=a"(status) : "u"(d));
    while (status & 0x400); /* not finished yet */
    return (float)r;
}
float sqrtf(float x) { return _mm_cvtss_f32(_mm_sqrt_ss(_mm_set_ss(x))); }
#endif

/* ---- the title screen says how to open the menu, and the game can be left from there (user's rule of 30 December 2026). Drawn by savestate_notice.cpp, below the copyright. */
#include <time.h>
extern int pc_quit_ask(int to) __attribute__((weak));                             /* quit_options.c; 2: to the desktop */
extern void pc_enh_button_word(int button, char* out, int size) __attribute__((weak)); /* boot_gamepad.c: its name on what the player holds */
extern int pc_game_phase __attribute__((weak)), pc_title_input_ready __attribute__((weak)); /* boot_runtime.c: 1 the title; its menu takes input */
extern int vs_main_buttonsState __attribute__((weak));
static double title_held; /* since when Select is held; -1: done */
static double title_clock(void)
{
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    return t.tv_sec + t.tv_nsec * 1e-9;
}
/* The settings' shortcut, the same in all our projects: Select + Start, or Select + L3, held for a quarter of a second (Escape: boot_window.c). It works wherever the game reads its buttons: title, films,
 * scenes, field, fights, menus. `pad` is what the game is about to see; the shortcut's buttons are taken out of it until all are let go. */
int pc_enh_chord_pad; /* boot_gamepad.c: the shortcut as it is on the pad, however the game's buttons are bound */
extern void pc_enh_panel_open(void);
extern int pc_enh_pad_there(void) __attribute__((weak)); /* boot_gamepad.c */
unsigned pc_enh_settings_buttons(unsigned pad)
{
    enum { SELECT = 0x100, L3 = 0x200, START = 0x800, SHOULDERS = 0xF };
    static int held, kept;
    const int chord = pc_enh_chord_pad || ((pad & SELECT) && (pad & (START | L3)) && !(pad & SHOULDERS)); /* (with the shoulders it is the game's own reset) */
    kept = chord || (kept && (pad & (SELECT | START | L3)));
    held = chord ? held + 1 : 0;
    if (held == 15)
        pc_enh_panel_open();
    return kept ? pad & ~(unsigned)(SELECT | START | L3) : pad;
}
/* The two lines, while the title menu is up; 0: none. */
int pc_enh_title_hint(char* menu, char* leave, int size)
{
    char back[32] = "Select";
    if (!&pc_game_phase || pc_game_phase != 1 || !&pc_title_input_ready || !pc_title_input_ready || !&vs_main_buttonsState) {
        title_held = 0;
        return 0;
    }
    /* (looked at here, with every picture shown: the title draws its menu only when something in it moves) */
    if ((vs_main_buttonsState & 0xFFFF) != 0x100) /* Select, alone */
        title_held = 0;
    else if (!title_held)
        title_held = title_clock();
    else if (title_held > 0 && title_clock() - title_held > 1.2 && pc_quit_ask) {
        title_held = -1;
        pc_quit_ask(2);
    }
    if (pc_enh_button_word)
        pc_enh_button_word(8, back, sizeof back);
    snprintf(menu, (size_t)size, "Menu: %s", pc_enh_pad_there && pc_enh_pad_there() ? "hold Select + Start" : "Esc");
    snprintf(leave, (size_t)size, title_held > 0 ? "Quit game: keep holding %s ..." : "Quit game: hold %s", back);
    return 1;
}
