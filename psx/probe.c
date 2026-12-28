/* Test payload for tail injection: harmless, only proves the new code runs. */
extern void func_800CA2DC(void);             /* stock HUD drawing, called every frame */
typedef struct { unsigned magic, hud; } Probe;
Probe enhProbe = { 0x454E4831, 0 };
void enhHud(void) { ++enhProbe.hud; func_800CA2DC(); }
