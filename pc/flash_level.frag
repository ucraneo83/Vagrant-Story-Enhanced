#version 450
// Vagrant Story Enhanced, "Reduced flashing": how bright each part of the picture may be in this frame. The output is 8 x 10 pixels, the picture 8 x 5
// regions, each half as wide and half as high as the picture (a quarter of it, the area that counts for photosensitive people); vk_present.c keeps two
// such small pictures, the last frame's and this one's.
//   upper 5 rows  rgb: the mean red, green and blue the region had when shown (0..1)   a: 0 and up: seconds without a fall and without holding; below 0: seconds left of a quick fade-in
//   lower 5 rows  rgb: how a pixel's red, green and blue are held to it: a in c a / (a + c (1 - a)), a soft curve that keeps the details (1: untouched)
// Each colour falls as the game wants, but rises by at most `rate` a second. Each for itself: a flicker between two colours is a flash too (the idea to
// judge the channels apart is recomp-ui's recomp_flash_guard, Matthew Stanley, MIT; no code of it is used). Ordinary changes pass: a gradual fade-in
// (1.5 a second, no jump) when nothing fell for 0.4 s; a quick one out of black to ordinary brightness, for a second at most, after 0.9 s of calm; and a
// cut of the camera (a new shot, a new room, the menu), at most one a second (`fresh`).
layout(location = 0) in vec2 uv;
layout(location = 0) out vec4 color;
layout(binding = 0) uniform sampler2D image; // the finished picture
layout(binding = 1) uniform sampler2D last;  // the last frame's levels
layout(binding = 2) uniform sampler2D unused;
layout(push_constant) uniform Push {
    ivec2 size;  // the picture's
    float dt;    // seconds since the last frame
    float fresh; // 1: no last frame, start from this picture; 0.5: a cut
} pc;
const int N = 16;
const ivec2 GRID = ivec2(8, 5);
void main() {
    ivec2 me = ivec2(gl_FragCoord.xy);
    bool caps = me.y >= GRID.y;
    me.y %= GRID.y;
    vec2 mid = (vec2(me) + 0.5) / vec2(GRID), lo = clamp(mid - 0.25, 0.0, 1.0), hi = clamp(mid + 0.25, 0.0, 1.0);
    vec3 m[N * N], sum = vec3(0.0);
    for (int j = 0; j < N; j++)
        for (int i = 0; i < N; i++) {
            vec2 at = mix(lo, hi, (vec2(i, j) + 0.5) / float(N)) * vec2(pc.size);
            vec3 c = clamp(texelFetch(image, clamp(ivec2(at), ivec2(0), pc.size - 1), 0).rgb, 0.0, 1.0);
            m[j * N + i] = c;
            sum += c;
        }
    vec3 want = sum / float(N * N);
    if (pc.fresh > 0.75) {
        color = caps ? vec4(1.0) : vec4(want, 1.0);
        return;
    }
    vec4 was = texelFetch(last, me, 0);
    const float rate = 0.35;
    vec3 allowed = was.rgb + rate * pc.dt;
    float most = max(want.r, max(want.g, want.b)), dark = max(was.r, max(was.g, was.b)), calm = min(max(was.a, 0.0) + pc.dt, 2.0);
    bool falls = any(lessThan(want, was.rgb * 0.9 - 0.01)); // (a real one: every picture ripples by a step up and down)
    bool jumps = any(greaterThan(want, was.rgb + 1.5 * pc.dt + 0.05)), modest = most < 0.45;
    bool goes_on = was.a < 0.0 && !falls && modest;                                          // a quick fade-in out of black
    bool begins = was.a >= 0.0 && calm >= 0.9 && dark < 0.05 && most >= 0.05 && modest;
    bool smooth_one = !goes_on && !begins && !falls && !jumps && (was.a < 0.0 || calm >= 0.4); // a gradual one: a room or a scene fades in
    if (begins || goes_on)
        allowed = max(want, allowed);
    else if (smooth_one)
        allowed = was.rgb + 1.5 * pc.dt;
    if (pc.fresh > 0.25)
        allowed = max(allowed, want); // a new shot: as it is (held to 0.55 a daylight shot came up yellow and dull)
    bool held = !smooth_one && any(greaterThan(want, allowed + 0.02));
    float state = pc.fresh > 0.25 && !held ? 1.0 : begins ? -1.0 : goes_on ? (was.a + pc.dt < 0.0 ? was.a + pc.dt : 1.0) : falls ? 0.0 : held ? min(calm, 0.4 - pc.dt) : calm;
    if (!caps) {
        color = vec4(min(want, allowed), state);
        return;
    }
    vec3 a = vec3(0.0), b = vec3(1.0); // the curves with which the region's means are what is allowed
    for (int k = 0; k < 12; k++) {
        vec3 half_way = (a + b) * 0.5, s = vec3(0.0);
        for (int i = 0; i < N * N; i++)
            s += m[i] * half_way / max(half_way + m[i] * (1.0 - half_way), 1e-5);
        bvec3 fits = lessThanEqual(s, allowed * float(N * N));
        a = mix(a, half_way, fits);
        b = mix(half_way, b, fits);
    }
    color = vec4(mix(vec3(1.0), a, greaterThan(want, allowed)), 1.0);
}
