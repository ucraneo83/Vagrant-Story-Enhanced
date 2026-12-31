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
/* Letters as in the settings (enh_panel.c): capitals. */
static void disc_text(SDL_Renderer* r, float x, float y, const char* text, uint32_t rgb)
{
    char line[200];
    size_t n = 0;
    for (; text[n] && n < sizeof line - 1; n++)
        line[n] = (char)(text[n] >= 'a' && text[n] <= 'z' ? text[n] - 32 : text[n]);
    line[n] = 0;
    SDL_SetRenderDrawColor(r, (Uint8)(rgb >> 16), (Uint8)(rgb >> 8), (Uint8)rgb, 255);
    SDL_RenderDebugText(r, x, y, line);
}
static float disc_middle(float middle, const char* text) { return middle - (float)SDL_utf8strlen(text) * SDL_DEBUG_TEXT_FONT_CHARACTER_SIZE / 2.0f; }
/* Words in lines of at most `wide` letters, each in the middle; returns the lines (r NULL: counts only). */
static int disc_words(SDL_Renderer* r, const char* text, float middle, float y, int wide, uint32_t rgb)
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
            disc_text(r, disc_middle(middle, line), y + (float)lines * 10, line, rgb);
        }
        ++lines, text += cut;
        if (*text == '\n' || *text == ' ')
            ++text;
    }
    return lines;
}
enum { DISC_CHOOSE, DISC_PLAY, DISC_EXIT, DISC_SKIP, DISC_ROWS };
static const char* const DISC_WORDS[DISC_ROWS] = { "Choose disc", "Play", "Exit game", "Skip this screen next time" };
static const int DISC_WITHOUT[] = { DISC_CHOOSE, DISC_PLAY, DISC_EXIT }, DISC_WITH[] = { DISC_PLAY, DISC_EXIT, DISC_SKIP }; /* the rows without and with a disc (then there is none to choose: only this one works) */
enum { DISC_LINES = 3 };
static int disc_found, disc_skip;
enum { DISC_INK = 0xE9E6DC, DISC_TITLE = 0xE8C772, DISC_DIM = 0x7C93A6, DISC_ROW = 0x14604F, DISC_FRAME = 0x2F6078 };
static int disc_row, disc_ok_right; /* disc_ok_right: the player's "Menu accepts: B/Circle" */
static SDL_FRect disc_place[DISC_ROWS]; /* by row: where the rows stand on the screen, in its dots (mouse, finger) */
static void disc_read_option(void) /* (the settings are not read yet at this point) */
{
    const char* path = getenv("ROOD_SETTINGS");
    FILE* f = fopen(path && *path ? path : "pc/user/settings.cfg", "r");
    char line[512];
    disc_ok_right = 0;
    while (f && fgets(line, sizeof line, f))
        if (!strncmp(line, "enh_menu_ok", 11) && (line[11] == ' ' || line[11] == '='))
            disc_ok_right = atoi(line + 12) == 1;
    if (f)
        fclose(f);
}
/* The whole screen on `s`: `part` 0 to 1 with `text` over a bar; below 0 the start screen without a disc: `text` says what is missing. */
static void disc_screen(SDL_Surface* s, const char* text, float part)
{
    SDL_Renderer* r = SDL_CreateSoftwareRenderer(s);
    if (!r)
        return;
    const float k = (float)SDL_max(1, SDL_min(s->w / 400, s->h / 250)), w = (float)s->w / k, h = (float)s->h / k;
    const int wide = SDL_min((int)(w / SDL_DEBUG_TEXT_FONT_CHARACTER_SIZE) - 4, 60), message = part < 0;
    const float below = message ? (float)disc_words(NULL, text, 0, 0, wide, 0) * 10 + 8 + DISC_LINES * 14 + 32 : 52;
    const float size = SDL_clamp(h - below - 60, 44, message ? 110 : 150), all = 28 + size + 12 + below, top = SDL_max((h - all) / 2, 6);
    SDL_SetRenderDrawColor(r, 7, 16, 31, 255);
    SDL_RenderClear(r);
    SDL_SetRenderScale(r, k, k);
    SDL_SetRenderDrawColor(r, 11, 22, 40, 255);
    for (float y = 1; y < h; y += 2)
        SDL_RenderLine(r, 0, y, w, y);
    SDL_SetRenderScale(r, k * 2, k * 2); /* the game's name, twice as large */
    disc_text(r, disc_middle(w / 4, "Vagrant Story Enhanced"), top / 2, "Vagrant Story Enhanced", DISC_TITLE);
    SDL_RenderPresent(r);
    disc_draw(s, s->w / 2, (int)((top + 28 + size / 2) * k), (int)(size * k), message ? 1 : part * 40, message && !disc_found);
    SDL_SetRenderScale(r, k, k);
    float y = top + 28 + size + 12;
    if (message) {
        y += (float)disc_words(r, text, w / 2, y, wide, DISC_INK) * 10 + 8;
        for (int l = 0; l < DISC_LINES; l++, y += 14) {
            const int i = (disc_found ? DISC_WITH : DISC_WITHOUT)[l];
            const float half = disc_found ? 130 : 90;
            const SDL_FRect at = { w / 2 - half, y, half * 2, 14 };
            disc_place[i] = (SDL_FRect) { at.x * k, at.y * k, at.w * k, at.h * k };
            if (i == disc_row) {
                SDL_SetRenderDrawColor(r, DISC_ROW >> 16, (DISC_ROW >> 8) & 255, DISC_ROW & 255, 255);
                SDL_RenderFillRect(r, &at);
            }
            const float x = disc_middle(w / 2, DISC_WORDS[i]) + (i == DISC_SKIP ? 8 : 0);
            disc_text(r, x, y + 3, DISC_WORDS[i], i == disc_row ? 0xFFFFFF : i == DISC_PLAY && !disc_found ? DISC_DIM : DISC_INK);
            if (i == DISC_SKIP) { /* a box, ticked or not */
                const SDL_FRect edge = { x - 17, y + 2, 10, 10 }, tick = { x - 15, y + 4, 6, 6 };
                SDL_SetRenderDrawColor(r, 233, 230, 220, 255), SDL_RenderRect(r, &edge);
                if (disc_skip)
                    SDL_SetRenderDrawColor(r, 232, 199, 114, 255), SDL_RenderFillRect(r, &tick);
            }
        }
        const char* menu = "Menu in the game: hold Select + Start, or Esc";
        const char* foot = disc_ok_right ? "B/Circle OK   A/Cross back" : "A/Cross OK   B/Circle back";
        disc_text(r, disc_middle(w / 2, menu), y + 8, menu, DISC_DIM), disc_text(r, disc_middle(w / 2, foot), y + 19, foot, DISC_DIM);
    } else {
        char number[16];
        SDL_snprintf(number, sizeof number, "%d%%", (int)(part * 100 + .5f));
        const SDL_FRect frame = { w / 2 - 110, y + 14, 220, 9 }, bar = { frame.x + 2, frame.y + 2, 216 * SDL_min(part, 1), 5 };
        disc_words(r, text, w / 2, y, wide, DISC_INK);
        disc_text(r, disc_middle(w / 2, number), y + 28, number, DISC_INK);
        SDL_SetRenderDrawColor(r, DISC_FRAME >> 16, (DISC_FRAME >> 8) & 255, DISC_FRAME & 255, 255);
        SDL_RenderRect(r, &frame);
        SDL_SetRenderDrawColor(r, 92, 196, 180, 255);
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
/* Choose disc: the system's own window for files. Its answer may come from another thread. */
extern char pc_enh_disc_chosen[1024]; /* enh_disc.c */
static char disc_answer[1024];
static SDL_AtomicInt disc_answered; /* 1 a file, 2 none chosen, 3 there is no such window here */
static void SDLCALL disc_file(void* user, const char* const* files, int filter)
{
    (void)user, (void)filter;
    if (files && files[0])
        SDL_strlcpy(disc_answer, files[0], sizeof disc_answer);
    SDL_SetAtomicInt(&disc_answered, !files ? 3 : files[0] ? 1 : 2);
}
/* What a press does: DISC_ROWS nothing, else the row to carry out. One push of the stick is one row. */
static int disc_press(const SDL_Event* e)
{
    static int pushed;
    int move = 0, ok = 0, back = 0;
    if (e->type == SDL_EVENT_KEY_DOWN && !e->key.repeat) {
        const SDL_Keycode key = e->key.key;
        move = key == SDLK_DOWN ? 1 : key == SDLK_UP ? -1 : 0, ok = key == SDLK_RETURN || key == SDLK_KP_ENTER || key == SDLK_SPACE, back = key == SDLK_ESCAPE || key == SDLK_BACKSPACE;
    } else if (e->type == SDL_EVENT_GAMEPAD_BUTTON_DOWN) {
        const int b = e->gbutton.button;
        move = b == SDL_GAMEPAD_BUTTON_DPAD_DOWN ? 1 : b == SDL_GAMEPAD_BUTTON_DPAD_UP ? -1 : 0;
        ok = b == (disc_ok_right ? SDL_GAMEPAD_BUTTON_EAST : SDL_GAMEPAD_BUTTON_SOUTH) || b == SDL_GAMEPAD_BUTTON_START, back = b == (disc_ok_right ? SDL_GAMEPAD_BUTTON_SOUTH : SDL_GAMEPAD_BUTTON_EAST);
    } else if (e->type == SDL_EVENT_GAMEPAD_AXIS_MOTION && e->gaxis.axis == SDL_GAMEPAD_AXIS_LEFTY) {
        const int v = e->gaxis.value, way = v > 18000 ? 1 : v < -18000 ? -1 : 0;
        if (way && way != pushed)
            move = pushed = way;
        else if (v < 9000 && v > -9000)
            pushed = 0;
    } else if (e->type == SDL_EVENT_MOUSE_MOTION || (e->type == SDL_EVENT_MOUSE_BUTTON_DOWN && e->button.which != SDL_TOUCH_MOUSEID) || e->type == SDL_EVENT_FINGER_DOWN) {
        int ww = 1, wh = 1, pw = 1, ph = 1;
        SDL_GetWindowSize(disc_window, &ww, &wh), SDL_GetWindowSizeInPixels(disc_window, &pw, &ph);
        const float dense = (float)pw / (float)SDL_max(ww, 1);
        const SDL_FPoint at = e->type == SDL_EVENT_FINGER_DOWN ? (SDL_FPoint) { e->tfinger.x * (float)pw, e->tfinger.y * (float)ph }
            : e->type == SDL_EVENT_MOUSE_MOTION ? (SDL_FPoint) { e->motion.x * dense, e->motion.y * dense } : (SDL_FPoint) { e->button.x * dense, e->button.y * dense };
        for (int l = 0; l < DISC_LINES; l++) { /* (only the rows that are there) */
            const int i = (disc_found ? DISC_WITH : DISC_WITHOUT)[l];
            if (SDL_PointInRectFloat(&at, &disc_place[i]))
                disc_row = i, ok = e->type != SDL_EVENT_MOUSE_MOTION;
        }
    }
    if (move) {
        const int* rows = disc_found ? DISC_WITH : DISC_WITHOUT;
        int l = 0;
        while (l < DISC_LINES - 1 && rows[l] != disc_row)
            l++;
        disc_row = rows[(l + move + DISC_LINES) % DISC_LINES];
    }
    if (back) { /* back: to Exit game, and out from there */
        if (disc_row == DISC_EXIT)
            return DISC_EXIT;
        disc_row = DISC_EXIT;
    }
    return ok ? disc_row : DISC_ROWS;
}
/* The start screen. `text`: what is missing, or NULL with a disc. 0: the player exits; 1: a disc was chosen, or the files beside the program changed: look again; 2: play. */
int pc_enh_disc_message(const char* text)
{
    extern unsigned long long pc_enh_disc_stamp(void);
    extern int pc_enh_start_skip(int set); /* enh_disc.c: 1, 0, or -1 to ask */
    char say[2400];
    if (!disc_open())
        return text ? 0 : 2;
    disc_found = !text, disc_skip = pc_enh_start_skip(-1);
    SDL_Init(SDL_INIT_GAMEPAD); /* (in Gaming Mode there may be nothing else) */
    unsigned long long was = pc_enh_disc_stamp();
    Uint64 begun = SDL_GetTicks(), looked = begun;
    int asking = 0;
    disc_row = disc_found ? DISC_PLAY : DISC_CHOOSE, disc_read_option();
    SDL_strlcpy(say, text ? text : "Vagrant Story (USA), SLUS-01040\nThe disc is there.", sizeof say);
    disc_show(say, -1);
    for (;;) {
        SDL_Event e;
        if (SDL_WaitEventTimeout(&e, 250)) {
            int row = SDL_GetTicks() - begun > 700 && !asking ? disc_press(&e) : DISC_ROWS; /* (the press that started the game is over) */
            if (e.type == SDL_EVENT_QUIT || row == DISC_EXIT)
                return 0;
            if (row == DISC_PLAY)
                return disc_found ? 2 : 1; /* (without a disc: looks again, and says again what is missing) */
            if (row == DISC_SKIP)
                disc_skip = pc_enh_start_skip(!disc_skip);
            if (row == DISC_CHOOSE) {
                static const SDL_DialogFileFilter kinds[] = { { "The game's disc", "bin;img;iso;zip;001" }, { "All files", "*" } };
                SDL_SetAtomicInt(&disc_answered, 0), asking = 1;
                SDL_ShowOpenFileDialog(disc_file, NULL, disc_window, kinds, 2, NULL, false);
            }
            if (e.type == SDL_EVENT_GAMEPAD_ADDED)
                for (int i = 0; i < DISC_PADS; i++)
                    if (!disc_pads[i]) {
                        disc_pads[i] = SDL_OpenGamepad(e.gdevice.which);
                        break;
                    }
            disc_show(say, -1);
        }
        const int answer = asking ? SDL_GetAtomicInt(&disc_answered) : 0;
        if (answer) {
            asking = 0;
            if (answer == 1) {
                SDL_strlcpy(pc_enh_disc_chosen, disc_answer, sizeof pc_enh_disc_chosen);
                return 1;
            }
            if (answer == 3)
                SDL_snprintf(say, sizeof say, "There is no window to choose files here. Copy the disc into the folder disks beside this program; the game then starts by itself.");
            disc_show(say, -1);
        }
        if (SDL_GetTicks() - looked > 1500) {
            looked = SDL_GetTicks();
            if (!disc_found && pc_enh_disc_stamp() != was)
                return 1;
        }
    }
}
