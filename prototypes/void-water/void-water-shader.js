// Standalone zero-dependency GLSL ES 3.00 module for ERT OS 4000 GROUND shader
// Item 9 (void-water): Hollow rock cavity + subtle porous wet sheen (no puddle, no material label on drawing).
// Uniform-compatible with GROUND in index.html (uV, uN, uB, uLo, uHi, uC, uK0..2, uG, uHK, uLoK, uFast, uSoil, uBody).

(function (root, factory) {
  if (typeof module === 'object' && module.exports) module.exports = factory();
  else root.ERTVoidWater = factory();
})(typeof globalThis !== 'undefined' ? globalThis : this, function () {
  'use strict';

  // Drop-in GLSL ES 3.00 snippets designed for GROUND FS in index.html
  const GLSL_HOLLOW_VOID = `
// Drop-in replacement for the \`if (hole)\` block inside GROUND look()
vec3 renderHollowVoid(vec3 o, vec3 d, float t, vec3 p, vec3 n, vec3 L, vec3 V, float sh, float ae, vec4 v, float uLnVal) {
  int steps = uFast > 0 ? 48 : 84;
  float st = uFast > 0 ? 0.018 : 0.012;
  float g = t;
  float prevG = t;
  bool back = false;
  for (int i = 0; i < 84; i++) {
    if (i >= steps) break;
    prevG = g;
    g += st;
    vec3 k = toQ(o + d * g);
    if (!solid(k)) break;
    if (vb(k) < 0.30) {
      // 4-step bisection for crisp rock-wall silhouette
      float lo = prevG, hi = g;
      for (int b = 0; b < 4; b++) {
        float mid = 0.5 * (lo + hi);
        if (vb(toQ(o + d * mid)) < 0.30) hi = mid; else lo = mid;
      }
      g = hi;
      back = true;
      break;
    }
  }
  float m = g - t;
  vec3 r = o + d * g;
  vec3 k = toQ(r);
  vec3 f = vec3(0.012, 0.045, 0.020);
  vec3 grad = vec3(
    (vol(k + vec3(f.x, 0.0, 0.0)).b - vol(k - vec3(f.x, 0.0, 0.0)).b) / (uB.x * 0.5),
    (vol(k + vec3(0.0, f.y, 0.0)).b - vol(k - vec3(0.0, f.y, 0.0)).b) / (uB.y * 0.5) * (f.x / f.y),
    -(vol(k + vec3(0.0, 0.0, f.z)).b - vol(k - vec3(0.0, 0.0, f.z)).b) / uB.z * (f.x / f.z)
  );
  vec3 gn = normalize(grad + 1e-5);
  // Fractured rock facets & strata crevices inside cavity walls
  vec4 rockCell = cel(r * vec3(13.0, 13.0, 18.0) + (fb(r * 9.0, 2) - 0.5) * 0.7);
  float rockCrack = ss(0.075, 0.0, rockCell.y);
  float rockGrain = fb(r * 22.0, 4);
  vec3 rockPerturb = (vec3(ns(r * 28.0), ns(r * 28.0 + 9.3), ns(r * 28.0 + 17.7)) - 0.5) * 0.75;
  gn = normalize(gn + rockPerturb + vec3(0.0, 0.0, (rockCell.z - 0.5) * 0.45));

  vec4 so = soil(r, uLnVal > 0.5 ? v.a : v.r);
  vec3 wallCol = mix(so.rgb * 0.74, mix(uK0, uK1, 0.42 + 0.45 * rockCell.z) * 0.78, 0.48);
  wallCol *= (0.62 + 0.56 * rockGrain) * (1.0 - 0.52 * rockCrack);

  // Depth-based cavity ambient occlusion + warm bounce from cut opening
  float cavityAO = exp(-m * 3.8) * (0.34 + 0.66 * ss(0.30, 0.58, ae));
  float rimBounce = ss(0.32, 0.0, m) * 0.28 * sh;
  vec3 innerLit = back
    ? lit(wallCol, gn, L, 0.34 * cavityAO + rimBounce, 0.04, V) * mix(1.45, 0.62, ss(0.0, 0.42, m))
    : vec3(0.022, 0.020, 0.019);

  // Fractured rock lip at cut aperture
  float lip = ss(0.45, 0.30, ae);
  float lipRough = fb(p * 30.0, 3);
  vec4 lipCell = cel(p * 18.0);
  vec3 lipCol = mix(uK0, uK1, 0.50 + 0.45 * lipRough) * (0.78 - 0.28 * ss(0.06, 0.0, lipCell.y));
  vec3 lipN = normalize(n + (vec3(ns(p * 32.0), ns(p * 32.0 + 7.0), ns(p * 32.0 + 13.0)) - 0.5) * 0.38);
  vec3 lipLit = lit(lipCol, lipN, L, sh, 0.06, V);
  return mix(innerLit, lipLit, lip * 0.68);
}
`;

  const GLSL_POROUS_MOISTURE = `
// Drop-in porous soil moisture shading (replaces blue puddle when !up && uLoK == 0)
// Keeps host soil color, darkens wet pores, and adds micro-pore grazing specular sheen.
void applyPorousMoisture(vec3 p, vec3 n, vec3 V, vec3 L, float wetStrength, inout vec3 soilRgb, inout float soilHeight, inout float specOut) {
  float w = clamp(wetStrength, 0.0, 1.0);
  if (w <= 0.001) return;
  vec4 pores = cel(p * vec3(28.0, 28.0, 34.0) + (fb(p * 11.0, 2) - 0.5) * 0.6);
  float micro = ns(p * 95.0);
  // Pore crevices sit along Voronoi edges (low pores.y) and fine inter-grain gaps
  float poreMask = clamp(ss(0.24, 0.02, pores.y) * 0.85 + ss(0.62, 0.92, micro) * 0.35, 0.0, 1.0);
  // Wet earth darkens primarily by optical darkening (no solid blue puddle)
  float wetDark = mix(1.0, 0.58 - 0.14 * poreMask, w);
  soilRgb *= wetDark;
  // Very subtle cool damp tint strictly inside wet crevices (barely perceptible, never a pool)
  soilRgb = mix(soilRgb, soilRgb * vec3(0.90, 0.97, 1.06), w * poreMask * 0.35);
  // Slightly smooth micro-roughness in saturated pores
  soilHeight = mix(soilHeight, soilHeight * 0.72, w * poreMask * 0.5);
  // Grazing Fresnel + micro-pore glint
  float fresnel = pow(1.0 - max(0.0, dot(n, V)), 3.2);
  float poreGlint = (0.14 + 0.52 * poreMask) * (0.45 + 0.55 * fresnel);
  specOut = max(specOut, mix(0.03, 0.42 * poreGlint, w));
}
`;

  function buildDemoFragmentShader(variant) {
    const isAfter = variant === 'after';
    return `#version 300 es
precision highp float;
precision highp int;
precision highp sampler3D;
out vec4 O;
uniform vec2 uR;
uniform vec3 uE, uX, uU, uF;
uniform vec2 uS;
uniform vec3 uB, uLo, uHi, uC;
uniform float uNot, uFront;
uniform sampler3D uV, uN;
uniform vec3 uK0, uK1, uK2;
uniform vec4 uG;
uniform int uHK, uLoK, uBg, uFast;
uniform float uSoil, uBody, uLight, uMid;
uniform vec3 uTopC;

float h1(vec3 p){ return texelFetch(uN, ivec3(p) & 63, 0).r; }
vec3 h3(vec3 p){ return texelFetch(uN, ivec3(p) & 63, 0).gba; }
float ns(vec3 p){ vec3 i = floor(p), f = p - i; f = f * f * f * (f * (f * 6.0 - 15.0) + 10.0); return textureLod(uN, (i + f + 0.5) / 64.0, 0.0).r; }
float fb(vec3 p, int n){ float a = 0.5, s = 0.0, w = 0.0; for (int i = 0; i < 5; i++) { if (i >= n) break; s += a * ns(p); w += a; a *= 0.5; p = p * 2.03 + vec3(17.1, 3.7, 9.2); } return s / w; }
vec4 cel(vec3 p){ vec3 i = floor(p); float a = 9.0, b = 9.0, id = 0.0, r = 0.0; for (int z = -1; z < 2; z++) for (int y = -1; y < 2; y++) for (int x = -1; x < 2; x++) { vec3 c = i + vec3(x, y, z), h = h3(c); float d = length(c + 0.15 + 0.7 * h - p); if (d < a) { b = a; a = d; id = h.x; r = h.y; } else b = min(b, d); } return vec4(a, b - a, id, r); }
float ss(float a, float b, float t){ t = clamp((t - a) / (b - a), 0.0, 1.0); return t * t * (3.0 - 2.0 * t); }
vec3 toQ(vec3 p){ return vec3(p.x / uB.x * 0.5 + 0.5, p.y / uB.y * 0.5 + 0.5, -p.z / uB.z); }
vec4 vol(vec3 q){ return textureLod(uV, clamp(q, 0.0, 1.0), 0.0); }
vec3 jt(vec3 q){ vec3 p = q * vec3(uB.x * 2.0, uB.y * 2.0, uB.z); return vec3((ns(p * 6.0) + 0.5 * ns(p * 15.0 + 4.0) - 0.75) * 0.035 / uB.x, 0.0, (ns(p * 6.0 + 11.0) + 0.5 * ns(p * 15.0 + 19.0) - 0.75) * 0.06 / uB.z); }
float vb(vec3 q){ return vol(q + jt(q)).b; }
bool solid(vec3 q){ return all(greaterThanEqual(q, uLo - 1e-5)) && all(lessThanEqual(q, uHi + 1e-5)) && q.z >= 0.0; }
vec2 bx(vec3 o, vec3 d, out vec3 n){ vec3 a = vec3((uLo.x - 0.5) * 2.0 * uB.x, (uLo.y - 0.5) * 2.0 * uB.y, -uHi.z * uB.z), b = vec3((uHi.x - 0.5) * 2.0 * uB.x, (uHi.y - 0.5) * 2.0 * uB.y, -uLo.z * uB.z), k = 1.0 / (d + vec3(1e-7)), t = (a - o) * k, s = (b - o) * k, m = min(t, s), M = max(t, s); float x = max(m.x, max(m.y, m.z)); n = -sign(d) * step(vec3(x), m); return vec2(x, min(M.x, min(M.y, M.z))); }
float hit(vec3 o, vec3 d, out vec3 n, out float w, out float end){ vec2 t = bx(o, d, n); w = 0.0; end = t.y; if (t.y <= max(t.x, 0.0)) return -1.0; float a = max(t.x, 0.0) + 1e-4; vec3 q = toQ(o + d * a); if (solid(q)) { w = abs(n.z) > 0.5 && n.z > 0.0 && q.z < 0.004 ? 2.0 : 1.0; return a; } return -1.0; }
vec3 kol(float t){ return t < 0.5 ? mix(uK0, uK1, t * 2.0) : mix(uK1, uK2, t * 2.0 - 1.0); }
vec4 soil(vec3 p, float l){
  float w = fb(p * vec3(5.0, 5.0, 7.0), 3);
  float s = -p.z + 0.03 * sin(p.x * 4.0);
  float big = fb(p * 2.6 + 4.0, 3);
  float y = s * 17.0 + (w - 0.5) * 1.5;
  float b = ns(vec3(floor(y) * 3.7, 1.0, 2.0));
  float b2 = ns(vec3((floor(y) + 1.0) * 3.7, 1.0, 2.0));
  float band = mix(b, b2, ss(0.72, 1.0, fract(y)));
  float fine = fb(p * 42.0, 4), gr = ns(p * 190.0);
  float t = 0.5 + (band - 0.5) * uG.y * 1.15 + (big - 0.5) * 0.7 + (fine - 0.5) * 0.55 * uG.x + (l - uMid) * 0.42;
  vec3 c = kol(clamp(t, 0.0, 1.0));
  float h = fine * 0.9 + gr * 0.35 * uG.x + band * uG.y * 0.25;
  c *= 1.0 - 0.2 * uG.y * ss(0.1, 0.0, abs(fract(y) - 0.86));
  c *= 0.9 + 0.2 * mix(0.5, gr, uG.x);
  return vec4(c, h);
}
vec4 bodyBefore(vec3 p, float e, bool up){
  if (up) { float a = fb(p * 20.0, 4); return vec4(mix(vec3(0.72, 0.7, 0.69), vec3(0.99, 0.98, 0.95), a), a); }
  // Legacy blue water puddle look (Before)
  float a = fb(p * vec3(7.0, 7.0, 22.0), 4);
  return vec4(mix(vec3(0.02, 0.15, 0.27), vec3(0.10, 0.50, 0.68), a) + ss(0.62, 0.75, fb(p * vec3(16.0, 16.0, 40.0), 3)) * vec3(0.16, 0.28, 0.30), a * 0.5);
}
vec3 lit(vec3 c, vec3 n, vec3 l, float sh, float sp, vec3 v){
  float d = max(0.0, dot(n, l)) * sh;
  vec3 a = mix(vec3(0.30, 0.27, 0.25), vec3(0.42, 0.47, 0.56), n.z * 0.5 + 0.5);
  return c * (a + vec3(1.18, 1.10, 0.96) * d) + sp * pow(max(0.0, dot(n, normalize(l + v))), 48.0) * sh;
}
vec3 bump(vec3 p, vec3 n, float h, float hx, float hy, vec3 a, vec3 b, float e, float k){
  return normalize(n - k * ((hx - h) * a + (hy - h) * b) / e * 0.0035);
}
${isAfter ? GLSL_HOLLOW_VOID : ''}
${isAfter ? GLSL_POROUS_MOISTURE : ''}
vec3 sky(vec3 d, vec2 s){
  float r = length(s - vec2(0.5, 0.55));
  return mix(vec3(0.18, 0.22, 0.29), vec3(0.03, 0.04, 0.06), ss(0.0, 0.9, r));
}
vec3 look(vec3 o, vec3 d, vec2 s){
  vec3 L = normalize(vec3(-0.48, uFront > 0.0 ? -0.62 : 0.62, 0.78)), n;
  float w, end, t = hit(o, d, n, w, end);
  vec3 V = -d;
  if (t < 0.0) return sky(d, s);
  vec3 p = o + d * t, q = toQ(p);
  vec4 v = vol(q);
  v.b = vb(q);
  float e = v.b, ae = abs(e);
  bool hole = e > 0.0 && uHK == 1 && ae > 0.30 && w < 1.5;
  float sh = 1.0;
  vec3 a = abs(n.z) > 0.5 ? vec3(1.0, 0.0, 0.0) : normalize(cross(n, vec3(0.0, 0.0, 1.0))), b = cross(n, a);
  float E = 0.0022;
  vec3 c;
  if (hole) {
    ${isAfter
      ? 'c = renderHollowVoid(o, d, t, p, n, L, V, sh, ae, v, 0.0);'
      : `// Legacy solid-ish / simple void look (Before)
         vec4 so = soil(p, v.r);
         float rr = fb(p * 12.0, 3);
         c = lit(mix(vec3(0.14, 0.13, 0.12), so.rgb * 0.45, rr), n, L, 0.55, 0.0, V);`}
  } else {
    float s0 = w > 1.5 ? 0.0 : ss(0.14, 0.40, ae);
    vec4 m; float hx, hy; float sp = 0.03, ks = s0 * uBody; bool up = e > 0.0;
    for (int j = 0; j < 3; j++) {
      vec3 P = j == 1 ? p + a * E : j == 2 ? p + b * E : p;
      vec4 y = soil(P, v.r);
      ${isAfter
        ? `if (ks > 0.0 && !up && uLoK == 0) {
             float tmpSp = sp;
             applyPorousMoisture(P, n, V, L, ks, y.rgb, y.a, tmpSp);
             if (j == 0) sp = tmpSp;
           } else if (ks > 0.0 && up) {
             y = mix(y, bodyBefore(P, ae, true), ks);
           }`
        : `if (ks > 0.0) y = mix(y, bodyBefore(P, ae, up), ks);`}
      if (j == 0) { m = y; hx = y.a; hy = y.a; } else if (j == 1) hx = y.a; else hy = y.a;
    }
    ${isAfter ? '' : 'if (s0 > 0.0) { sp = mix(0.03, up ? 0.30 : 0.75, ks); m.rgb *= 1.0 - 0.35 * ss(0.1, 0.2, ae) * (1.0 - ss(0.22, 0.38, ae)); }'}
    if (w > 1.5) {
      vec3 tc = mix(uTopC * 0.80, uTopC * 1.15, fb(p * 9.0, 4));
      m.rgb = mix(tc, m.rgb, 0.22);
    } else {
      float top = ss(0.05, 0.0, q.z + (fb(p * 14.0, 3) - 0.5) * 0.03);
      m.rgb = mix(m.rgb, uTopC * 0.55 * (0.75 + 0.5 * ns(p * 60.0)), top * 0.70);
      m.rgb *= 1.0 - 0.20 * clamp(q.z, 0.0, 1.0);
    }
    vec3 nn = bump(p, n, m.a, hx, hy, a, b, E, w > 1.5 ? 0.8 : 1.0);
    c = lit(m.rgb, nn, L, sh, sp, V);
    if (n.x * n.x > 0.5) c *= 0.82;
  }
  return c;
}
void main(){
  vec2 s = gl_FragCoord.xy / uR, k = (s * 2.0 - 1.0) * uS;
  vec3 o = uE, d = normalize(uF + uX * k.x + uU * k.y);
  vec3 c = look(o, d, s) * uLight;
  c = max(c, 0.0);
  c = (c * (2.51 * c * 0.62 + 0.03)) / (c * (2.43 * c * 0.62 + 0.59) + 0.14) * 1.12;
  c = pow(clamp(c, 0.0, 1.0), vec3(0.97));
  O = vec4(c, 1.0);
}`;
  }

  function buildSyntheticVolume() {
    const NX = 96, NY = 24, NZ = 48;
    const data = new Float32Array(NX * NY * NZ * 4);
    for (let k = 0; k < NZ; k++) {
      const z = (k + 0.5) / NZ;
      for (let j = 0; j < NY; j++) {
        const y = (j + 0.5) / NY;
        for (let i = 0; i < NX; i++) {
          const x = (i + 0.5) / NX;
          // Left: high-resistivity cavity anomaly centered at (0.31, 0.22, 0.44) touching cut face y=0
          const dvx = (x - 0.31) / 0.13;
          const dvy = (y - 0.18) / 0.28;
          const dvz = (z - 0.44) / 0.19;
          const voidField = Math.max(0, 1.0 - Math.sqrt(dvx * dvx + dvy * dvy + dvz * dvz));

          // Right: low-resistivity damp porous zone centered at (0.69, 0.20, 0.52)
          const dwx = (x - 0.69) / 0.16;
          const dwy = (y - 0.20) / 0.30;
          const dwz = (z - 0.52) / 0.20;
          const wetField = Math.max(0, 1.0 - Math.sqrt(dwx * dwx + dwy * dwy + dwz * dwz));

          const e = voidField > 0.01 ? voidField * 0.92 : (wetField > 0.01 ? -wetField * 0.85 : 0);
          const rhoLog = 2.1 + 0.22 * Math.sin(z * 7.0) + e * 0.9;
          const idx = ((k * NY + j) * NX + i) * 4;
          data[idx] = rhoLog;
          data[idx + 1] = 1.0;
          data[idx + 2] = e;
          data[idx + 3] = 2.1 + 0.22 * Math.sin(z * 7.0);
        }
      }
    }
    return { NX, NY, NZ, data };
  }

  function createVoidWaterRenderer(canvas) {
    const gl = canvas.getContext('webgl2', { antialias: false, alpha: false, preserveDrawingBuffer: true });
    if (!gl) throw new Error('WebGL2 unavailable');
    const extFloat = gl.getExtension('OES_texture_float_linear');
    const VS = '#version 300 es\nvoid main(){ vec2 p=vec2(gl_VertexID==1?3.:-1.,gl_VertexID==2?3.:-1.); gl_Position=vec4(p,0.,1.); }';

    function compile(variant) {
      const mk = (type, src) => {
        const sh = gl.createShader(type);
        gl.shaderSource(sh, src);
        gl.compileShader(sh);
        if (!gl.getShaderParameter(sh, gl.COMPILE_STATUS)) {
          throw new Error(`${variant} shader compile failed: ${gl.getShaderInfoLog(sh)}`);
        }
        return sh;
      };
      const pr = gl.createProgram();
      gl.attachShader(pr, mk(gl.VERTEX_SHADER, VS));
      gl.attachShader(pr, mk(gl.FRAGMENT_SHADER, buildDemoFragmentShader(variant)));
      gl.linkProgram(pr);
      if (!gl.getProgramParameter(pr, gl.LINK_STATUS)) {
        throw new Error(`${variant} program link failed: ${gl.getProgramInfoLog(pr)}`);
      }
      const U = {};
      for (let i = 0, n = gl.getProgramParameter(pr, gl.ACTIVE_UNIFORMS); i < n; i++) {
        const name = gl.getActiveUniform(pr, i).name;
        U[name] = gl.getUniformLocation(pr, name);
      }
      return { pr, U };
    }

    const progs = { before: compile('before'), after: compile('after') };
    const vao = gl.createVertexArray();
    gl.bindVertexArray(vao);

    // Deterministic 64^3 noise texture matching GROUND
    const noise = new Uint8Array(64 * 64 * 64 * 4);
    let seed = 20270101;
    for (let i = 0; i < noise.length; i++) {
      seed = (Math.imul(seed ^ (seed >>> 15), 2246822519) + 2654435769) | 0;
      noise[i] = (seed ^ (seed >>> 13)) >>> 24;
    }
    const txN = gl.createTexture();
    gl.activeTexture(gl.TEXTURE1);
    gl.bindTexture(gl.TEXTURE_3D, txN);
    gl.texParameteri(gl.TEXTURE_3D, gl.TEXTURE_MIN_FILTER, gl.LINEAR);
    gl.texParameteri(gl.TEXTURE_3D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
    gl.texParameteri(gl.TEXTURE_3D, gl.TEXTURE_WRAP_S, gl.REPEAT);
    gl.texParameteri(gl.TEXTURE_3D, gl.TEXTURE_WRAP_T, gl.REPEAT);
    gl.texParameteri(gl.TEXTURE_3D, gl.TEXTURE_WRAP_R, gl.REPEAT);
    gl.texImage3D(gl.TEXTURE_3D, 0, gl.RGBA8, 64, 64, 64, 0, gl.RGBA, gl.UNSIGNED_BYTE, noise);

    const vol = buildSyntheticVolume();
    const txV = gl.createTexture();
    gl.activeTexture(gl.TEXTURE0);
    gl.bindTexture(gl.TEXTURE_3D, txV);
    const filter = extFloat ? gl.LINEAR : gl.NEAREST;
    gl.texParameteri(gl.TEXTURE_3D, gl.TEXTURE_MIN_FILTER, filter);
    gl.texParameteri(gl.TEXTURE_3D, gl.TEXTURE_MAG_FILTER, filter);
    gl.texParameteri(gl.TEXTURE_3D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
    gl.texParameteri(gl.TEXTURE_3D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
    gl.texParameteri(gl.TEXTURE_3D, gl.TEXTURE_WRAP_R, gl.CLAMP_TO_EDGE);
    gl.texImage3D(gl.TEXTURE_3D, 0, gl.RGBA32F, vol.NX, vol.NY, vol.NZ, 0, gl.RGBA, gl.FLOAT, vol.data);

    function draw(variant, opts = {}) {
      const { pr, U } = progs[variant === 'before' ? 'before' : 'after'];
      const W = canvas.width, H = canvas.height;
      const ry = opts.ry ?? -0.22, rx = opts.rx ?? 0.28;
      const B = [1.28, 0.44, 0.78];
      const cr = Math.cos(rx), sr = Math.sin(rx);
      const F = [Math.sin(ry) * cr, Math.cos(ry) * cr, -sr];
      const X = [Math.cos(ry), -Math.sin(ry), 0];
      const Up = [X[1] * F[2] - X[2] * F[1], X[2] * F[0] - X[0] * F[2], X[0] * F[1] - X[1] * F[0]];
      const dist = 3.55;
      const center = [0, 0, -B[2] * 0.46];
      const E = [center[0] - F[0] * dist, center[1] - F[1] * dist, center[2] - F[2] * dist];
      const sy = 0.25, sx = sy * (W / H);

      gl.viewport(0, 0, W, H);
      gl.useProgram(pr);
      gl.uniform2f(U.uR, W, H);
      gl.uniform3fv(U.uE, E);
      gl.uniform3fv(U.uX, X);
      gl.uniform3fv(U.uU, Up);
      gl.uniform3fv(U.uF, F);
      gl.uniform2f(U.uS, sx, sy);
      gl.uniform3fv(U.uB, B);
      gl.uniform3f(U.uLo, 0, 0, 0);
      gl.uniform3f(U.uHi, 1, 1, 1);
      gl.uniform3f(U.uC, 0.5, 0.5, 0.5);
      gl.uniform1f(U.uNot, 0);
      gl.uniform1f(U.uFront, F[1] >= 0 ? 1 : -1);
      gl.uniform1i(U.uV, 0);
      gl.uniform1i(U.uN, 1);
      gl.uniform3f(U.uK0, 148 / 255, 138 / 255, 118 / 255);
      gl.uniform3f(U.uK1, 200 / 255, 190 / 255, 166 / 255);
      gl.uniform3f(U.uK2, 234 / 255, 228 / 255, 210 / 255);
      gl.uniform4f(U.uG, 0.35, 0.72, 0.08, 0.45);
      gl.uniform1i(U.uHK, 1);
      gl.uniform1i(U.uLoK, 0);
      gl.uniform1i(U.uBg, 1);
      gl.uniform1i(U.uFast, opts.fast ? 1 : 0);
      gl.uniform1f(U.uSoil, 1.0);
      gl.uniform1f(U.uBody, 1.0);
      gl.uniform1f(U.uLight, 1.05);
      gl.uniform1f(U.uMid, 2.1);
      gl.uniform3f(U.uTopC, 0.74, 0.64, 0.46);
      gl.drawArrays(gl.TRIANGLES, 0, 3);
      if (opts.finish) gl.finish();
    }

    const syncPx = new Uint8Array(4);
    function benchmark(variant, frames = 20) {
      draw(variant, { finish: true });
      gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, syncPx);
      const t0 = performance.now();
      for (let i = 0; i < frames; i++) {
        draw(variant, { ry: -0.22 + (i - frames / 2) * 0.01, finish: true });
        gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, syncPx);
      }
      const total = performance.now() - t0;
      return { variant, frames, totalMs: +total.toFixed(2), avgMs: +(total / frames).toFixed(2) };
    }

    return { draw, benchmark };
  }

  return {
    GLSL_HOLLOW_VOID,
    GLSL_POROUS_MOISTURE,
    buildDemoFragmentShader,
    createVoidWaterRenderer
  };
});
