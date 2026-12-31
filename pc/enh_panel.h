/* Vagrant Story Enhanced: the settings panel (enh_panel.c). */
#pragma once
#include <stdint.h>
#ifdef __cplusplus
extern "C" {
#endif
enum { PC_ENH_PANEL_UP = 1, PC_ENH_PANEL_DOWN = 2, PC_ENH_PANEL_LEFT = 4, PC_ENH_PANEL_RIGHT = 8, PC_ENH_PANEL_OK = 16, PC_ENH_PANEL_BACK = 32, PC_ENH_PANEL_CLOSE = 64,
    PC_ENH_PANEL_SOUTH = 128, PC_ENH_PANEL_EAST = 256 }; /* A/Cross and B/Circle as they are on the pad: accept and back, by the option */
void pc_enh_panel_open(void);
void pc_enh_panel_close(void);
int pc_enh_panel_is_open(void);
void pc_enh_panel_tick(unsigned held, long long ms);
int pc_enh_panel_take_change(void);     /* 1 once after a setting changed */
const char* pc_enh_panel_state(void);   /* "page|row|value", for tests */
const uint32_t* pc_enh_panel_picture(int window_w, int window_h, int* w, int* h, int* fresh);
#ifdef __cplusplus
}
#endif
