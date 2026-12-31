/* The settings panel (pc/enh_panel.c) with the program's real settings and pages, without the game: walks it as a player does, writes pictures, and lists every text that does not fit. Built and run by panel_test.sh. */
#include "../src/enh_panel.h"
#include "ui/ui_settings.h"
#include "display_confirm.h"
#include <stdio.h>
#include <string.h>
#include <stdlib.h>
extern int pc_enh_reduced_flash, pc_enh_god, pc_enh_test_buttons, pc_enh_menu_ok;
int pc_vk_active = 1; /* (Reduced flashing asks for it) */
static int quit_to, bad;
int pc_quit_now(int to) { quit_to = to; return 1; }
static long long now;
static const char* out;
static void hold(unsigned b, int ms) { for (int t = 0; t < ms; t += 16) pc_enh_panel_tick(b, now += 16); pc_enh_panel_tick(0, now += 16); }
static void tap(unsigned b) { hold(b, 60); }
static void check(const char* what, int ok) { bad += !ok; printf("%s %s", what, ok ? "ok\n" : "WRONG: "); if (!ok) printf("%s\n", pc_enh_panel_state()); }
static void pic(const char* name)
{
    int w, h, fresh; const uint32_t* p = pc_enh_panel_picture(1280, 800, &w, &h, &fresh); char path[512]; snprintf(path, sizeof path, "%s/%s.ppm", out, name);
    FILE* f = fopen(path, "wb"); if (!f) exit(9); fprintf(f, "P6 %d %d 255\n", w, h); for (int i = 0; i < w * h; i++) fwrite(&p[i], 1, 3, f); fclose(f);
}
static int at(const char* start) { int w, h, f; now += 1100; pc_enh_panel_tick(0, now); pc_enh_panel_picture(1280, 800, &w, &h, &f); return !strncmp(pc_enh_panel_state(), start, strlen(start)); }
static int go(const char* label) { char want[128]; for (int i = 0; i < 60; i++) { at(""); const char* bar = strchr(pc_enh_panel_state(), '|'); snprintf(want, sizeof want, "|%s|", label); if (bar && !strncmp(bar, want, strlen(want))) return 1; tap(PC_ENH_PANEL_DOWN); } return 0; }
static int lines(const char* s, int cols) { int n = 0; while (*s) { int k = (int)strlen(s), e = k; if (k > cols) { e = cols; while (e > 0 && s[e] != ' ') e--; if (!e) e = cols; } n++; s += e; while (*s == ' ') s++; } return n; }
int main(int argc, char** argv)
{
    out = argc > 1 ? argv[1] : ".";
    static const char* const TOP[] = { "Picture", "Widescreen", "Accessibility", "Volume", "Controls", "Game options", "Save states", "Reset game", "Resume", "Quit game" };
    int wide = 0;
    for (int p = 0; p < pc_ui_settings_pages(); p++)
        for (int i = 0; i < pc_ui_settings_rows(p); i++) {
            pc_ui_setting_row r; if (!pc_ui_settings_row(p, i, &r)) continue;
            int most = (int)strlen(r.value), l = (int)strlen(r.label), n = r.help ? lines(r.help, 44) : 0; const char* longest = r.value;
            if (r.kind == PC_UI_SET_CHOICE) for (int c = 0; c < r.count; c++) { const char* name; if (pc_ui_settings_choice(p, i, c, &name, 0) && name && (int)strlen(name) > most) most = (int)strlen(name), longest = name; }
            if (r.kind != PC_UI_SET_LINK && r.kind != PC_UI_SET_NOTE && (l + most) * 8 + 40 > 346) printf("LONG ROW %s: %s = %s (%d)\n", pc_ui_settings_page_id(p), r.label, longest, l + most), wide++;
            if (n > 12) printf("LONG HELP %s: %s, %d lines, %d letters\n", pc_ui_settings_page_id(p), r.label, n, (int)strlen(r.help)), wide++; /* (more than four lines come in parts) */
        }
    printf("%d texts do not fit\n", wide);
    pc_enh_panel_open(); hold(PC_ENH_PANEL_OK, 300); check("a button held since before the opening does nothing", at("settings|Picture"));
    for (int i = 0; i < 10; i++) { char want[64]; snprintf(want, sizeof want, "settings|%s|", TOP[i]); check(want, at(want)); if (!i) pic("settings"); tap(PC_ENH_PANEL_DOWN); }
    check("after the last row the first", at("settings|Picture"));
    hold(PC_ENH_PANEL_DOWN | PC_ENH_PANEL_UP, 60); at(""); tap(PC_ENH_PANEL_BACK); check("back closes", !pc_enh_panel_is_open()); pc_enh_panel_open(); tap(0);
    static const struct { const char *top, *in; const char* name; } PAGES[] = { { "Picture", 0, "picture" }, { "Picture", "Graphics", "graphics" }, { "Picture", "Interface", "interface" }, { "Widescreen", 0, "widescreen" }, { "Accessibility", 0, "accessibility" },
        { "Controls", 0, "controls" }, { "Controls", "Keyboard", "keyboard" }, { "Controls", "Controller", "controller" }, { "Game options", 0, "gameoptions" }, { "Game options", "Enhanced balance", "balance" }, { "Game options", "Enhanced help", "help" }, { "Save states", 0, "savestates" } };
    for (unsigned i = 0; i < sizeof PAGES / sizeof *PAGES; i++) {
        check(PAGES[i].top, go(PAGES[i].top)); tap(PC_ENH_PANEL_OK); if (PAGES[i].in) { check(PAGES[i].in, go(PAGES[i].in)); tap(PC_ENH_PANEL_OK); } at(""); if (i == 1) for (int k = 0; k < 14; k++) tap(PC_ENH_PANEL_DOWN); at(""); pic(PAGES[i].name);
        check("  the last row is Back", go("Back")); tap(PC_ENH_PANEL_OK); if (PAGES[i].in) { char want[96]; snprintf(want, sizeof want, "|%s|", PAGES[i].in); at(""); check("  back on its row", strstr(pc_enh_panel_state(), want) != 0); tap(PC_ENH_PANEL_BACK); } check("  back in the first list", at("settings|"));
    }
    go("Accessibility"); tap(PC_ENH_PANEL_OK); go("Reduced flashing"); check("Reduced flashing is off", !pc_enh_reduced_flash); tap(PC_ENH_PANEL_RIGHT); check("  on", pc_enh_reduced_flash == 1 && pc_enh_panel_take_change() && !pc_enh_panel_take_change()); at(""); pic("flash_on"); tap(PC_ENH_PANEL_LEFT); check("  off", !pc_enh_reduced_flash); tap(PC_ENH_PANEL_BACK);
    go("Game options"); tap(PC_ENH_PANEL_OK); check("God mode is in Game options, off", go("God mode (testing)") && !pc_enh_god); tap(PC_ENH_PANEL_OK); check("  on", pc_enh_god == 1); tap(PC_ENH_PANEL_OK); tap(PC_ENH_PANEL_BACK);
    go("Controls"); tap(PC_ENH_PANEL_OK); at(""); { static const char* const C[] = { "Keyboard", "Controller", "Stick dead zone", "Menu accepts" }; for (int i = 0; i < 4; i++) { char w[64]; snprintf(w, sizeof w, "controls|%s|", C[i]); check(w, at(w)); if (i < 3) tap(PC_ENH_PANEL_DOWN); } }
    check("the button that accepts: A/Cross", at("controls|Menu accepts|A/Cross")); tap(PC_ENH_PANEL_SOUTH); check("  A/Cross sets B/Circle, once", pc_enh_menu_ok == 1 && at("controls|Menu accepts|B/Circle")); hold(PC_ENH_PANEL_EAST, 300); check("  B/Circle sets it back; held, it is not taken for back", pc_enh_menu_ok == 0 && at("controls|Menu accepts|A/Cross"));
    go("Back"); at(""); pic("controls_end"); tap(PC_ENH_PANEL_DOWN); check("below Back the shortcuts are only read: the first row again", at("controls|Keyboard")); tap(PC_ENH_PANEL_EAST); check("B/Circle goes back", at("settings|Controls"));
    pc_enh_menu_ok = 1; tap(0); tap(PC_ENH_PANEL_EAST); check("turned round: B/Circle opens", at("controls|Keyboard")); pic("swapped"); tap(PC_ENH_PANEL_SOUTH); check("  A/Cross goes back", at("settings|Controls")); pc_enh_menu_ok = 0; tap(0);
    go("Quit game"); tap(PC_ENH_PANEL_OK); check("Quit game asks for a second press", !quit_to && pc_enh_panel_is_open()); at(""); pic("quit"); tap(PC_ENH_PANEL_UP); tap(PC_ENH_PANEL_DOWN); tap(PC_ENH_PANEL_OK); check("  moving away forgets the first", !quit_to); tap(PC_ENH_PANEL_OK); check("  then it quits", quit_to == 2 && !pc_enh_panel_is_open());
    pc_enh_panel_open(); tap(0); go("Reset game"); tap(PC_ENH_PANEL_OK); tap(PC_ENH_PANEL_OK); check("Reset game the same", quit_to == 1 && !pc_enh_panel_is_open());
    pc_enh_panel_open(); tap(0); tap(PC_ENH_PANEL_DOWN | PC_ENH_PANEL_RIGHT); hold(PC_ENH_PANEL_DOWN, 200); check("a short hold is one step", at("settings|Accessibility")); hold(PC_ENH_PANEL_DOWN, 700); check("a long one goes on", !at("settings|Volume")); go("Resume"); tap(PC_ENH_PANEL_OK); check("Resume closes", !pc_enh_panel_is_open());
    printf(bad || wide ? "WRONG %d\n" : "all as expected\n", bad); return bad || wide;
}
