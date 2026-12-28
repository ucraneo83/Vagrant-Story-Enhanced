/* Right-stick camera. The original turns any push of the right stick into an R3 press, and R3 opens and closes the first-person view like
   Start. edit_data.py takes that out of the pad code (clicking R3 still works); here the stick steers the game's own follow camera, which
   already works with any angle, and looks around in the first-person view. L1/R1 still turn to the next 45 degrees.
   In the decompiled names the RIGHT stick is lStickX/lStickY. A larger yaw turns the view right, a larger pitch looks further up. */
#include "common.h"
#include "psx/enh/config.h"
#include "src/SLUS_010.40/gameState.h"
#include "src/SLUS_010.40/pad.h"
#include "src/BATTLE/BATTLE.PRG/146C.h"

extern void func_8006E158(void); /* follow camera input: L1/R1, Select */
extern void func_8006EC7C(void); /* first-person view */
extern u_int cameraMode;

#define EXEC_MODE (*(int*)0x800F196C)
#define LOCKED (EXEC_MODE == 3 || (EXEC_MODE == 2 && (cameraMode == 4 || cameraMode == 11)))
#define DEAD 40
#define STEEP -0x300 /* the steepest and flattest view the game itself uses (setCameraPitchPreset) */
#define FLAT -0x80

/* 0 inside the dead zone, then slow at first and faster further out */
static int shape(int value)
{
    int away = value - 128;
    int size = away < 0 ? -away : away;

    if (size <= DEAD) {
        return 0;
    }
    size -= DEAD;
    if (size > 80) {
        size = 80;
    }
    size = size * size * ENH_CAMERA_SPEED * vs_gametime_vblanksPerFrame / (80 * 80 * 2);
    if (size == 0) {
        size = 1;
    }
    return away < 0 ? -size : size;
}

static int readStick(int* right, int* up)
{
    if (!ENH_CAMERA || vs_main_portInfo[0].mode != 7) {
        *right = *up = 0;
        return 0;
    }
    *right = shape(vs_main_portInfo[0].lStickX);
    *up = -shape(vs_main_portInfo[0].lStickY);
    if (ENH_CAMERA_INVERT_X) {
        *right = -*right;
    }
    if (ENH_CAMERA_INVERT_Y) {
        *up = -*up;
    }
    return *right | *up;
}

void enhFollowCamera(void)
{
    SphericalCamera* camera = &vs_battle_cameraCurrentSpherical;
    int still = camera->delta.yaw == 0;
    int right, up;

    if (still && readStick(&right, &up) && !LOCKED) {
        camera->values.yaw = (camera->values.yaw + right) & 0xFFF;
        camera->delta.pitch = camera->values.yaw; /* room changes take the last turn's target */
        up = camera->values.pitch + up / 2;
        camera->values.pitch = up < STEEP ? STEEP : up > FLAT ? FLAT : up;
    }

    func_8006E158();

    /* L1/R1 from an angle in between: to the next line on that side. The game's turn needs a multiple of 8 and a first step. */
    if (ENH_CAMERA && still && camera->delta.yaw != 0 && (camera->values.yaw & 0x1FF)) {
        camera->values.yaw &= ~7;
        if (camera->delta.yaw == 1) {
            camera->delta.pitch = (camera->values.yaw - 8) & ~0x1FF;
        } else {
            camera->delta.pitch = (camera->values.yaw + 0x200) & ~0x1FF;
        }
        camera->delta.distance = 8;
    }
}

void enhFirstPerson(void)
{
    int right, up;

    if (readStick(&right, &up)) {
        vs_battle_cameraCurrentSpherical.values.yaw += right;
        vs_battle_cameraCurrentSpherical.values.pitch += up * 3 / 4;
    }
    func_8006EC7C();
}
