/* A controller, plugged in by SDL itself, through the program's own controller code (boot_gamepad.c, boot_controller.c, enhanced.c): the settings' shortcut, what the game sees meanwhile, and the panel's buttons. Built and run by pad_panel_test.sh. */
#include <SDL3/SDL.h>
#include <stdio.h>
#include <string.h>
#include "boot_controller.h"
#include "enh_panel.h"
extern unsigned pc_enh_settings_buttons(unsigned), pc_enh_panel_pad(void); extern int pc_enh_chord_pad;
void pc_controller_init(void); void pc_controller_poll(void); unsigned pc_controller_buttons(void); void pc_controller_event(const SDL_Event*);
static int opened, bad; void pc_enh_panel_open(void) { opened++; }
static unsigned vsync; unsigned pc_vsync_count(void) { return vsync; }
int pc_rumble_strength = 100, pc_game_phase; static SDL_Joystick* joy; static unsigned seen; /* what the game saw, all together */
static void run(int polls) { for (int i = 0; i < polls; i++) { SDL_Event e; SDL_UpdateJoysticks(); while (SDL_PollEvent(&e)) pc_controller_event(&e); pc_controller_poll(); seen |= pc_enh_settings_buttons(pc_controller_buttons()); vsync++; } }
static void set(int b, int on) { SDL_SetJoystickVirtualButton(joy, b, on); }
static void axis(int a, int v) { SDL_SetJoystickVirtualAxis(joy, a, (Sint16)v); }
static void clear(void) { for (int i = 0; i < SDL_GAMEPAD_BUTTON_COUNT; i++) set(i, 0); for (int i = 0; i < 4; i++) axis(i, 0); axis(4, -32768), axis(5, -32768); run(40); opened = 0, seen = 0; }
static void is(const char* what, int ok) { bad += !ok; printf("%s %s (opened %d, seen %X, panel %X)\n", what, ok ? "ok" : "WRONG", opened, seen, pc_enh_panel_pad()); }
int main(void)
{
    enum { BACK = SDL_GAMEPAD_BUTTON_BACK, START = SDL_GAMEPAD_BUTTON_START, LS = SDL_GAMEPAD_BUTTON_LEFT_STICK, LB = SDL_GAMEPAD_BUTTON_LEFT_SHOULDER, UP = SDL_GAMEPAD_BUTTON_DPAD_UP };
    SDL_Init(SDL_INIT_GAMEPAD); SDL_VirtualJoystickDesc d; SDL_INIT_INTERFACE(&d); d.type = SDL_JOYSTICK_TYPE_GAMEPAD, d.naxes = SDL_GAMEPAD_AXIS_COUNT, d.nbuttons = SDL_GAMEPAD_BUTTON_COUNT, d.name = "Test pad"; SDL_JoystickID id = SDL_AttachVirtualJoystick(&d);
    pc_controller_init(); joy = SDL_OpenJoystick(id); clear(); set(SDL_GAMEPAD_BUTTON_SOUTH, 1); run(3); is("the pad is there: A is the game's Cross", seen == 0x40 && pc_enh_panel_pad() == PC_ENH_PANEL_SOUTH); clear();
    set(BACK, 1), run(2), set(START, 1), run(10); is("Select + Start, a moment", !opened && !seen); run(20); is("  held: opens, once; the game sees neither", opened == 1 && !(seen & 0x900)); set(START, 0), run(10), set(BACK, 0), run(40); is("  let go one after the other: the game sees nothing still", opened == 1 && !(seen & 0x900));
    clear(); set(START, 1), run(2), set(BACK, 1), run(30); is("Start first, then Select: opens", opened == 1 && !(seen & 0x100)); clear(); set(BACK, 1), set(LS, 1), run(30); is("Select + the left stick's click: opens", opened == 1 && !(seen & 0x300));
    clear(); set(BACK, 1), set(START, 1), set(LB, 1), run(40); is("with a shoulder button: not", !opened); clear(); set(BACK, 1), axis(SDL_GAMEPAD_AXIS_LEFT_TRIGGER, 32000), set(START, 1), run(40); is("with a trigger: not", !opened); clear(); set(BACK, 1), run(60), set(BACK, 0), run(20); is("Select alone still reaches the game", !opened && (seen & 0x100)); clear(); set(START, 1), run(30); is("Start alone too", !opened && (seen & 0x800));
    clear(); axis(1, -30000), run(2); is("the stick up", pc_enh_panel_pad() == PC_ENH_PANEL_UP); axis(1, -12000), run(2); is("  half way back: still the same push", pc_enh_panel_pad() == PC_ENH_PANEL_UP); axis(1, -5000), run(2); is("  back: over", !pc_enh_panel_pad()); axis(1, 26000), axis(0, 9000), run(2); is("down, not quite straight", pc_enh_panel_pad() == PC_ENH_PANEL_DOWN);
    clear(); axis(1, 30000), set(SDL_GAMEPAD_BUTTON_DPAD_DOWN, 1), run(2); is("the stick and the pad together: one push", pc_enh_panel_pad() == PC_ENH_PANEL_DOWN); clear(); set(SDL_GAMEPAD_BUTTON_EAST, 1), run(2); is("B/Circle", pc_enh_panel_pad() == PC_ENH_PANEL_EAST);
    clear(); int was = pc_bind_pad[4]; pc_bind_pad[4] = START; set(BACK, 1), set(START, 1), run(30); is("Start bound to the game's Triangle: opens, the game sees none", opened == 1 && !(seen & 0x910)); pc_bind_pad[4] = was;
    puts(bad ? "WRONG" : "all as expected"); return bad != 0;
}
