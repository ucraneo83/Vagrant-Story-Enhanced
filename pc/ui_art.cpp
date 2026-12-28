// Vagrant Story Enhanced: the modern menus in the game's own artwork. The pictures come from the player's disc when the game starts: the sword
// and cross behind the original menus (MENU/MENUBG.BIN) and the row icons and pointer (BATTLE/SYSTEM.DAT). The colours are the original's: a
// focused row is green, others blue, both dark to the right (vs_battle_uiGradientStop); the icons' are its palettes at (976, 223) and (992, 223).
#include "ui/ui_draw_internal.h"
#include "imgui_internal.h" // RegisterUserTexture, ImTextureDataQueueUpload
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstdlib>
#include <cstring>
#include <vector>

extern "C" {
extern int pc_enh_menu_art; // enhanced.c
unsigned char* pc_asset_load(const char* path, unsigned* size);
void pc_ui_mmpx2x(const uint32_t* source, int w, int h, uint32_t* dst);
extern float pc_ui_menu_opacity;
extern int pc_gl_view[4];
}

namespace {
typedef std::vector<unsigned char> Bytes;
enum { BG_W = 192, BG_H = 240, BG_K = 4, CELL = 48, COLS = 10, CELLS = 34, PALETTES = 3 };
Bytes ground_px, icon_px; // RGBA, straight alpha; empty: not read
struct Texture {
    ImTextureData* tex = nullptr;
    ImGuiContext* owner = nullptr;
} ground_tex, icon_tex;

// `in` (w x h, RGBA with the colour times alpha) at W x H: cubic, a little soft (B 1/3, C 1/3)
float cubic(float x)
{
    x = std::fabs(x);
    return x < 1 ? (7 * x * x * x - 12 * x * x + 16.0f / 3) / 6 : x < 2 ? (-7.0f / 3 * x * x * x + 12 * x * x - 20 * x + 32.0f / 3) / 6 : 0;
}
void enlarge(const float* in, int w, int h, float* out, int W, int H)
{
    std::vector<float> mid((size_t)W * h * 4);
    auto pass = [](const float* s, int n, int stride, int lines, int line, float* d, int N, int dstride, int dline) {
        for (int i = 0; i < N; ++i) {
            float at = (i + 0.5f) * n / N - 0.5f;
            int b = (int)std::floor(at) - 1, k[4];
            float c[4], sum = 0;
            for (int j = 0; j < 4; ++j)
                k[j] = std::clamp(b + j, 0, n - 1), c[j] = cubic(at - (b + j)), sum += c[j];
            for (int l = 0; l < lines; ++l)
                for (int ch = 0; ch < 4; ++ch) {
                    float v = 0;
                    for (int j = 0; j < 4; ++j)
                        v += c[j] * s[(size_t)(l * line + k[j] * stride) * 4 + ch];
                    d[(size_t)(l * dline + i * dstride) * 4 + ch] = std::clamp(v / sum, 0.0f, 1.0f);
                }
        }
    };
    pass(in, w, 1, h, w, mid.data(), W, 1, W);
    pass(mid.data(), h, W, W, 1, out, H, W, 1);
}
void store(const float* c, unsigned char* o)
{
    float a = c[3];
    for (int i = 0; i < 3; ++i)
        o[i] = (unsigned char)(a > 0 ? std::fmin(c[i] / a, 1.0f) * 255 + 0.5f : 0);
    o[3] = (unsigned char)(a * 255 + 0.5f);
}
float five(unsigned c, int i) { return (float)((c >> (5 * i)) & 31) / 31.0f; }
unsigned u16(const unsigned char* p) { return p[0] | (unsigned)p[1] << 8; }
unsigned u32(const unsigned char* p) { return u16(p) | u16(p + 2) << 16; }

void read_ground()
{
    unsigned size = 0;
    unsigned char* d = pc_asset_load("MENU/MENUBG.BIN", &size);
    if (!d)
        return;
    // 256 colours, then runs of words: so many zero words, so many as they stand (vs_mainMenu_unpackMenubg)
    Bytes px;
    px.reserve(BG_W * BG_H);
    for (unsigned at = 512; at + 4 <= size && px.size() < BG_W * BG_H;) {
        unsigned run = u32(d + at), zeros = run & 0xFFFF, words = run >> 16;
        at += 4;
        px.insert(px.end(), zeros * 4, 0);
        if (words * 4 > size - at)
            break;
        px.insert(px.end(), d + at, d + at + words * 4);
        at += words * 4;
    }
    if (px.size() >= BG_W * BG_H) {
        std::vector<float> in((size_t)BG_W * BG_H * 4), out((size_t)BG_W * BG_K * BG_H * BG_K * 4);
        for (int i = 0; i < BG_W * BG_H; ++i) {
            unsigned c = u16(d + 2 * px[(size_t)i]);
            float *o = &in[(size_t)i * 4], x = (float)(i % BG_W), side = std::fmin(std::fmin(x, BG_W - 1 - x) / 12.0f, 1.0f);
            for (int k = 0; k < 3; ++k)
                o[k] = five(c, k) * side; // (its left and right end melt into the ground)
            o[3] = std::fmax(o[0], std::fmax(o[1], o[2]));
        }
        enlarge(in.data(), BG_W, BG_H, out.data(), BG_W * BG_K, BG_H * BG_K);
        ground_px.resize(out.size());
        for (size_t i = 0; i < out.size(); i += 4) {
            out[i + 3] = std::fmax(out[i], std::fmax(out[i + 1], out[i + 2]));
            store(&out[i], &ground_px[i]);
        }
    }
    std::free(d);
}

const unsigned short CELL_UV[CELLS][2] = {{80, 96}, {144, 96}, {160, 96}, {112, 96}, {128, 96}, {176, 96}, {208, 96}, {96, 96}, {48, 112},
    {128, 112}, {0, 112}, {16, 112}, {32, 112}, {224, 96}, {64, 112}, {80, 112}, {96, 112}, {112, 112}, {128, 112}, {144, 112}, {160, 112}, {32, 96},
    {176, 112}, {120, 128}, {136, 128}, {152, 128}, {168, 128}, {184, 128}, {200, 128}, {216, 128}, {232, 128}, {16, 96}, {32, 48}, {48, 96}};
enum { CELL_POINTER = 32 };
const unsigned COLOURS[PALETTES][16] = {
    {0, 0x081829, 0x103931, 0x20625A, 0x39948B, 0x41C5B4, 0x8BEECD, 0xBDBDBD, 0x39BDAC, 0x8B8B8B, 0x4ACDBD, 0x52D5C5, 0x5ADECD, 0xA4F6DE, 0xC5F6DE, 0xF6F6E6},
    {0, 0x181818, 0x392920, 0x6A4120, 0xAC6A29, 0xD59C39, 0xF6CD5A, 0xBDBDBD, 0xCD9431, 0x8B8B8B, 0xDEA441, 0xE6AC4A, 0xEEBD52, 0xF6DE7B, 0xF6E694, 0xF6F6F6},
    {0, 0x181818, 0x392920, 0x6A4120, 0xAC6A29, 0xD59C39, 0xF6CD5A, 0xBDBDBD, 0x8B8B8B, 0x4A4A4A, 0x521818, 0x831818, 0xDE2020, 0xEE7B29, 0xF6D562, 0xF6F6F6}};

void read_icons()
{
    unsigned size = 0;
    unsigned char* d = pc_asset_load("BATTLE/SYSTEM.DAT", &size);
    if (!d)
        return;
    unsigned at = size >= 32 ? u32(d) : size;
    if (at + 8 <= size && u16(d + at + 4) == 64 && u16(d + at + 6) >= 144 && at + 8 + 144 * 128 <= size) {
        const unsigned char* page = d + at + 8; // 256 wide, 4 bits
        icon_px.assign((size_t)COLS * CELL * ((CELLS * PALETTES + COLS - 1) / COLS) * CELL * 4, 0);
        for (int p = 0; p < PALETTES; ++p)
            for (int c = 0; c < CELLS; ++c) {
                uint32_t small[16 * 16], twice[32 * 32];
                for (int i = 0; i < 256; ++i) {
                    int x = CELL_UV[c][0] + i % 16, y = CELL_UV[c][1] + i / 16;
                    unsigned v = page[y * 128 + x / 2] >> (x & 1 ? 4 : 0) & 15;
                    small[i] = v ? COLOURS[p][v] | 0xFF000000u : 0;
                }
                pc_ui_mmpx2x(small, 16, 16, twice);
                std::vector<float> in(32 * 32 * 4), out(CELL * CELL * 4);
                for (int i = 0; i < 32 * 32; ++i)
                    if (twice[i])
                        for (int k = 0; k < 4; ++k)
                            in[(size_t)i * 4 + k] = k == 3 ? 1.0f : (float)(twice[i] >> (16 - 8 * k) & 255) / 255.0f;
                enlarge(in.data(), 32, 32, out.data(), CELL, CELL);
                int n = p * CELLS + c, X = n % COLS * CELL, Y = n / COLS * CELL;
                for (int y = 0; y < CELL; ++y)
                    for (int x = 0; x < CELL; ++x)
                        store(&out[(size_t)(y * CELL + x) * 4], &icon_px[(size_t)((Y + y) * COLS * CELL + X + x) * 4]);
            }
    }
    std::free(d);
}

ImTextureData* texture(Texture& t, const Bytes& px, int w)
{
    ImGuiContext* context = ImGui::GetCurrentContext();
    if (!context || px.empty())
        return nullptr;
    if (!t.tex || t.owner != context) {
        t.tex = IM_NEW(ImTextureData)();
        t.tex->Create(ImTextureFormat_RGBA32, w, (int)(px.size() / 4 / w));
        std::memcpy(t.tex->Pixels, px.data(), px.size());
        ImGui::RegisterUserTexture(t.tex);
        t.owner = context;
    }
    return t.tex;
}

bool same(unsigned a, unsigned b) { return ((a ^ b) & 0x00FFFFFFu) == 0; }
float alpha_of(unsigned c) { return (float)(c >> 24) / 255.0f; }
unsigned rgb(int r, int g, int b, float a = 1) { return IM_COL32(r, g, b, (int)(std::clamp(a, 0.0f, 1.0f) * 255 + 0.5f)); }
void across(const uidraw::Frame& f, ImVec2 a, ImVec2 b, unsigned l, unsigned r) { f.dl->AddRectFilledMultiColor(a, b, l, r, r, l); }
} // namespace

extern "C" void pc_ui_art_init(void) // (as the game starts: nothing is read or worked out when the menu opens)
{
    if (ground_px.empty())
        read_ground();
    if (icon_px.empty())
        read_icons();
}
// The ground behind the Ashley tab's model, for the presenter (vk_present.c): the picture, its size, and where its middle stands (in heights of
// the view). Null: the world shows through as without the artwork.
extern "C" void pc_ui_draw_model_column(float out[4]);
extern "C" int pc_ui_art_shown(void) { return uidraw::art() && pc_ui_menu_opacity >= 0.9f; }
extern "C" const unsigned char* pc_ui_art_ground(int* w, int* h, float* x)
{
    if (!uidraw::art() || pc_ui_menu_opacity < 0.9f)
        return nullptr;
    float c[4];
    pc_ui_draw_model_column(c);
    *w = BG_W * BG_K, *h = BG_H * BG_K, *x = (c[0] + c[2] * 0.5f) / 720.0f;
    return ground_px.data();
}

namespace uidraw {
bool art() { return pc_enh_menu_art && !ground_px.empty() && !icon_px.empty(); }

void art_theme(ui::Theme& t)
{
    t.ground = rgb(1, 1, 2, pc_ui_menu_opacity >= 0.9f ? 1.0f : 0.94f), t.panel = rgb(3, 16, 36, 0.8f), t.rule = rgb(22, 52, 76), t.rule2 = rgb(38, 84, 114);
    t.bone = rgb(245, 245, 240), t.ash = rgb(188, 204, 216), t.dim = rgb(134, 154, 172);
    t.accent = rgb(57, 200, 180), t.accent_soft = rgb(25, 130, 108, 0.7f), t.gold = rgb(246, 197, 82);
    t.hp = rgb(41, 214, 198), t.mp = rgb(246, 139, 176), t.risk = rgb(238, 123, 41), t.up = rgb(120, 226, 128), t.down = rgb(255, 112, 84);
    t.font_name = "pc/third_party/fonts/AsapCondensed/AsapCondensed-Bold-Wide.ttf";
    t.font_label = t.font_data;
}

void art_bar(const Frame& f, ImVec2 a, ImVec2 b, float alpha, bool lit)
{
    // The original's two ends, the dark one see-through as over its picture
    across(f, a, b, lit ? rgb(25, 130, 108, alpha) : rgb(0, 65, 107, alpha), lit ? rgb(1, 40, 38, alpha * 0.55f) : rgb(0, 5, 51, alpha * 0.55f));
}

static float lit_box[4];
static int lit_frame = -1;
void art_lit(float x0, float y0, float x1, float y1)
{
    lit_box[0] = x0, lit_box[1] = y0, lit_box[2] = x1, lit_box[3] = y1, lit_frame = ImGui::GetFrameCount();
}
unsigned art_ink(float x, float y, unsigned col) // the faint grey is lost on the green row
{
    const ui::Theme& t = ui::theme();
    bool on = lit_frame == ImGui::GetFrameCount() && x >= lit_box[0] && x < lit_box[2] && y >= lit_box[1] - 1 && y < lit_box[3];
    return on && same(col, t.dim) ? (col & 0xFF000000u) | (t.ash & 0x00FFFFFFu) : col;
}

void art_pointer(const Frame& f, float x, float cy)
{
    ImTextureData* t = texture(icon_tex, icon_px, COLS * CELL);
    if (!t)
        return;
    // vs_battle_cursorBrightnessAnimation: 16 steps, bright at once and slowly darker
    float step = (float)std::fmod(ui_time() * 30.0, 16.0), l = step < 2 ? 0.72f + 0.14f * step : 1.0f - (step - 2) * 0.028f;
    int n = 2 * CELLS + CELL_POINTER;
    float W = COLS * CELL, H = (float)t->Height, u = (float)(n % COLS * CELL), v = (float)(n / COLS * CELL);
    const float s = 24;
    // (a list's clip ends at its rows; the pointer stands beside them)
    ImVec4 clip = f.dl->_ClipRectStack.back();
    f.dl->PushClipRect(ImVec2(clip.x - f.s(s), clip.y), ImVec2(clip.z, clip.w), false);
    f.dl->AddImage(t->GetTexRef(), f.p(x - s, cy - s + 5), f.p(x, cy + 5), ImVec2(u / W, v / H), ImVec2((u + CELL) / W, (v + CELL) / H),
        rgb((int)(255 * l), (int)(255 * l), (int)(255 * l)));
    f.dl->PopClipRect();
}

static void sword(const Frame& f, float strength)
{
    ImTextureData* t = texture(ground_tex, ground_px, BG_W * BG_K);
    float c[4];
    pc_ui_draw_model_column(c);
    if (!t)
        return;
    float k = pc_gl_view[3] / 720.0f, w = pc_gl_view[3] * (float)BG_W / BG_H, x = pc_gl_view[0] + (c[0] + c[2] * 0.5f) * k - w * 0.5f;
    f.dl->AddImage(t->GetTexRef(), ImVec2(x, (float)pc_gl_view[1]), ImVec2(x + w, (float)(pc_gl_view[1] + pc_gl_view[3])), ImVec2(0, 0), ImVec2(1, 1),
        rgb(255, 255, 255, strength));
}

void art_fill(const Frame& f, ImVec2 a, ImVec2 b, unsigned col, float round, ImDrawFlags flags)
{
    if (!art()) {
        f.dl->AddRectFilled(a, b, col, round, flags);
        return;
    }
    const ui::Theme& t = ui::theme();
    float w = (b.x - a.x) / f.k, h = (b.y - a.y) / f.k, o = alpha_of(col);
    if (same(col, t.ground)) {
        f.dl->AddRectFilled(a, b, col);
        if (o > 0.85f && b.x - a.x >= pc_gl_view[2] * 0.98f && b.y - a.y >= pc_gl_view[3] * 0.98f)
            sword(f, pc_ui_shell_drawn() && pc_ui_shell_screen() == PC_UI_SCREEN_ASHLEY ? 1.0f : 0.62f); // (behind the model: whole, as the presenter shows it)
    } else if (same(col, t.panel)) {
        across(f, a, b, rgb(4, 28, 54, o), rgb(2, 8, 24, o));
    } else if (same(col, t.accent_soft)) {
        art_bar(f, a, b, o / 0.7f, true);
    } else if (same(col, t.accent) && h >= 14 && w >= 14) { // a button
        art_bar(f, a, b, o, true);
        f.dl->AddRect(a, b, rgb(57, 200, 180, o), 0.0f, f.s(1));
    } else if (same(col, t.accent) && h <= 4 && w > 14) { // the line under what is chosen
        across(f, a, b, col, fade(col, 0.15f));
    } else if (same(col, t.hp)) { // the gauges, as the original's (vs_battle_renderHpMpRiskGauges)
        across(f, a, b, rgb(150, 246, 190, o), rgb(32, 190, 204, o));
    } else if (same(col, t.mp)) {
        across(f, a, b, rgb(250, 232, 170, o), rgb(240, 112, 170, o));
    } else if (same(col, t.risk) && w > 6) {
        across(f, a, b, rgb(250, 206, 90, o), rgb(226, 74, 40, o));
    } else
        f.dl->AddRectFilled(a, b, col, 0, flags);
}

void art_edge(const Frame& f, ImVec2 a, ImVec2 b, unsigned col, float round, float th) { f.dl->AddRect(a, b, col, art() ? 0.0f : round, th); }
void art_edge(const Frame& f, ImVec2 a, ImVec2 b, unsigned col, float round, ImDrawFlags, float th) { art_edge(f, a, b, col, round, th); }

void art_multi(const Frame& f, ImVec2 a, ImVec2 b, unsigned c0, unsigned c1, unsigned c2, unsigned c3)
{
    if (art() && same(c0, ui::theme().accent_soft))
        art_bar(f, a, b, alpha_of(c0) / 0.7f, true);
    else
        f.dl->AddRectFilledMultiColor(a, b, c0, c1, c2, c3);
}

void art_circle(const Frame& f, ImVec2 c, float r, unsigned col, int seg, float th)
{
    if (!art())
        f.dl->AddCircle(c, r, col, seg, th);
}

int art_row_icon(int category, const char* sub)
{
    auto has = [&](const char* s) { return sub && std::strstr(sub, s) != nullptr; };
    static const struct { const char* name; int icon; } KINDS[] = {{"Dagger", 0}, {"Great Sword", 2}, {"Sword", 1}, {"Axe & Mace", 3}, {"Axe", 4},
        {"Heavy Mace", 6}, {"Mace", 3}, {"Staff", 5}, {"Polearm", 7}, {"Crossbow", 8}};
    switch (category) {
    case PC_UI_IC_WEAPON:
    case PC_UI_IC_BLADE:
        for (auto& k : KINDS)
            if (has(k.name))
                return k.icon;
        return AI_CATEGORY + category;
    case PC_UI_IC_GRIP:
        return AI_GRIP + (has("Long") ? 1 : has("Polearm") ? 2 : has("Crossbow") || has("Bolt") ? 3 : 0);
    case PC_UI_IC_SHIELD:
        return AI_SHIELD;
    case PC_UI_IC_ARMOR:
        return has("Helm") ? AI_HELM : has("Legging") ? AI_LEGS : has("Glove") ? AI_ARM : has("Accessory") ? AI_RING : has("Shield") ? AI_SHIELD : AI_BODY;
    case PC_UI_IC_GEM:
        return AI_GEM;
    default:
        return -1;
    }
}

void art_icon(const Frame& f, int icon, float cx, float cy, float size, unsigned col)
{
    ImTextureData* t = texture(icon_tex, icon_px, COLS * CELL);
    if (!t || icon < 0 || icon >= CELLS)
        return;
    const ui::Theme& th = ui::theme();
    bool lit = same(col, th.bone) || same(col, th.gold);
    int n = (lit ? CELLS : 0) + icon;
    float W = COLS * CELL, H = (float)t->Height, u = (float)(n % COLS * CELL), v = (float)(n / COLS * CELL), r = size * 0.5f;
    f.dl->AddImage(t->GetTexRef(), f.p(cx - r, cy - r), f.p(cx + r, cy + r), ImVec2(u / W, v / H), ImVec2((u + CELL) / W, (v + CELL) / H),
        rgb(255, 255, 255, alpha_of(col) * (same(col, th.dim) ? 0.45f : 1.0f)));
}
} // namespace uidraw
