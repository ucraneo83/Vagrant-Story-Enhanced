#version 450
#extension GL_GOOGLE_include_directive : require
// Vagrant Story Enhanced, "Reduced flashing": the finished picture under the curves of flash_level.frag, then the brightness setting (as brightness.frag).
layout(location = 0) in vec2 uv;
layout(location = 0) out vec4 color;
layout(binding = 0) uniform sampler2D image;
layout(binding = 1) uniform sampler2D level;
layout(binding = 2) uniform sampler2D unused;
layout(push_constant) uniform Push {
    ivec2 origin; // the view's top-left corner in the window
    float factor; // the curve's slope at black (brightness.glsl)
    float on;     // the brightness curve runs
} pc;
#include "brightness.glsl"
void main() {
    vec3 c = max(texelFetch(image, ivec2(gl_FragCoord.xy) - pc.origin, 0).rgb, vec3(0.0));
    // the lower five rows hold the regions' curves; each point takes the strictest of the 3 x 3 regions around it (they overlap), smoothly from one to the next
    const ivec2 n = ivec2(8, 5);
    vec2 at = clamp(uv * vec2(n) - 0.5, vec2(0.0), vec2(n - 1));
    ivec2 a = ivec2(at);
    vec2 f = smoothstep(0.0, 1.0, at - vec2(a));
    vec3 k[4] = vec3[4](vec3(1.0), vec3(1.0), vec3(1.0), vec3(1.0));
    for (int y = -1; y <= 2; y++)
        for (int x = -1; x <= 2; x++) {
            vec3 v = texelFetch(level, clamp(a + ivec2(x, y), ivec2(0), n - 1) + ivec2(0, n.y), 0).rgb;
            if (x < 2 && y < 2) k[0] = min(k[0], v);
            if (x > -1 && y < 2) k[1] = min(k[1], v);
            if (x < 2 && y > -1) k[2] = min(k[2], v);
            if (x > -1 && y > -1) k[3] = min(k[3], v);
        }
    vec3 hold = mix(mix(k[0], k[1], f.x), mix(k[2], k[3], f.x), f.y);
    if (min(hold.r, min(hold.g, hold.b)) < 1.0) {
        c = min(c, vec3(1.0));
        c = c * hold / max(hold + c * (1.0 - hold), vec3(1e-5));
    }
    color = vec4(pc.on > 0.5 ? brightness(c, pc.factor) : c, 1.0);
}
