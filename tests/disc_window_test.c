/* The disc screen (pc/enh_disc_window.inc) drawn without a screen, into pictures to look at; and the message window's answers. Built and run by tests/disc_window_test.sh */
#include <SDL3/SDL.h>
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "../pc/enh_disc_window.inc"
static unsigned long long stamp = 1; static Uint64 change_at;
unsigned long long pc_enh_disc_stamp(void) { return change_at && SDL_GetTicks() > change_at ? stamp + 1 : stamp; }
static Uint32 press(void* u, SDL_TimerID id, Uint32 ms) { (void)id, (void)ms; SDL_Event e = { .type = (Uint32)(uintptr_t)u }; SDL_PushEvent(&e); return 0; }
static void picture(const char* name, int w, int h, const char* text, float part)
{
    SDL_Surface* s = SDL_CreateSurface(w, h, SDL_PIXELFORMAT_XRGB8888); disc_screen(s, text, part); SDL_SaveBMP(s, name); SDL_DestroySurface(s);
}
int main(void)
{
    static const char missing[] = "Your own disc is needed: Vagrant Story (USA), SLUS-01040.\n\nCopy it into the folder disks beside this program, as one .bin file or inside a zip.\n\nThis file is another one: some other game.bin (531,205,416 bytes)";
    static const char damaged[] = "The game's disc could not be used.\n\ndisks/Vagrant Story (USA) (a very long name of a zip file somebody downloaded).zip:\nit is not this game's disc, or it is damaged (its checksum is another one).";
    picture("deck_unpack.bmp", 1280, 800, "Unpacking the disc (only this once)", .42f); picture("deck_missing.bmp", 1280, 800, missing, -1); picture("window_join.bmp", 800, 500, "Putting the disc together (only this once)", .9f); picture("window_damaged.bmp", 800, 500, damaged, -1); picture("full_hd.bmp", 1920, 1080, "Checking the disc", .05f);
    int bad = 0; pc_enh_disc_shown = 0; bad += pc_enh_disc_message("x") != 0 || pc_enh_disc_progress("x", .5) != 1; printf("without a window: %s\n", bad ? "WRONG" : "ok"); pc_enh_disc_shown = 1;
    Uint32 kinds[] = { SDL_EVENT_KEY_DOWN, SDL_EVENT_GAMEPAD_BUTTON_DOWN, SDL_EVENT_MOUSE_BUTTON_DOWN, SDL_EVENT_QUIT };
    for (int i = 0; i < 4; i++) { bad += pc_enh_disc_progress("x", .5) != 1; SDL_AddTimer(200, press, (void*)(uintptr_t)kinds[i]); SDL_AddTimer(1000, press, (void*)(uintptr_t)kinds[i]); Uint64 t = SDL_GetTicks(); int r = pc_enh_disc_message("x"); t = SDL_GetTicks() - t; int ok = r == 0 && (kinds[i] == SDL_EVENT_QUIT ? t < 900 : t > 700 && t < 2500); bad += !ok; printf("event %x closes it after %d ms: %s\n", kinds[i], (int)t, ok ? "ok" : "WRONG"); pc_enh_disc_close(); }
    SDL_Delay(1300); change_at = SDL_GetTicks() + 1000; int again = pc_enh_disc_message("x"); bad += again != 1; printf("a file comes: looks again: %s\n", again == 1 ? "ok" : "WRONG"); pc_enh_disc_close(); pc_enh_disc_close(); bad += SDL_WasInit(SDL_INIT_VIDEO) != 0; puts(bad ? "WRONG" : "all as expected"); return bad != 0;
}
