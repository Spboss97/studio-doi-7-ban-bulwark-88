// Shared by the shaders of the skills. Every effect is a pure function of its age, so it can be stopped, wound back and photographed at any moment.
#include "common.gdshaderinc"
uniform vec3 c1 : source_color = vec3(1.0);      // the bright colour
uniform vec3 c2 : source_color = vec3(0.3);      // the deep one
uniform float k = 0.0;                           // share of its life, 0 to 1
uniform float t = 0.0;                           // seconds since it began
uniform float fade = 1.0;                        // how much of it is there
uniform float seed = 0.0;
uniform float power = 1.0;
const float PI2 = 6.2831853;
float sat(float x) { return clamp(x, 0.0, 1.0); }
float line_(float d, float w) { float a = fwidth(d) + 1e-5; return 1.0 - smoothstep(w - a, w + a, abs(d)); }
// Nearest and second nearest seeds of a plane strewn with them, and which one it is.
vec3 vor(vec2 p) { vec2 i = floor(p), f = fract(p); float d = 9.0, e = 9.0, id = 0.0; for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) { vec2 g = vec2(float(x), float(y)); float h = hash2(i + g + seed); vec2 r = g + vec2(h, hash2(i + g + 31.7 + seed)) - f; float q = length(r); if (q < d) { e = d; d = q; id = h; } else if (q < e) e = q; } return vec3(d, e, id); }
