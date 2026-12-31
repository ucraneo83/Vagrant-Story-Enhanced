/* The disc screen (pc/enh_disc_window.inc) drawn without a screen, into pictures to look at; and the message window's answers. Built and run by tests/disc_window_test.sh */
#include <SDL3/SDL.h>
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "../pc/enh_disc_window.inc"
static unsigned long long stamp = 1; static Uint64 change_at;
unsigned long long pc_enh_disc_stamp(void) { return change_at && SDL_GetTicks() > change_at ? stamp + 1 : stamp; }
char pc_enh_disc_chosen[1024]; static int skip; int pc_enh_start_skip(int set) { if (set >= 0) skip = set; return skip; } static const char* missing_text = "x";
static SDL_Event queue[8]; static int queued, sent;
static Uint32 SDLCALL press(void* u, SDL_TimerID id, Uint32 ms) { (void)u, (void)id; if (sent < queued) SDL_PushEvent(&queue[sent++]); return sent < queued ? ms : 0; }
static SDL_Event key(SDL_Keycode k) { SDL_Event e = { .type = SDL_EVENT_KEY_DOWN }; e.key.key = k; return e; }
static SDL_Event button(int b) { SDL_Event e = { .type = SDL_EVENT_GAMEPAD_BUTTON_DOWN }; e.gbutton.button = (Uint8)b; return e; }
static SDL_Event stick(int v) { SDL_Event e = { .type = SDL_EVENT_GAMEPAD_AXIS_MOTION }; e.gaxis.axis = SDL_GAMEPAD_AXIS_LEFTY, e.gaxis.value = (Sint16)v; return e; }
static SDL_Event click(int row) { SDL_Event e = { .type = SDL_EVENT_MOUSE_BUTTON_DOWN }; e.button.x = disc_place[row].x + 9, e.button.y = disc_place[row].y + 9; return e; }
static int bad;
/* the screen with these presses, one every 150 ms from 800 ms on: what it answers */
static void answers(const char* what, int want, int n, const SDL_Event* e)
{
    memcpy(queue, e, sizeof *e * (size_t)n), queued = n, sent = 0; bad += pc_enh_disc_progress("x", .5) != 1; SDL_AddTimer(800, press, NULL); Uint64 t = SDL_GetTicks(); int r = pc_enh_disc_message(missing_text); t = SDL_GetTicks() - t;
    int ok = r == want && sent == n && t < 800 + 800 * (Uint64)n + 300; bad += !ok; printf("%s: %d after %d ms, %d of %d presses: %s\n", what, r, (int)t, sent, n, ok ? "ok" : "WRONG"); pc_enh_disc_close();
}
static void picture(const char* name, int w, int h, const char* text, float part)
{
    SDL_Surface* s = SDL_CreateSurface(w, h, SDL_PIXELFORMAT_XRGB8888); disc_screen(s, text, part); SDL_SaveBMP(s, name); SDL_DestroySurface(s);
}
int main(void)
{
    static const char missing[] = "Your own disc is needed: Vagrant Story (USA), SLUS-01040.\n\nChoose it here, as one .bin file or inside a zip, or copy it into the folder disks beside this program.\n\nThis file is another one: some other game.bin (531,205,416 bytes)";
    static const char damaged[] = "The game's disc could not be used.\n\ndisks/Vagrant Story (USA) (a very long name of a zip file somebody downloaded).zip:\nit is not this game's disc, or it is damaged (its checksum is another one).";
    disc_found = 1, disc_row = DISC_PLAY; picture("deck_start.bmp", 1280, 800, "Vagrant Story (USA), SLUS-01040\nThe disc is there.", -1); disc_skip = 1, disc_row = DISC_SKIP; picture("window_start.bmp", 800, 500, "Vagrant Story (USA), SLUS-01040\nThe disc is there.", -1); disc_found = disc_skip = 0, disc_row = DISC_CHOOSE; picture("deck_unpack.bmp", 1280, 800, "Unpacking the disc (only this once)", .42f); picture("deck_missing.bmp", 1280, 800, missing, -1); picture("window_join.bmp", 800, 500, "Putting the disc together (only this once)", .9f); picture("window_damaged.bmp", 800, 500, damaged, -1); picture("full_hd.bmp", 1920, 1080, "Checking the disc", .05f);
    pc_enh_disc_shown = 0; bad += pc_enh_disc_message("x") != 0 || pc_enh_disc_progress("x", .5) != 1; printf("without a window: %s\n", bad ? "WRONG" : "ok"); pc_enh_disc_shown = 1;
    const int S = SDL_GAMEPAD_BUTTON_SOUTH, E = SDL_GAMEPAD_BUTTON_EAST, D = SDL_GAMEPAD_BUTTON_DPAD_DOWN; SDL_setenv_unsafe("ROOD_SETTINGS", "none.cfg", 1);
    answers("Esc twice exits", 0, 2, (SDL_Event[]) { key(SDLK_ESCAPE), key(SDLK_ESCAPE) }); answers("arrows and Enter: Exit game", 0, 3, (SDL_Event[]) { key(SDLK_DOWN), key(SDLK_DOWN), key(SDLK_RETURN) }); answers("arrow and Enter: Play looks again", 1, 2, (SDL_Event[]) { key(SDLK_DOWN), key(SDLK_RETURN) });
    answers("B twice exits", 0, 2, (SDL_Event[]) { button(E), button(E) }); answers("down and A: Play", 1, 2, (SDL_Event[]) { button(D), button(S) }); answers("a trembling push of the stick is one row, then A: Play", 1, 5, (SDL_Event[]) { stick(19000), stick(17000), stick(19000), stick(100), button(S) });
    FILE* f = fopen("swap.cfg", "w"); fputs("vsync 1\nenh_menu_ok 1\n", f), fclose(f); SDL_setenv_unsafe("ROOD_SETTINGS", "swap.cfg", 1); answers("Menu accepts B: down and B: Play", 1, 2, (SDL_Event[]) { button(D), button(E) }); answers("  A twice exits", 0, 2, (SDL_Event[]) { button(S), button(S) }); remove("swap.cfg");
    answers("a click on Play", 1, 1, (SDL_Event[]) { click(DISC_PLAY) }); answers("a click on Exit game", 0, 1, (SDL_Event[]) { click(DISC_EXIT) }); answers("the window's close button", 0, 1, (SDL_Event[]) { { .type = SDL_EVENT_QUIT } });
    missing_text = NULL; pc_enh_disc_progress("x", .5); answers("with a disc: A plays", 2, 1, (SDL_Event[]) { button(S) }); answers("  B twice exits", 0, 2, (SDL_Event[]) { button(E), button(E) }); answers("  up to the box, A ticks it, down and A: Play", 2, 4, (SDL_Event[]) { button(SDL_GAMEPAD_BUTTON_DPAD_UP), button(S), button(D), button(S) }); bad += skip != 1; printf("  the box is kept: %s\n", skip == 1 ? "ok" : "WRONG");
    answers("  a click takes it away, a click plays", 2, 2, (SDL_Event[]) { click(DISC_SKIP), click(DISC_PLAY) }); bad += skip; printf("  off again: %s\n", !skip ? "ok" : "WRONG"); pc_enh_disc_shown = 0; bad += pc_enh_disc_message(NULL) != 2; pc_enh_disc_shown = 1;
    pc_enh_disc_progress("x", .5); change_at = SDL_GetTicks() + 1000; int again = pc_enh_disc_message("x"); bad += again != 1; printf("a file comes: looks again: %s\n", again == 1 ? "ok" : "WRONG"); pc_enh_disc_close(); pc_enh_disc_close(); bad += SDL_WasInit(SDL_INIT_VIDEO) != 0; puts(bad ? "WRONG" : "all as expected"); return bad != 0;
}
