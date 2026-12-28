// Vagrant Story Enhanced: the modern menus in the game's own artwork (ui_art.cpp). Included at the end of ui_draw_internal.h.
#pragma once
#include <algorithm>
#include <cmath>
namespace uidraw {
bool art();                                   // settings enh_menu_art, and the disc's pictures could be read
void art_theme(ui::Theme& t);                 // its colours and lettering over the theme file's
// ImDrawList::AddRectFilled / AddRect / AddRectFilledMultiColor for the menus: with the artwork, what the colour stands for (the ground, a
// panel, a focused row, a gauge, a button) is drawn the way the game draws it; without, as before.
void art_fill(const Frame& f, ImVec2 a, ImVec2 b, unsigned col, float round = 0, ImDrawFlags flags = 0);
void art_edge(const Frame& f, ImVec2 a, ImVec2 b, unsigned col, float round, float th);
void art_edge(const Frame& f, ImVec2 a, ImVec2 b, unsigned col, float round, ImDrawFlags flags, float th); // (ImGui takes them in either order)
void art_multi(const Frame& f, ImVec2 a, ImVec2 b, unsigned c0, unsigned c1, unsigned c2, unsigned c3);
void art_circle(const Frame& f, ImVec2 c, float r, unsigned col, int seg, float th); // the ring around a list's icon: none (the icon is a tag of its own)
void art_bar(const Frame& f, ImVec2 a, ImVec2 b, float alpha, bool lit); // a menu row: green (lit) or blue, dark to the right
void art_lit(float x0, float y0, float x1, float y1); // the green row's place (layout units), for
unsigned art_ink(float x, float y, unsigned col);     // a text's colour there
void art_pointer(const Frame& f, float x, float cy);                      // the game's pointer, its tip at x on the line cy
// The game's 16 x 16 row icons (vs_mainMenu_renderMenuRowIcon's order) and the eight of the item categories after them.
enum ArtIcon { AI_BLADE = 0, AI_GRIP = 10, AI_SHIELD = 14, AI_HELM, AI_BODY, AI_LEGS, AI_ARM, AI_ARMOR, AI_RING, AI_GEM, AI_CATEGORY = 23, AI_BAG = 31 };
enum { ART_ICON_BASE = 200 };                                              // in the lists' own icon numbers
int art_row_icon(int category, const char* sub);                           // -1: none
void art_icon(const Frame& f, int icon, float cx, float cy, float size, unsigned col);
}
