/* Vagrant Story Enhanced: the disc screen (included by boot_window.c). enh_disc.c looks for the player's disc, checks or unpacks it before the game's own window is made; this is what the player sees meanwhile:
 * our own drawing of a disc, turning, with a bar; or an empty outline and what is wrong. No artwork, logo or trademark sign of anybody's. Drawn by the processor alone. tests/disc_window_test.c draws it without a screen. */
int pc_enh_disc_shown;
static SDL_Window* disc_window;
enum { DISC_PADS = 8 };
static SDL_Gamepad* disc_pads[DISC_PADS];

static int disc_open(void)
{
    const char* backend = getenv("ROOD_RENDERER");
    if (disc_window)
        return 1;
    if (!pc_enh_disc_shown || (backend && !strcmp(backend, "null")))
        return 0;
    SDL_SetHint(SDL_HINT_NO_SIGNAL_HANDLERS, "1");
    SDL_SetHint(SDL_HINT_VIDEO_WAYLAND_SCALE_TO_DISPLAY, "1");
    if (!SDL_Init(SDL_INIT_VIDEO))
        return 0;
    int w = 800, h = 500;
    const char* whole = getenv("ROOD_WINDOW_DESKTOP"); /* (play.sh: Gaming Mode does not always enlarge a window) */
    const SDL_DisplayMode* mode = SDL_GetDesktopDisplayMode(SDL_GetPrimaryDisplay());
    if (whole && *whole == '1' && mode && mode->w >= 640 && mode->h >= 480)
        w = mode->w, h = mode->h;
    disc_window = SDL_CreateWindow("Vagrant Story Enhanced", w, h, 0);
    return disc_window != NULL;
}
void pc_enh_disc_close(void)
{
    for (int i = 0; i < DISC_PADS; i++)
        if (disc_pads[i])
            SDL_CloseGamepad(disc_pads[i]), disc_pads[i] = NULL;
    if (SDL_WasInit(SDL_INIT_GAMEPAD))
        SDL_QuitSubSystem(SDL_INIT_GAMEPAD);
    if (!disc_window)
        return;
    SDL_DestroyWindow(disc_window), disc_window = NULL;
    SDL_QuitSubSystem(SDL_INIT_VIDEO);
}

/* The disc, `size` dots wide, turned by `turn` radians: the dark underside with its rings and the light on it; `empty`: only the outline of one. */
static void disc_draw(SDL_Surface* on, int cx, int cy, int size, float turn, int empty)
{
    SDL_Surface* s = SDL_CreateSurface(size, size, SDL_PIXELFORMAT_ARGB8888);
    if (!s)
        return;
    const float R = size / 2.0f - 1, soft = 1.0f / R;
    for (int y = 0; y < size; y++) {
        uint32_t* row = (uint32_t*)((uint8_t*)s->pixels + y * s->pitch);
        for (int x = 0; x < size; x++) {
            const float dx = (x + .5f - size / 2.0f) / R, dy = (y + .5f - size / 2.0f) / R, r = sqrtf(dx * dx + dy * dy);
            float a = 0, c[3] = { 0, 0, 0 };
#define EDGE(at) SDL_clamp(((at) - r) / soft + .5f, 0.0f, 1.0f) /* 1 inside the circle */
            if (empty) {
                a = SDL_max(EDGE(1.0f) - EDGE(.975f), EDGE(.15f) - EDGE(.125f)) * .8f;
                if (r > .5f && SDL_fmodf(SDL_atan2f(dy, dx) + 7.0f, .2618f) > .15f) /* (dashes) */
                    a = 0;
                c[0] = 120, c[1] = 130, c[2] = 140;
            } else {
                a = EDGE(1.0f) - EDGE(.125f);
                const float angle = SDL_atan2f(dy, dx), groove = .5f + .5f * SDL_sinf(r * R * 1.3f);
                c[0] = 20, c[1] = 18, c[2] = 30; /* nearly black, as this console's discs are underneath */
                if (r > .36f && r < .97f) {
                    /* the light: two fans opposite each other that stay where they are, and a mark that turns with the disc */
                    float fan = SDL_powf(SDL_fabsf(SDL_cosf(angle - .9f)), 14), low = SDL_powf(SDL_fabsf(SDL_cosf(angle + .5f)), 30) * .5f;
                    float hue = (r - .36f) / .61f * 5.2f + angle * .4f, glow = (fan + low) * (.8f + .2f * groove);
                    c[0] += glow * (90 + 90 * SDL_sinf(hue)), c[1] += glow * (80 + 80 * SDL_sinf(hue + 2.1f)), c[2] += glow * (110 + 100 * SDL_sinf(hue + 4.2f));
                    float mark = SDL_powf(SDL_max(SDL_cosf(angle - turn), 0), 60) * 46;
                    c[0] += mark, c[1] += mark, c[2] += mark * 1.2f;
                    c[0] += groove * 4, c[1] += groove * 4, c[2] += groove * 6;
                } else if (r >= .97f)
                    c[0] = c[1] = 58, c[2] = 72;
                else { /* the clear middle with its ring */
                    float ring = SDL_max(0, 1 - SDL_fabsf(r - .25f) / .02f);
                    a *= .55f + .3f * ring;
                    c[0] = c[1] = 96 + 60 * ring, c[2] = 116 + 60 * ring;
                }
            }
#undef EDGE
            row[x] = (uint32_t)(a * 255) << 24 | (uint32_t)SDL_clamp(c[0], 0, 255) << 16 | (uint32_t)SDL_clamp(c[1], 0, 255) << 8 | (uint32_t)SDL_clamp(c[2], 0, 255);
        }
    }
    const SDL_Rect to = { cx - size / 2, cy - size / 2, size, size };
    SDL_SetSurfaceBlendMode(s, SDL_BLENDMODE_BLEND);
    SDL_BlitSurface(s, NULL, on, &to);
    SDL_DestroySurface(s);
}
/* Words in lines of at most `wide` letters, each in the middle; returns the lines (r NULL: counts only). */
static int disc_words(SDL_Renderer* r, const char* text, float middle, float y, int wide)
{
    int lines = 0;
    while (*text) {
        int n = 0, cut = 0;
        while (text[n] && text[n] != '\n' && n < wide) {
            ++n;
            if (text[n] == ' ')
                cut = n;
        }
        if (!text[n] || text[n] == '\n' || text[n] == ' ' || !cut)
            cut = n;
        if (r && cut) {
            char line[200];
            SDL_strlcpy(line, text, SDL_min((size_t)cut + 1, sizeof line));
            SDL_RenderDebugText(r, middle - SDL_strlen(line) * SDL_DEBUG_TEXT_FONT_CHARACTER_SIZE / 2.0f, y + lines * 12, line);
        }
        ++lines, text += cut;
        if (*text == '\n' || *text == ' ')
            ++text;
    }
    return lines;
}
/* The whole screen on `s`: `part` 0 to 1 with `text` over a bar, or below 0: `text` is a message. */
static void disc_screen(SDL_Surface* s, const char* text, float part)
{
    SDL_Renderer* r = SDL_CreateSoftwareRenderer(s);
    if (!r)
        return;
    const float k = (float)SDL_max(1, SDL_min(s->w / 400, s->h / 250)), w = s->w / k, h = s->h / k;
    const int wide = SDL_min((int)(w / SDL_DEBUG_TEXT_FONT_CHARACTER_SIZE) - 4, 76), message = part < 0;
    const char* foot = "Any key or button closes the game. It starts by itself once the disc is there.";
    const float below = message ? (disc_words(NULL, text, 0, 0, wide) + disc_words(NULL, foot, 0, 0, wide) + 1) * 12 + 12 : 52;
    const float size = SDL_clamp(h - below - 36, 60, 150), top = (h - size - below) / 2;
    SDL_SetRenderDrawColor(r, 10, 14, 22, 255);
    SDL_RenderClear(r);
    SDL_RenderPresent(r);
    disc_draw(s, s->w / 2, (int)((top + size / 2) * k), (int)(size * k), part * 40, message);
    SDL_SetRenderScale(r, k, k);
    SDL_SetRenderDrawColor(r, 224, 220, 200, 255);
    float y = top + size + 14;
    int n = disc_words(r, text, w / 2, y, wide);
    if (message) {
        SDL_SetRenderDrawColor(r, 130, 170, 160, 255);
        disc_words(r, foot, w / 2, y + (n + 1) * 12, wide);
    } else {
        char number[16];
        SDL_snprintf(number, sizeof number, "%d%%", (int)(part * 100 + .5f));
        const SDL_FRect frame = { w / 2 - 110, y + 14, 220, 9 }, bar = { frame.x + 2, frame.y + 2, 216 * SDL_min(part, 1), 5 };
        SDL_RenderRect(r, &frame);
        SDL_RenderDebugText(r, w / 2 - SDL_strlen(number) * SDL_DEBUG_TEXT_FONT_CHARACTER_SIZE / 2.0f, y + 28, number);
        SDL_SetRenderDrawColor(r, 60, 150, 130, 255);
        SDL_RenderFillRect(r, &bar);
    }
    SDL_RenderPresent(r);
    SDL_DestroyRenderer(r);
}
static void disc_show(const char* text, float part)
{
    SDL_Surface* s = SDL_GetWindowSurface(disc_window);
    if (!s)
        return;
    disc_screen(s, text, part);
    SDL_UpdateWindowSurface(disc_window);
}

/* While it works; 0: the player closed the window. */
int pc_enh_disc_progress(const char* what, double part)
{
    if (!disc_open())
        return 1;
    for (SDL_Event e; SDL_PollEvent(&e);)
        if (e.type == SDL_EVENT_QUIT || (e.type == SDL_EVENT_KEY_DOWN && e.key.key == SDLK_ESCAPE))
            return 0;
    disc_show(what, (float)part);
    return 1;
}
/* No disc: says why until something is pressed (0) or the files beside the program change (1: look again). */
int pc_enh_disc_message(const char* text)
{
    extern unsigned long long pc_enh_disc_stamp(void);
    if (!disc_open())
        return 0;
    SDL_Init(SDL_INIT_GAMEPAD); /* (a pad's buttons count too: in Gaming Mode there may be nothing else) */
    unsigned long long was = pc_enh_disc_stamp();
    Uint64 begun = SDL_GetTicks(), looked = begun;
    disc_show(text, -1);
    for (;;) {
        SDL_Event e;
        if (SDL_WaitEventTimeout(&e, 250)) {
            if (e.type == SDL_EVENT_QUIT || (SDL_GetTicks() - begun > 700 /* (the press that started the game is over) */
                    && (e.type == SDL_EVENT_KEY_DOWN || e.type == SDL_EVENT_MOUSE_BUTTON_DOWN || e.type == SDL_EVENT_FINGER_DOWN || e.type == SDL_EVENT_GAMEPAD_BUTTON_DOWN)))
                return 0;
            if (e.type == SDL_EVENT_GAMEPAD_ADDED)
                for (int i = 0; i < DISC_PADS; i++)
                    if (!disc_pads[i]) {
                        disc_pads[i] = SDL_OpenGamepad(e.gdevice.which);
                        break;
                    }
            if (e.type == SDL_EVENT_WINDOW_EXPOSED || e.type == SDL_EVENT_WINDOW_PIXEL_SIZE_CHANGED)
                disc_show(text, -1);
        }
        if (SDL_GetTicks() - looked > 1500) {
            looked = SDL_GetTicks();
            if (pc_enh_disc_stamp() != was)
                return 1;
        }
    }
}
