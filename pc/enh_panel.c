/* Vagrant Story Enhanced: the settings panel, over the held game (documentation/50). The rows, words, order and buttons are the ones all our projects share; the code is this project's own.
 * It shows the settings catalog of the base (ui/ui_settings.h), draws itself into a picture (384 x 256 dots, enlarged by whole numbers) and knows nothing of the game or the graphics card.
 * Opened by enhanced.c (Select + Start, Select + L3, Escape) and by the game's own menus; dev_rpc.c holds the game while it is open; savestate_notice.cpp shows the picture. */
#include "ui/ui_settings.h"
#include "display_confirm.h"
#include "quit_options.h"
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <SDL3/SDL_stdinc.h>
#include "../third_party/SDL3/src/render/SDL_render_debug_font.h" /* the 8 x 8 letters: public domain */
#include "enh_panel.h"

enum { W = 384, H = 256, LINE = 14, ROWS = 11, TOP = 27, LEFT = 24, RIGHT = W - 14, HELP_LINES = 3, HELP_COLS = 44, DEPTH = 5, PART_MS = 6000 };
/* the colours of the game's own menu: its night blue, the green of a chosen row, the gold of its pointer */
enum { BG = 0x07101F, STRIPE = 0x0B1628, TEXT = 0xE9E6DC, MID = 0x7C93A6, DIM = 0x56697C, TITLE = 0xE8C772, VALUE = 0x5CC4B4, ON = 0x8FE6D2, ALARM = 0xF08A5C, SHADOW = 0x01040A, FRAME = 0x2F6078, ROW = 0x14604F, SEL = 0xFFFFFF };

static struct { char page[72]; int row, half; } stack[DEPTH]; /* half: 1 the keyboard's, 2 the controller's side of the bindings */
int pc_enh_menu_open; /* 1 while the panel is up */
#define is_open pc_enh_menu_open
static int depth, armed, changed = 1, settings_changed, confirm_row;
static unsigned held, waiting; /* waiting: buttons that must be let go before they count */
static long long next_repeat, clock_ms, shown_ms; /* shown_ms: since when this row's help stands there */
static uint32_t dots[W * H], big[W * 8 * H * 8 / 4];
char pc_enh_panel_text[256]; /* what is shown: page|row|value (tests) */
int pc_enh_test_buttons; /* tests: pressed once (PC_ENH_PANEL_*) */
extern int pc_enh_menu_ok; /* enhanced.c, setting enh_menu_ok: 0 A/Cross accepts, 1 B/Circle does (the panel and the disc screen; the game's own menus have their own option) */
extern int pc_enh_menu_resume __attribute__((weak)); /* ui_settings.cpp: a row wants the menu gone */

enum { TOP_PAGE, TOP_VOLUME, TOP_RESET, TOP_RESUME, TOP_QUIT };
static const struct { const char* label; int what; const char* page; const char* help; } TOPS[] = {
    { "Picture", TOP_PAGE, "rood.options/display", "Window, smooth motion, brightness. Also the look, graphics and menus." },
    { "Widescreen", TOP_PAGE, "rood.options/widescreen", "The shape of the picture." },
    { "Accessibility", TOP_PAGE, "rood.options/accessibility", "Less flashing, larger text." },
    { "Volume", TOP_VOLUME, "master_volume", "How loud the game is." },
    { "Controls", TOP_PAGE, "rood.options/controls", "Sticks, keys and controller buttons." },
    { "Game options", TOP_PAGE, "rood.options/gameplay", "God mode, our changes to the fights, help and the game's own options." },
    { "Save states", TOP_PAGE, "rood.options/savestates", "Save and load the whole game at any moment." },
    { "Reset game", TOP_RESET, 0, "Back to the title screen." },
    { "Resume", TOP_RESUME, 0, "Close the settings and play on." },
    { "Quit game", TOP_QUIT, 0, "Close the game. Settings are saved." },
};
enum { TOP_COUNT = sizeof TOPS / sizeof *TOPS };

/* ---- the picture ---- */
static void box(int x, int y, int w, int h, uint32_t rgb)
{
    for (int j = y < 0 ? 0 : y; j < y + h && j < H; j++)
        for (int i = x < 0 ? 0 : x; i < x + w && i < W; i++)
            dots[j * W + i] = rgb;
}
static unsigned letter(const char** s) /* UTF-8 to the letters there are (Latin-1); capitals */
{
    unsigned c = (unsigned char)*(*s)++;
    if (c >= 0xC0) {
        unsigned n = c >= 0xE0 ? c & 15 : c & 31;
        while (((unsigned char)**s & 0xC0) == 0x80)
            n = n << 6 | ((unsigned char)*(*s)++ & 63);
        c = n < 256 ? n : n == 0x2019 ? '\'' : n == 0x2013 || n == 0x2212 ? '-' : n == 0xD7 ? 'x' : '?';
    }
    return (c >= 'a' && c <= 'z') || (c >= 0xE0 && c < 0xFF && c != 0xF7) ? c - 32 : c;
}
static int length(const char* s)
{
    int n = 0;
    while (*s)
        letter(&s), n++;
    return n;
}
static void write_at(int x, int y, const char* s, uint32_t rgb)
{
    for (; *s; x += 8) {
        unsigned c = letter(&s);
        if (c <= 32 || (c >= 127 && c <= 160))
            continue;
        const Uint8* g = SDL_RenderDebugTextFontData + ((c > 160 ? c - 34 : c) - 33) * 8;
        for (int pass = 0; pass < 2; pass++)
            for (int j = 0; j < 8; j++)
                for (int i = 0; i < 8; i++)
                    if (g[j] >> i & 1)
                        box(x + i + !pass, y + j + !pass, 1, 1, pass ? rgb : SHADOW);
    }
}
static void centred(int y, const char* s, uint32_t rgb) { write_at((W - length(s) * 8) / 2, y, s, rgb); }
/* `s` in lines of `cols` letters: `lines` of them from the `from`th on; how many it needs */
static int paragraph(int y, const char* s, int cols, int from, int lines, uint32_t rgb)
{
    int n = 0;
    while (*s) {
        const char *end = s, *p = s;
        for (int k = 0; *p && k <= cols; k++) {
            if (*p == ' ')
                end = p;
            letter(&p);
            if (!*p && k < cols)
                end = p;
        }
        if (end == s)
            end = p; /* one word longer than the line */
        if (n >= from && n < from + lines) {
            char line[256];
            snprintf(line, sizeof line, "%.*s", (int)(end - s), s);
            centred(y + (n - from) * 10, line, rgb);
        }
        n++;
        for (s = end; *s == ' ';)
            s++;
    }
    return n;
}

/* ---- rows ---- */
typedef struct {
    const char *label, *help;
    char value[96], reason[192];
    int kind; /* PC_UI_SET_*; -1 back; 100 + TOP_* */
    int enabled, on, bar;
} Item;
static int page_index(void) { return depth ? pc_ui_settings_page_index(stack[depth].page) : -1; }
/* Controls: the page of the bindings is shown as two, Keyboard and Controller; below Back stand the shortcuts, to be read. */
static const char BINDINGS[] = "rood.options/bindings";
static const struct { const char *what, *how; } CUTS[] = { { "Shortcuts", "" }, { "This menu", "Select + L3, Esc" }, { "Or hold", "Select + Start" }, { "Photo mode", "Select + D-pad up, F12" }, { "Save, load state", "F5, F9" } };
enum { CUT_COUNT = sizeof CUTS / sizeof *CUTS };
static int controls(void) { return depth && !strcmp(stack[depth].page, "rood.options/controls"); }
static int last(void) { return depth ? pc_ui_settings_rows(page_index()) + controls() : TOP_COUNT - 1; } /* Back */
static int count(void) { return last() + 1 + (controls() ? CUT_COUNT : 0); }
static int model_row(int i) { return controls() && i > 0 ? i - 1 : i; }
/* "South" and the like are the base's words; on the controller's side only that half of a binding is shown */
static int volume_row(int* page, int* row) { return pc_ui_settings_find("master_volume", page, row) == 1; }
static int item(int i, Item* o)
{
    static pc_ui_setting_row r[2]; /* (its strings are used until the next but one) */
    static int turn;
    pc_ui_setting_row* s = &r[turn ^= 1];
    memset(o, 0, sizeof *o);
    o->enabled = 1;
    if (!depth) {
        int page, row;
        o->label = TOPS[i].label, o->help = TOPS[i].help, o->kind = 100 + TOPS[i].what;
        if (TOPS[i].what == TOP_PAGE)
            snprintf(o->value, sizeof o->value, ">>"), o->enabled = pc_ui_settings_page_index(TOPS[i].page) >= 0;
        if (TOPS[i].what == TOP_VOLUME && (o->enabled = volume_row(&page, &row) && pc_ui_settings_row(page, row, s)) != 0) {
            o->bar = s->max > s->min ? (int)((s->number - s->min) / (s->max - s->min) * 100 + 0.5f) : 0;
            snprintf(o->value, sizeof o->value, "%s", s->value), o->enabled = s->enabled, snprintf(o->reason, sizeof o->reason, "%s", s->reason);
        }
        return 1;
    }
    if (i == last()) {
        o->label = "Back", o->help = "", o->kind = -1;
        return 1;
    }
    if (i > last()) {
        const int k = i - last() - 1;
        o->label = CUTS[k].what, o->help = "", o->kind = k ? PC_UI_SET_NOTE : PC_UI_SET_HEADER;
        snprintf(o->value, sizeof o->value, "%s", CUTS[k].how);
        return 1;
    }
    if (controls() && i < 2) {
        o->label = i ? "Controller" : "Keyboard", o->help = i ? "Every button of the game, on your controller." : "Every button of the game, on the keyboard.", o->kind = PC_UI_SET_LINK;
        snprintf(o->value, sizeof o->value, ">>");
        return 1;
    }
    if (!pc_ui_settings_row(page_index(), model_row(i), s))
        return 0;
    o->label = s->label ? s->label : "", o->help = s->help ? s->help : "", o->kind = s->kind, o->enabled = s->enabled;
    snprintf(o->reason, sizeof o->reason, "%s", s->reason);
    snprintf(o->value, sizeof o->value, "%s", s->kind == PC_UI_SET_LINK ? ">>" : s->kind == PC_UI_SET_ACTION || s->kind == PC_UI_SET_HEADER || s->kind == PC_UI_SET_NOTE ? "" : s->value);
    if (s->kind == PC_UI_SET_BINDING && stack[depth].half)
        snprintf(o->value, sizeof o->value, "%s", stack[depth].half == 1 ? s->keys : s->pad);
    if (s->kind == PC_UI_SET_BINDING) { /* (the base says "Circle to change."; here it is the button that accepts) */
        static char help[2][256];
        const char* end = strstr(o->help, "Circle to change.");
        const int basic = end && end - o->help < 60; /* one of the game's own buttons */
        snprintf(help[turn], sizeof help[turn], "%.*s%s", basic ? 0 : end ? (int)(end - o->help) : 200, o->help, stack[depth].half == 1 ? "OK, then the new key." : "OK, then the new button.");
        o->help = help[turn];
    }
    for (char* c = o->value; *c; c++)
        if (*c == '_')
            *c = ' '; /* (names of a plugin's choices) */
    if (s->id && !strcmp(s->id, "bind_reset"))
        o->label = "Standard buttons", o->help = "Every key and every controller button back to its default.";
    o->on = s->kind == PC_UI_SET_TOGGLE ? 1 + (s->index > 0) : 0;
    return 1;
}
static int steps(const Item* o) { return o->kind == PC_UI_SET_CHOICE || o->kind == PC_UI_SET_TOGGLE || o->kind == PC_UI_SET_SLIDER || o->kind == 100 + TOP_VOLUME; }
static int stands(int i) { Item o; return item(i, &o) && o.kind != PC_UI_SET_HEADER && o.kind != PC_UI_SET_NOTE; }
static void settle(void) /* rows come and go with other settings */
{
    int n = count(), *row = &stack[depth].row;
    if (depth && page_index() < 0) { /* its plugin is gone */
        depth = 0;
        return;
    }
    if (*row >= n)
        *row = n - 1;
    for (int k = 0; k < n && !stands(*row); k++)
        *row = (*row + 1) % n;
}
static int twice(const Item* o) /* what cannot be taken back is pressed twice */
{
    int page = page_index();
    pc_ui_setting_row r;
    return o->kind == 100 + TOP_RESET || o->kind == 100 + TOP_QUIT
        || (o->kind == PC_UI_SET_ACTION && page >= 0 && pc_ui_settings_row(page, model_row(stack[depth].row), &r) && (!strcmp(r.id, "bind_reset") || !strcmp(r.id, "state_load") || !strcmp(r.id, "state_save")));
}

static const char* foot(void) { return pc_enh_menu_ok ? "B/Circle OK   A/Cross back" : "A/Cross OK   B/Circle back"; }
static const char* title(void)
{
    const char* t = !depth ? "Settings" : stack[depth].half ? stack[depth].half == 1 ? "Keyboard" : "Controller" : pc_ui_settings_page_title(page_index());
    return t ? t : "";
}
static void draw(void)
{
    Item o, now = { 0 };
    char text[160];
    int n = count(), row = stack[depth].row, first = row < ROWS - 1 || n <= ROWS ? 0 : row + 2 - ROWS;
    if (row == last()) /* (what stands below it can be read then) */
        first = n > ROWS ? n - ROWS : 0;
    if (first > n - ROWS)
        first = n > ROWS ? n - ROWS : 0;
    for (int y = 0; y < H; y++)
        box(0, y, W, 1, y & 1 ? STRIPE : BG);
    box(0, 0, W, 2, FRAME), box(0, H - 2, W, 2, FRAME), box(0, 0, 2, H, FRAME), box(W - 2, 0, 2, H, FRAME);
    box(4, 21, W - 8, 1, FRAME), box(4, 185, W - 8, 1, FRAME);
    if (pc_ui_settings_capture_button() >= 0) {
        const char* note = pc_ui_settings_capture_note();
        centred(9, title(), TITLE), centred(84, stack[depth].half == 1 ? "Press the key" : "Press the button", TEXT), centred(100, "for this action", TEXT);
        paragraph(192, note && *note ? note : "Esc keeps it as it is.", HELP_COLS, 0, HELP_LINES, note && *note ? ALARM : TITLE);
        snprintf(pc_enh_panel_text, sizeof pc_enh_panel_text, "CAPTURE||");
        return;
    }
    if (pc_display_confirm_pending()) {
        centred(9, "Picture", TITLE), centred(64, "Keep these settings?", TEXT);
        for (int i = 0; i < 2; i++) {
            const char* word = i ? "Back to before" : "Keep";
            if (i == confirm_row)
                box(80, 92 + i * LINE, W - 160, LINE, ROW);
            centred(95 + i * LINE, word, i == confirm_row ? SEL : TEXT);
        }
        snprintf(text, sizeof text, "Without an answer: back in %d seconds", (int)(pc_display_confirm_remaining() + 0.99));
        centred(192, text, TITLE), centred(243, foot(), DIM);
        snprintf(pc_enh_panel_text, sizeof pc_enh_panel_text, "KEEP?|%d|", confirm_row);
        return;
    }
    centred(9, title(), TITLE);
    for (int i = first; i < n && i < first + ROWS; i++) {
        int y = TOP + (i - first) * LINE, sel = i == row, v;
        if (!item(i, &o))
            break;
        if (sel)
            now = o, box(5, y, W - 10, LINE, ROW);
        if (o.kind == PC_UI_SET_HEADER || o.kind == PC_UI_SET_NOTE) {
            write_at(i > last() && o.kind == PC_UI_SET_NOTE ? LEFT : LEFT - 8, y + 3, o.label, i > last() && o.kind == PC_UI_SET_NOTE ? MID : VALUE);
            write_at(RIGHT - length(o.value) * 8, y + 3, o.value, MID);
            continue;
        }
        uint32_t off = sel ? 0x9DB4B0 : DIM, ink = !o.enabled ? off : sel ? SEL : TEXT, val = !o.enabled ? off : o.on == 2 ? ON : o.on == 1 ? (sel ? TEXT : MID) : sel ? SEL : VALUE;
        if (sel)
            for (int k = 0; k < 4; k++)
                box(LEFT - 12 + k, y + 3 + k, 1, 8 - 2 * k, TITLE);
        write_at(LEFT, y + 3, o.label, ink);
        if (sel && armed) {
            write_at(RIGHT - 11 * 8, y + 3, "Press again", ALARM);
            continue;
        }
        v = length(o.value);
        if (v * 8 + length(o.label) * 8 + 40 > RIGHT - LEFT) { /* a long value: shortened, whole in the help */
            const char* p = o.value;
            int room = (RIGHT - LEFT - 40) / 8 - length(o.label) - 2;
            for (int k = 0; k < room && *p; k++)
                letter(&p);
            snprintf((char*)p, sizeof o.value - (size_t)(p - o.value), "..");
            v = length(o.value);
        }
        if (o.kind == 100 + TOP_VOLUME) {
            int bx = RIGHT - 152;
            box(bx, y + 3, 98, 8, sel ? SEL : FRAME), box(bx + 1, y + 4, 96, 6, BG);
            for (int k = 0; k < 16; k++)
                if (o.bar * 16 > k * 100)
                    box(bx + 2 + k * 6, y + 5, 5, 4, val);
        }
        if (sel && steps(&o) && o.enabled && o.kind != 100 + TOP_VOLUME) {
            write_at(RIGHT - 8, y + 3, ">", VALUE), write_at(RIGHT - 32 - v * 8, y + 3, "<", VALUE);
            write_at(RIGHT - 16 - v * 8, y + 3, o.value, val);
        } else
            write_at(RIGHT - v * 8, y + 3, o.value, val);
    }
    if (n > ROWS) { /* where the rows shown stand */
        int h = ROWS * LINE;
        box(W - 7, TOP, 2, h, DIM), box(W - 7, TOP + h * first / n, 2, h * ROWS / n, TITLE);
    }
    if (now.label) {
        int why = *now.reason != 0;
        const char* line = armed ? "Press again to do it, or move to leave it." : why ? now.reason : now.help;
        /* a text longer than the room comes in parts, each long enough to be read */
        int parts = (paragraph(0, line, HELP_COLS, 0, 0, 0) + HELP_LINES - 1) / HELP_LINES, part = parts > 1 ? (int)((clock_ms - shown_ms) / PART_MS % parts) : 0;
        paragraph(191, line, HELP_COLS, part * HELP_LINES, HELP_LINES, armed || why ? ALARM : TITLE);
        if (parts > 1)
            snprintf(text, sizeof text, "%d/%d", part + 1, parts), write_at(RIGHT - 24, 243, text, DIM);
        const char* t = !depth ? "settings" : stack[depth].half ? title() : pc_ui_settings_page_id(page_index());
        snprintf(pc_enh_panel_text, sizeof pc_enh_panel_text, "%s|%s|%s", t ? t : "", now.label, now.value);
    }
    centred(233, "Up/Down move   Left/Right set", DIM);
    centred(243, foot(), DIM);
}

/* ---- what the buttons do ---- */
int pc_enh_panel_is_open(void) { return is_open; }
int pc_enh_panel_take_change(void)
{
    int c = settings_changed;
    settings_changed = 0;
    return c;
}
const char* pc_enh_panel_state(void) { return pc_enh_panel_text; }
void pc_enh_panel_open(void)
{
    if (is_open)
        return;
    is_open = changed = 1;
    depth = armed = confirm_row = 0;
    stack[0].row = 0;
    waiting = ~0u, held = 0;
}
void pc_enh_panel_close(void)
{
    if (!is_open)
        return;
    if (pc_ui_settings_capture_button() >= 0)
        pc_ui_settings_capture_done(-1, 0);
    if (pc_display_confirm_pending())
        pc_display_confirm_revert();
    pc_ui_settings_flush();
    is_open = 0;
}
static void enter(const char* id, int half)
{
    int page = pc_ui_settings_page_index(id);
    if (page < 0 || depth + 1 >= DEPTH)
        return;
    depth++;
    snprintf(stack[depth].page, sizeof stack[depth].page, "%s", id);
    stack[depth].row = 0, stack[depth].half = half;
}
static void step(int by)
{
    int page = page_index(), row = stack[depth].row;
    Item o;
    if (!item(row, &o) || !steps(&o) || !o.enabled || (o.kind == 100 + TOP_VOLUME && !volume_row(&page, &row)))
        return;
    settings_changed |= pc_ui_settings_change(page, depth ? model_row(row) : row, by);
}
static void ok(void)
{
    int page = page_index(), row = stack[depth].row;
    Item o;
    if (!item(row, &o))
        return;
    if (o.kind == -1) {
        depth--;
        return;
    }
    if (!o.enabled)
        return;
    if (twice(&o) && !armed) {
        armed = 1;
        return;
    }
    armed = 0;
    switch (o.kind) {
    case 100 + TOP_PAGE: enter(TOPS[row].page, 0); return;
    case 100 + TOP_VOLUME: return;
    case 100 + TOP_RESUME: pc_enh_panel_close(); return;
    case 100 + TOP_RESET:
        pc_enh_panel_close();
        pc_quit_now(PC_QUIT_TITLE);
        return;
    case 100 + TOP_QUIT:
        pc_enh_panel_close();
        pc_quit_now(PC_QUIT_DESKTOP);
        return;
    case PC_UI_SET_LINK: {
        if (controls() && row < 2) {
            enter(BINDINGS, row + 1);
            return;
        }
        int to = pc_ui_settings_link(page, model_row(row));
        const char* id = to >= 0 ? pc_ui_settings_page_id(to) : 0;
        if (id)
            enter(id, 0);
        return;
    }
    case PC_UI_SET_ACTION:
    case PC_UI_SET_BINDING:
        if (&pc_enh_menu_resume)
            pc_enh_menu_resume = 0;
        settings_changed |= pc_ui_settings_activate(page, model_row(row));
        if (&pc_enh_menu_resume && pc_enh_menu_resume)
            pc_enh_menu_resume = 0, pc_enh_panel_close();
        return;
    case PC_UI_SET_CHOICE:
    case PC_UI_SET_TOGGLE: step(1); return;
    default: return;
    }
}
static void press(unsigned b)
{
    int n;
    changed = 1, shown_ms = clock_ms;
    if (pc_ui_settings_capture_button() >= 0)
        return; /* boot_window.c takes it */
    if (pc_display_confirm_pending()) {
        if (b & (PC_ENH_PANEL_UP | PC_ENH_PANEL_DOWN))
            confirm_row ^= 1;
        else if (b & PC_ENH_PANEL_OK)
            confirm_row ? pc_display_confirm_revert() : pc_display_confirm_keep();
        else if (b & PC_ENH_PANEL_BACK)
            pc_display_confirm_revert();
        return;
    }
    confirm_row = 0;
    settle();
    n = count();
    if (b & (PC_ENH_PANEL_UP | PC_ENH_PANEL_DOWN)) {
        int by = b & PC_ENH_PANEL_UP ? n - 1 : 1, *row = &stack[depth].row;
        armed = 0;
        do
            *row = (*row + by) % n;
        while (!stands(*row));
    } else if (b & PC_ENH_PANEL_LEFT)
        armed = 0, step(-1);
    else if (b & PC_ENH_PANEL_RIGHT)
        armed = 0, step(1);
    else if (b & PC_ENH_PANEL_OK)
        ok();
    else if (b & PC_ENH_PANEL_BACK) {
        if (armed)
            armed = 0;
        else if (depth)
            depth--;
        else
            pc_enh_panel_close();
    } else if (b & PC_ENH_PANEL_CLOSE)
        pc_enh_panel_close();
    if (is_open)
        settle();
}
/* Once a redraw, with the buttons held now (keys, pad and stick as one word: one push is one step) and a clock in milliseconds. */
void pc_enh_panel_tick(unsigned now, long long ms)
{
    const unsigned ways = PC_ENH_PANEL_UP | PC_ENH_PANEL_DOWN | PC_ENH_PANEL_LEFT | PC_ENH_PANEL_RIGHT;
    int busy = pc_ui_settings_capture_button() >= 0 || pc_display_confirm_pending();
    static int ok_was, busy_was;
    if (!is_open)
        return;
    clock_ms = ms;
    /* A/Cross and B/Circle by the option; turned round while one is held, that press is over */
    if (ok_was != pc_enh_menu_ok)
        ok_was = pc_enh_menu_ok, waiting = ~0u, changed = 1;
    if (now & PC_ENH_PANEL_SOUTH)
        now |= pc_enh_menu_ok ? PC_ENH_PANEL_BACK : PC_ENH_PANEL_OK;
    if (now & PC_ENH_PANEL_EAST)
        now |= pc_enh_menu_ok ? PC_ENH_PANEL_OK : PC_ENH_PANEL_BACK;
    now &= ~(unsigned)(PC_ENH_PANEL_SOUTH | PC_ENH_PANEL_EAST);
    if (pc_ui_settings_capture_button() >= 0)
        waiting = ~0u; /* what is pressed for the binding is not the panel's */
    else
        waiting &= now;
    now &= ~waiting;
    unsigned fresh = now & ~held;
    held = now;
    if (pc_enh_test_buttons)
        fresh |= (unsigned)pc_enh_test_buttons, pc_enh_test_buttons = 0;
    if (fresh) {
        next_repeat = ms + 400;
        press(fresh & (~fresh + 1u)); /* (one at a time) */
    } else if ((held & ways) && ms >= next_repeat) {
        next_repeat = ms + 90;
        press(held & ways & (~(held & ways) + 1u));
    }
    if (busy || busy_was)
        changed = 1; /* (the seconds run; and the question goes as soon as it is answered) */
    busy_was = busy;
}
/* The picture for a window of w x h, its size, and whether it is another than last time. */
const uint32_t* pc_enh_panel_picture(int w, int h, int* pw, int* ph, int* fresh)
{
    static int k, drawn_ms;
    int s = w / W < h / H ? w / W : h / H;
    s = s < 1 ? 1 : s > 4 ? 4 : s;
    *fresh = changed || s != k || (int)(clock_ms / 1000) != drawn_ms; /* (once a second in any case: a value may change by itself) */
    *pw = W * s, *ph = H * s;
    if (*fresh) {
        changed = 0, k = s, drawn_ms = (int)(clock_ms / 1000);
        settle();
        draw();
        for (int y = 0; y < H * s; y++)
            for (int x = 0; x < W * s; x++) {
                uint32_t c = dots[y / s * W + x / s]; /* 0xRRGGBB to R, G, B, A in memory */
                big[y * W * s + x] = 0xFF000000u | (c & 255) << 16 | (c & 0xFF00) | c >> 16;
            }
    }
    return big;
}
