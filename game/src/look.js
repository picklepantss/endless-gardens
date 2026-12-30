// The look: painted vertex light × tiling textures, sun-coloured fog, one small shadow map for the puppets,
// and a soft low-resolution glow like an old console through a good television.
import * as THREE from 'three';

export const SUN = new THREE.Vector3(-.2193, .4226, -.8794).normalize();          // where the light comes from. every place may move it: see dress()
const C = (r, g, b) => new THREE.Vector3(r, g, b);
export const look = {
  uTime: { value: 0 }, uWind: { value: 1 }, uSun: { value: SUN }, uFog: { value: 1 },
  uFogC: { value: [C(), C(), C(), C()] }, uFogP: { value: new THREE.Vector4() }, uSunC: { value: C() }, uRimC: { value: C() }, uLampC: { value: C() },
  uShadowMap: { value: null }, uShadowMat: { value: new THREE.Matrix4() }, uShadowOn: { value: 1 },
  uDay: { value: C() }, uRings: { value: Array.from({ length: 8 }, () => new THREE.Vector4(0, 0, -99, 0)) }, uNell: { value: new THREE.Vector3() }, uNear: { value: 0 }, uPart: { value: 0 }
};
// What an evening is made of. A place gives only what differs from the garden's.
export const EVENING = {
  sun: [-.2193, .4226, -.8794], sunC: [1.62, 1.06, .64], rimC: [1.5, .80, .42], lampC: [.30, .255, .205],
  fog: { near: [[.60, .31, .20], [.95, .62, .35]], far: [[.32, .19, .13], [.52, .32, .19]], from: 11, k: .0080, thin: .10, most: .93 },
  grade: { exp: .86, dark: .62, lift: [.017, .009, .004], warm: [1.10, .99, .88], edge: [.80, .72, .66], glow: 1 },
  sky: { map: 'sky', tint: [1, 1, 1], glow: { az: -6, el: 10, size: 560, c: [1, .60, .33], a: .46 }, disc: { map: 'sun', az: -6, el: 10.2, size: 238, c: [1.08, .86, .64] }, clouds: [[460, 34, -9, 6.3, .0011, .0, .95], [380, 22, 2, 11.5, .0017, .4, .9], [520, 26, -14, 15.5, .0008, .7, .7]] },
  motes: [1.7, 1.12, .60], petals: 46
};
export function evening(o = {}) { const E = EVENING, m = (a, b) => b === null ? null : { ...a, ...(b || {}) }; return { ...E, ...o, fog: m(E.fog, o.fog), grade: m(E.grade, o.grade), sky: m(E.sky, o.sky) }; }
// put a place's light on. k < 1 eases toward it
export function dress(E, post, k = 1) {
  const v = (u, a) => k >= 1 ? u.set(...a) : u.lerp(V3.set(...a), k), f = E.fog, g = E.grade; v(SUN, E.sun); SUN.normalize(); v(look.uSunC.value, E.sunC); v(look.uRimC.value, E.rimC); v(look.uLampC.value, E.lampC); v(look.uDay.value, E.day || [0, 0, 0]);
  [f.near[0], f.near[1], f.far[0], f.far[1]].forEach((c, i) => v(look.uFogC.value[i], c)); const q = look.uFogP.value; q.x += (f.from - q.x) * k; q.y += (f.k - q.y) * k; q.z += (f.thin - q.z) * k; q.w += (f.most - q.w) * k;
  if (post) { const u = post.out.uniforms; u.uGrade.value.x += (g.exp - u.uGrade.value.x) * k; u.uGrade.value.y += (g.dark - u.uGrade.value.y) * k; u.uGrade.value.z += (g.glow - u.uGrade.value.z) * k; v(u.uLift.value, g.lift); v(u.uWarm.value, g.warm); v(u.uEdge.value, g.edge); }
}
const V3 = C();
const FOG = /* glsl */`
uniform vec3 uSun; uniform float uFog; uniform vec3 uFogC[4]; uniform vec4 uFogP;          // fog colours: toward the sun, high and low; away from it, high and low
vec3 fogTint(vec3 dir){ float s = max(dot(normalize(dir.xz + 1e-5), normalize(uSun.xz)), -1.0) * .5 + .5; float lo = 1.0 - smoothstep(-.02, .35, dir.y);
  vec3 near = mix(uFogC[0], uFogC[1], lo), far = mix(uFogC[2], uFogC[3], lo); return mix(far, near, pow(s, 3.2)); }
vec3 applyFog(vec3 c, vec3 wp){ vec3 v = wp - cameraPosition; float d = length(v); vec3 dir = v / d; float low = exp(-max(wp.y, 0.) * uFogP.z);
  float f = 1. - exp(-max(d - uFogP.x, 0.) * uFogP.y * (.55 + .45 * low) * uFog); f = min(f, uFogP.w); return mix(c, fogTint(dir), f); }`;
const SHADOW = /* glsl */`
uniform sampler2D uShadowMap; uniform mat4 uShadowMat; uniform float uShadowOn; uniform vec3 uDay;          // uDay: a little more sky than there was when the light was painted
float puppetShadow(vec3 wp, float bias){ vec4 q = uShadowMat * vec4(wp, 1.); vec3 p = q.xyz * .5 + .5; if (p.x < .01 || p.x > .99 || p.y < .01 || p.y > .99 || p.z > 1.) return 0.;
  float s = 0.; for (int i = 0; i < 5; i++) { vec2 o = i == 0 ? vec2(0.) : i == 1 ? vec2(.9, .4) : i == 2 ? vec2(-.4, .9) : i == 3 ? vec2(-.9, -.4) : vec2(.4, -.9); s += step(texture2D(uShadowMap, p.xy + o / 900.).r, p.z - bias * 2.46); }
  vec2 e = smoothstep(vec2(.5), vec2(.42), abs(p.xy - .5)); return s * .2 * e.x * e.y * uShadowOn; }
// how much of a baked light value came straight from the sun (warm) rather than the sky (cool)
vec3 shade(vec3 light, float s){ float sunny = clamp((light.r - light.b * 1.12) * 1.5, 0., 1.); return light * mix(vec3(1.), vec3(.40, .42, .50), s * sunny) + uDay; }`;

// Painted textures, fetched the first time anything asks for one. A place's own (its signs, its ground light) are put on the shelf when Nell walks in.
const tex = {}, waiting = new Set(); let loader = null, home = '', aniso = 4;
export function openTextures(renderer, base) { loader = new THREE.TextureLoader(); home = base; aniso = Math.min(4, renderer.capabilities.getMaxAnisotropy()); }
export function fetchTexture(n, dir = 'tex/') {
  const t = loader.load(home + dir + n + '.webp', () => done(), undefined, () => done(new Error(dir + n))); let done; const p = new Promise((ok, no) => { done = e => { waiting.delete(p); e ? no(e) : ok(); }; }); waiting.add(p); p.catch(() => { });
  t.colorSpace = /^ground_mask/.test(n) ? THREE.NoColorSpace : THREE.SRGBColorSpace; const still = /^(c_|shade|ground_|sun|face_|p_)/.test(n); t.wrapS = t.wrapT = still ? THREE.ClampToEdgeWrapping : THREE.RepeatWrapping; if (n === 'cloud') t.wrapT = THREE.ClampToEdgeWrapping; t.anisotropy = aniso; t.flipY = false; return t;
}
export const texture = n => tex[n] ||= fetchTexture(n);
export const texturesReady = async () => { while (waiting.size) await Promise.all([...waiting]); };
export const textures = tex;

// somebody has been over everything old with a fine brush and a pot of glitter
const GLINT = { oldstone: 1, stone: .7, bark: .9, hedge: .5 };
// the last coat: old stone is olive and dark, so that the sand in front of it and the sky behind it are not
const COAT = { oldstone: [.60, .70, .52], c_blossom: [1.0, 1.06, 1.04], c_straw: [1.05, 1.0, .86] };
const GLITTER = /* glsl */`
float h31(vec3 p){ p = fract(p * vec3(.1031, .1030, .0973)); p += dot(p, p.yxz + 33.33); return fract((p.x + p.y) * p.z); }
vec3 glint(vec3 wp, vec3 cam, float t, float k){ vec3 v = cam - wp; float d = length(v); if (d > 15.) return vec3(0.); float s = d < 2.6 ? 120. : d < 6. ? 62. : 28.; vec3 q = wp * s, i = floor(q); float r = h31(i); if (r > .030) return vec3(0.);
  vec3 f = fract(q) - .5; float dot_ = smoothstep(.46, .08, length(f)); float a = h31(i + 7.) * 6.283, tw = sin(a * 9. + dot(v / d, vec3(cos(a) * 34., 21., sin(a) * 34.)) + t * (.5 + r * 30.)); return vec3(1., .70, .32) * dot_ * pow(max(tw, 0.), 9.) * k * smoothstep(15., 7., d) * 1.0; }`;
// ---------------------------------------------------------------- the set (light already painted on)
export function setMaterial(name, gain, scale, coat, panes) {
  const lamp = name === 'lamp', card = name.startsWith('c_'), m = new THREE.ShaderMaterial({
    name, side: card ? THREE.DoubleSide : THREE.FrontSide, vertexColors: true,
    uniforms: { ...look, map: { value: lamp ? panes ? texture(panes) : null : texture(name) }, uGain: { value: lamp ? 1 : gain * scale }, uCoat: { value: new THREE.Vector3(...(coat?.[name] || COAT[name] || [1, 1, 1])) }, uFlash: { value: 0 }, uDim: { value: 1 } },
    defines: { ...(card ? { CARD: 1 } : {}), ...(lamp ? { LAMP: 1 } : {}), ...(lamp && panes ? { PANES: 1 } : {}), ...(GLINT[name] ? { GLINT: GLINT[name].toFixed(2) } : {}) },
    vertexShader: /* glsl */`
      varying vec2 vUv; centroid varying vec3 vC; varying vec3 vW; uniform float uTime, uWind; uniform vec3 uNell;
      #ifdef CARD
      attribute vec2 uv1;
      #endif
      void main(){ vUv = uv; vC = color.rgb; vec4 w = modelMatrix * vec4(position, 1.);
      #ifdef CARD
        float ph = uv1.y * 6.28; float g = sin(uTime * .7 + w.x * .22 + w.z * .17) * .5 + .5; w.xz += uv1.x * uWind * vec2(sin(uTime * 1.6 + ph) * .035 + g * .05, cos(uTime * 1.3 + ph * 1.7) * .03);
        vec2 d = w.xz - uNell.xz; float n = length(d); if (abs(w.y - uNell.y) < 1.2) w.xz += uv1.x * normalize(d + 1e-4) * smoothstep(.75, .0, n) * .22;
      #endif
        vW = w.xyz; gl_Position = projectionMatrix * viewMatrix * w; }`,
    fragmentShader: /* glsl */`
      varying vec2 vUv; centroid varying vec3 vC; varying vec3 vW; uniform sampler2D map; uniform vec3 uCoat; uniform float uGain, uFlash, uTime, uDim, uNear, uPart; uniform vec3 uNell; ${FOG} ${SHADOW} ${GLITTER}
      void main(){
      #ifdef LAMP
        vec3 c = vC * 4.0 * vec3(1.12, .64, .27) * uDim; c *= .94 + .06 * sin(uTime * 2.1 + vW.x * 3. + vW.y);
        #ifdef PANES
          // an arch with nothing behind it but light: somebody has begun on the evening there, and not got any further
          float b = dot(c, vec3(.333)), pale = smoothstep(.70, .77, c.b / max(c.r, .001)) * smoothstep(3.2, 2.5, b); if (pale > 0.) { float e = b / 2.; vec2 q = vec2(.54 + (vW.x - vW.z) * .013 + uTime * .0006, .81 - vW.y * .088); vec3 s = texture2D(map, q, 1.5).rgb; c = mix(c, mix(s * 3.4, vec3(1.55, 1.22, 1.45) * e, .42) * (.55 + .55 * e), pale); }
        #endif
        gl_FragColor = vec4(applyFog(c * 1.25, vW), 1.); return;
      #else
        vec4 t = texture2D(map, vUv);
        #ifdef CARD
          float nd = distance(vW, cameraPosition), dh = fract(52.98 * fract(dot(gl_FragCoord.xy, vec2(.0671, .00584)))); if (t.a < .45 || nd < .50 + .60 * dh) discard;          // leaves right in front of the lens step aside
          if (uPart * uNear > 0.) { vec3 a = uNell + vec3(0., .58, 0.) - cameraPosition, b = vW - cameraPosition; float k = dot(b, a) / dot(a, a); if (k < .93 && dh > .10 + smoothstep(.45, 1., length(b - a * k) / (uPart * (.4 + .6 * k)))) discard; }          // and where a place asks for it, so do the ones between the lens and Nell
        #endif
        vec3 l = shade(vC, puppetShadow(vW, .0035)); vec3 c = t.rgb * l * uGain * uCoat;
        #ifdef GLINT
          float cl = dot(c, vec3(.4, .5, .1)); c *= cl > .20 ? (.20 + (cl - .20) * .46) / cl : 1.; c *= mix(vec3(1.), vec3(1.09, .97, .92), smoothstep(.12, .30, cl));          // full sun on a whole wall is more than anybody needs
        #endif
        c += uFlash * vec3(1., .72, .35) * t.rgb;
        #ifdef GLINT
          c += glint(vW, cameraPosition, uTime, GLINT) * (.25 + dot(l, vec3(1.1)));
        #endif
        gl_FragColor = vec4(applyFog(c, vW), 1.);
      #endif
      }`
  }); return m;
}
// grass, sand or lavender where the mask is dark; paving where it is light; soil in the beds
const GROUND = { grass: 'lawn', stone: 'paving', soil: 'felt', grassC: [1.05, 1.02, .92], sandC: [.52, .345, .165], sandy: .62, stoneC: [.84, .76, .66], soilC: [.34, .22, .13], glint: .8, size: .34 };
export function groundMaterial(L, o = {}) { const g = { ...GROUND, ...o }, v = a => ({ value: C(...a) });
  return new THREE.ShaderMaterial({ uniforms: { ...look, lawn: { value: texture(g.grass) }, paving: { value: texture(g.stone) }, soil: { value: texture(g.soil) }, light: { value: tex.ground_light }, mask: { value: tex.ground_mask }, uGain: { value: L.scale }, uGrassC: v(g.grassC), uSandC: v(g.sandC), uStoneC: v(g.stoneC), uSoilC: v(g.soilC), uG: { value: C(g.sandy, g.glint, g.size) } },
    vertexShader: `varying vec2 vUv; varying vec3 vW; void main(){ vUv = uv; vec4 w = modelMatrix * vec4(position, 1.); vW = w.xyz; gl_Position = projectionMatrix * viewMatrix * w; }`,
    fragmentShader: /* glsl */`varying vec2 vUv; varying vec3 vW; uniform sampler2D lawn, paving, soil, light, mask; uniform float uGain, uTime; uniform vec3 uGrassC, uSandC, uStoneC, uSoilC, uG; ${FOG} ${SHADOW} ${GLITTER}
      void main(){ vec2 luv = vUv; vec3 m = texture2D(mask, luv).rgb; vec3 li = texture2D(light, luv).rgb;
        vec3 g = texture2D(lawn, vW.xz * .416667).rgb; g = mix(g, texture2D(lawn, vW.zx * .125 + .3).rgb, .35); float gl = dot(g, vec3(.4, .5, .1)); g = mix(g, vec3(1.22, 1.0, .66) * gl, .6); vec3 sand = uSandC * (.42 + gl * 1.75); g = mix(g * uGrassC, sand, clamp(uG.x + .30 * smoothstep(.3, .7, m.b), 0., 1.));
        vec3 p = texture2D(paving, vec2(vW.x, -vW.z) * uG.z).rgb; float e = m.r + (dot(p, vec3(.33)) - .30) * .55 * (1. - abs(m.r * 2. - 1.)); p *= uStoneC * (.9 + .35 * m.b);
        vec3 c = mix(g * 1.35, p, smoothstep(.42, .58, e)); vec3 so = texture2D(soil, vW.xz * .8).rgb * uSoilC; c = mix(c, so, smoothstep(.45, .75, m.g + (g.g - .2)) * (1. - smoothstep(.4, .6, e)));
        vec3 l = shade(li, puppetShadow(vW, .003)); gl_FragColor = vec4(applyFog(c * l * uGain + (uG.y > 0. ? glint(vW, cameraPosition, uTime, uG.y) * (.2 + l * 1.2) : vec3(0.)), vW), 1.); }` });
}
export function shadeMaterial(map, op, cloth) {     // folded, hung or still lying about: shadows
  return new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, uniforms: { ...look, map: { value: map }, uOp: { value: op }, uPh: { value: 0 } }, defines: cloth ? { CLOTH: 1 } : {},
    vertexShader: `varying vec2 vUv; varying vec3 vW; varying float vF; uniform float uTime, uPh, uWind; void main(){ vUv = uv; vec3 p = position; vF = 0.;
      #ifdef CLOTH
        float k = -p.y; float a = sin(uTime * 1.1 + uPh + p.x * 2. + p.z * 2.) * .10 + sin(uTime * 2.3 + uPh * 2. + p.y * 3.) * .035; p.x += a * k * uWind; p.z += a * k * .8 * uWind; vF = a * k;
      #endif
      vec4 w = modelMatrix * vec4(p, 1.); vW = w.xyz; gl_Position = projectionMatrix * viewMatrix * w; }`,
    fragmentShader: `varying vec2 vUv; varying vec3 vW; varying float vF; uniform sampler2D map; uniform float uOp; ${FOG} void main(){ float a = texture2D(map, vUv).a; vec3 c = vec3(.062, .036, .040) + vF * vec3(.16, .10, .10); c += vec3(.12, .07, .06) * smoothstep(.9, .3, a) ; gl_FragColor = vec4(applyFog(c, vW), a * uOp); }` });
}
export function waterMaterial(sky = 'sky') {
  return new THREE.ShaderMaterial({ uniforms: { ...look, sky: { value: texture(sky) }, noise: { value: texture('felt') } },
    vertexShader: `varying vec2 vUv; varying vec3 vW; void main(){ vUv = uv; vec4 w = modelMatrix * vec4(position, 1.); vW = w.xyz; gl_Position = projectionMatrix * viewMatrix * w; }`,
    fragmentShader: /* glsl */`varying vec2 vUv; varying vec3 vW; uniform sampler2D sky, noise; uniform float uTime; uniform vec4 uRings[8]; ${FOG}
      vec3 skyAt(vec3 d){ float az = atan(d.x, -d.z) / 6.28318 + .5, el = degrees(asin(clamp(d.y, -1., 1.))); return texture2D(sky, vec2(az, clamp((78. - el) / 90., .01, .99))).rgb; }
      void main(){ vec3 v = normalize(vW - cameraPosition); vec2 p = vW.xz; vec2 n = (texture2D(noise, p * .11 + uTime * vec2(.006, .004)).rg - .6) * .25; n += vec2(sin(p.y * 5. + uTime * .9 + sin(p.x * 2.)), sin(p.x * 4. - uTime * .7)) * .012;
        float ring = 0.; for (int i = 0; i < 8; i++) { vec4 r = uRings[i]; float t = uTime - r.z; if (t < 0. || t > 5.) continue; vec2 d = p - r.xy; float q = length(d), w = q - t * 1.15; float a = exp(-w * w * 26.) * sin(w * 24.) * exp(-t * .8) * r.w; n += d / (q + .01) * a * .34; ring += abs(a); }
        vec3 N = normalize(vec3(n.x, 1., n.y)); vec3 R = reflect(v, N); R.y = abs(R.y) + .02; float fr = .10 + .74 * pow(1. - max(dot(-v, N), 0.), 3.4); float weed = texture2D(noise, p * .23 + n * .5).g; vec3 deep = mix(vec3(.050, .040, .020), vec3(.150, .115, .045), smoothstep(.45, 1., length(vUv - .5) * 2. + (weed - .6) * .9));
        float sun = pow(max(dot(normalize(R * vec3(1., 1.7, 1.)), normalize(vec3(uSun.x * .5, .28, uSun.z))), 0.), 90.); vec3 c = mix(deep, skyAt(R) * vec3(1., .88, .74), fr) + vec3(1., .62, .30) * sun * 1.3 + ring * .10; float edge = smoothstep(.93, 1., length(vUv - .5) * 2.); c = mix(c, deep * .4, edge * .7); gl_FragColor = vec4(applyFog(c, vW), 1.); }` });
}

// ---------------------------------------------------------------- the puppets (lit live, from the baked ground beneath them)
// plain: flat white studio light, for looking at a puppet honestly (nell.html)
export function puppetMaterial(name, gain, probe, plain) {
  const eye = name.startsWith('eye'); return new THREE.ShaderMaterial({ name, vertexColors: true, side: THREE.FrontSide, defines: { ...(plain ? { PLAIN: 1 } : {}), ...(probe.solid || plain ? {} : { STEPS_ASIDE: 1 }), ...(name === 'eye_nell' ? { NELL_EYE: 1 } : eye ? { EYE: 1 } : name === 'metal' ? { METAL: 1 } : name === 'hair' ? { HAIR: 1 } : {}) },
    uniforms: { ...look, map: { value: texture(name) }, uGain: { value: gain }, uAmb: probe.amb, uSunny: probe.sun, uTint: probe.tint || { value: new THREE.Color(1, 1, 1) }, ...(name === 'eye_nell' ? { uGaze: { value: new THREE.Vector4() } } : {}) },
    vertexShader: /* glsl */`#include <common>
      #include <skinning_pars_vertex>
      varying vec2 vUv; centroid varying vec3 vC, vN; varying vec3 vW;
      void main(){ vUv = uv; vC = color.rgb;
        #include <skinbase_vertex>
        #include <beginnormal_vertex>
        #include <skinnormal_vertex>
        #include <begin_vertex>
        #include <skinning_vertex>
        vec4 w = modelMatrix * vec4(transformed, 1.); vW = w.xyz; vN = normalize(mat3(modelMatrix) * objectNormal); gl_Position = projectionMatrix * viewMatrix * w; }`,
    fragmentShader: /* glsl */`varying vec2 vUv; centroid varying vec3 vC, vN; varying vec3 vW; uniform sampler2D map; uniform float uGain, uSunny, uNear; uniform vec3 uNell, uAmb, uTint, uSunC, uRimC, uLampC; ${FOG} ${SHADOW}
      #ifdef NELL_EYE
        uniform vec4 uGaze;
      #endif
      void main(){ vec2 uv = vUv;
      #ifdef STEPS_ASIDE
        if (uNear > 0.) { float dh = fract(52.98 * fract(dot(gl_FragCoord.xy, vec2(.0671, .00584)))); vec3 b = vW - cameraPosition; if (length(b) < uNear * (.55 + .5 * dh)) discard;          // nobody but Nell may fill the lens while she is walking about
          vec3 a = uNell + vec3(0., .78, 0.) - cameraPosition; float k = dot(b, a) / dot(a, a); if (k > 0. && k < .84) { vec3 q = b / k - a; q.y *= .62; if (dh < .86 * (1. - smoothstep(.42, .88, length(q))) * smoothstep(.84, .70, k)) discard; } }          // or stand between it and her: one sees her through them
      #endif
      #ifdef NELL_EYE
        uv = uv.x > 1.5 ? uv - vec2(2., 0.) - uGaze.zw : uv - uGaze.xy;       // the eye keeps still and the iris slides in it, so the lids can cast a shade that stays put
      #endif
        vec3 a = texture2D(map, uv).rgb * vC * uGain * uTint; vec3 N = normalize(vN), V = normalize(cameraPosition - vW); if (!gl_FrontFacing) N = -N; float nl = dot(N, uSun);
        float sh = uSunny * (1. - puppetShadow(vW + N * .03, .006) * smoothstep(-.1, .3, nl)); float w = max((nl + .28) / 1.28, 0.); w *= w;
        vec3 up = mix(vec3(.52, .30, .27), vec3(1.), N.y * .5 + .5), amb = uAmb + uDay * 2.6; vec3 l = mix(amb, vec3(dot(amb, vec3(.4, .45, .15))) * vec3(1.06, 1., .90), .45) * up * 1.45 + uSunC * w * sh;
        l += uLampC * pow(max(dot(N, V), 0.), 1.5);          // a small lamp by the camera, so that faces with their backs to the sun can still be read
        float back = max(dot(uSun.xz, -V.xz), 0.); float rim = pow(1. - max(dot(N, V), 0.), 2.6) * (.25 + 1.1 * back) * smoothstep(-.55, .35, nl); l += uRimC * rim * (.22 + .78 * sh); vec3 c = a * l;
      #ifdef PLAIN
        float key = max(dot(N, normalize(vec3(.55, .62, .85))), 0.), fil = max(dot(N, normalize(vec3(-.8, .15, .6))), 0.); c = a * (vec3(.44) * mix(.72, 1., N.y * .5 + .5) + vec3(.62) * key + vec3(.16) * fil);
      #endif
      #ifdef EYE
        vec3 H = normalize(V + vec3(-.35, .75, .1) + uSun * .25); c = a * (uAmb * 2.0 + vec3(.5, .4, .3) * sh + .12); c += vec3(1., .93, .80) * smoothstep(.962, .985, dot(N, H)) * .95 + vec3(.5, .35, .3) * pow(1. - max(dot(N, V), 0.), 3.) * .35;
        #ifdef PLAIN
          c = a * .86 + vec3(1.) * smoothstep(.962, .985, dot(N, H)) * .95; gl_FragColor = vec4(c, 1.); return;
        #endif
      #endif
      #ifdef NELL_EYE
        c = a * (l * .72 + uAmb * .42 + .05); vec2 q = (uv - .5) / .233; float gl = 1. - smoothstep(.085, .145, length((q - vec2(-.34, -.36)) * vec2(1., .86)));       // one small dab of light, in the same place in both
        #ifdef PLAIN
          c = a * 1.02;
        #endif
        c = mix(c, vec3(1., .93, .82) * (.62 + .3 * dot(uAmb, vec3(.5))), gl * .82);
      #endif
      #ifdef METAL
        vec3 H = normalize(V + uSun); c += a * vec3(1., .85, .6) * (pow(max(dot(N, H), 0.), 22.) * 1.6 * sh + pow(max(dot(N, normalize(V + vec3(0., 1., 0.))), 0.), 12.) * .55);
      #endif
      #ifdef HAIR
        vec3 T = cross(N, vec3(0., 1., 0.)); float tl = length(T), th = dot(T / max(tl, 1e-3), normalize(V + uSun)); c += a * vec3(1., .7, .45) * pow(max(1. - th * th, 0.), 18.) * .40 * smoothstep(.25, .85, tl) * sh;
      #endif
      #ifdef PLAIN
        gl_FragColor = vec4(c, 1.); return;
      #endif
      #ifdef STEPS_ASIDE
        float cl = dot(c, vec3(.35, .5, .15)); c *= cl > .58 ? (.58 + (cl - .58) * .36) / cl : 1.;          // pale wool in full sun
      #endif
        gl_FragColor = vec4(applyFog(c, vW), 1.); }` });
}

// ---------------------------------------------------------------- sky
export function buildSky(K) {
  const g = new THREE.Group(), add = (m, o) => { m.renderOrder = o; m.frustumCulled = false; g.add(m); return m; };
  add(new THREE.Mesh(new THREE.SphereGeometry(700, 48, 32), new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, depthTest: false, uniforms: { sky: { value: texture(K.map) }, uTint: { value: C(...K.tint) }, uTurn: { value: K.turn || 0 } },
    vertexShader: `varying vec3 vD; void main(){ vD = position; gl_Position = projectionMatrix * mat4(mat3(viewMatrix)) * vec4(position, 1.); }`,
    fragmentShader: `varying vec3 vD; uniform sampler2D sky; uniform vec3 uTint; uniform float uTurn; void main(){ vec3 d = normalize(vD); float az = atan(d.x, -d.z) / 6.28318 + .5 + uTurn, el = degrees(asin(d.y)); vec2 u = vec2(az, clamp((78. - el) / 90., .004, .996)); gl_FragColor = vec4(textureGrad(sky, u, vec2(.0006, 0.), vec2(0., .0012)).rgb * 1.04 * uTint, 1.); }` })), -10);
  const flat = (w, h, az, el, map, frag, order) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.ShaderMaterial({ transparent: true, depthWrite: false, depthTest: false, uniforms: { map: { value: map }, uTime: look.uTime }, vertexShader: `varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix * mat4(mat3(viewMatrix)) * modelMatrix * vec4(position, 1.); }`, fragmentShader: `varying vec2 vUv; uniform sampler2D map; uniform float uTime; void main(){ ${frag} }` }));
    const a = THREE.MathUtils.degToRad(az), e = THREE.MathUtils.degToRad(el); m.position.set(Math.sin(a) * Math.cos(e), Math.sin(e), -Math.cos(a) * Math.cos(e)).multiplyScalar(500); m.lookAt(0, 0, 0); return add(m, order); }, V = a => `vec3(${a.map(q => q.toFixed(3)).join(',')})`;
  const G = K.glow, D = K.disc; if (G) flat(G.size, G.size, G.az, G.el, null, `float r = length(vUv - .5) * 2.; float a = pow(max(1. - r, 0.), 2.2); gl_FragColor = vec4(${V(G.c)} * a * ${G.a.toFixed(3)}, a * ${G.a.toFixed(3)});`, -9).material.blending = THREE.AdditiveBlending;
  if (D) flat(D.size, D.size, D.az, D.el, texture(D.map), `vec4 t = texture2D(map, vec2(vUv.x, 1. - vUv.y)); gl_FragColor = vec4(t.rgb * ${V(D.c)}, t.a);`, -8);
  for (const [w, h, az, el, sp, off, op] of K.clouds || []) flat(w, h, az, el, texture('cloud'), `vec4 t = texture2D(map, vec2(vUv.x * .8 + ${off.toFixed(2)} + uTime * ${sp.toFixed(4)}, 1. - vUv.y)); float e = smoothstep(0., .22, vUv.x) * smoothstep(1., .78, vUv.x); gl_FragColor = vec4(t.rgb * 1.02 * ${V(K.cloudC || [1, 1, 1])}, t.a * e * ${op.toFixed(2)});`, -7);
  const sk = new THREE.Scene(); sk.add(g); sk.free = () => g.traverse(o => { o.geometry?.dispose(); o.material?.dispose(); }); return sk;
}

// ---------------------------------------------------------------- shadow of the puppets only, and only of the ones who are about: nine metres either side of her, twelve before and behind
export class PuppetShadow {
  constructor() { this.rt = new THREE.WebGLRenderTarget(1024, 1024, { minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter, type: THREE.FloatType, format: THREE.RedFormat }); this.cam = new THREE.OrthographicCamera(-9, 9, 9, -9, 18, 42); look.uShadowMap.value = this.rt.texture;
    this.mat = new THREE.ShaderMaterial({ vertexShader: `#include <common>
      #include <skinning_pars_vertex>
      varying float vZ; void main(){
      #include <skinbase_vertex>
      #include <begin_vertex>
      #include <skinning_vertex>
      gl_Position = projectionMatrix * modelViewMatrix * vec4(transformed, 1.); vZ = gl_Position.z * .5 + .5; }`, fragmentShader: 'varying float vZ; void main(){ gl_FragColor = vec4(vZ, 0., 0., 1.); }', side: THREE.DoubleSide }); this.white = new THREE.Color(1, 1, 1); }
  render(r, scene, at) { const c = this.cam; c.position.copy(at).addScaledVector(SUN, 30); c.up.set(0, 1, 0); c.lookAt(at); c.updateMatrixWorld(); c.layers.set(1); look.uShadowMat.value.multiplyMatrices(c.projectionMatrix, c.matrixWorldInverse);
    const o = scene.overrideMaterial, bg = r.getClearColor(new THREE.Color()), ba = r.getClearAlpha(); scene.overrideMaterial = this.mat; r.setRenderTarget(this.rt); r.setClearColor(this.white, 1); r.clear(); r.render(scene, c); scene.overrideMaterial = o; r.setRenderTarget(null); r.setClearColor(bg, ba); }
}

// ---------------------------------------------------------------- glass between us and the set
export class Post {
  constructor(renderer) { this.r = renderer; this.lines = 720; this.scene = new THREE.Scene(); this.cam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1); this.quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2)); this.quad.frustumCulled = false; this.scene.add(this.quad);
    const V = 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = vec4(position.xy, 0., 1.); }', M = (u, f) => new THREE.ShaderMaterial({ uniforms: u, vertexShader: V, fragmentShader: 'varying vec2 vUv; ' + f, depthTest: false, depthWrite: false });
    this.bright = M({ t: { value: null }, px: { value: new THREE.Vector2() } }, 'uniform sampler2D t; uniform vec2 px; void main(){ vec3 c = vec3(0.); for (int x = -1; x <= 1; x += 2) for (int y = -1; y <= 1; y += 2) c += min(texture2D(t, vUv + px * vec2(x, y)).rgb, 3.); c *= .25; float l = dot(c, vec3(.4, .4, .2)); gl_FragColor = vec4(c * smoothstep(.42, 1.05, l), 1.); }');
    this.blur = M({ t: { value: null }, d: { value: new THREE.Vector2() } }, 'uniform sampler2D t; uniform vec2 d; void main(){ vec3 c = texture2D(t, vUv).rgb * .20; float w[4]; w[0] = .165; w[1] = .115; w[2] = .075; w[3] = .045; for (int i = 0; i < 4; i++) { vec2 o = d * (float(i) * 1.6 + 1.3); c += (texture2D(t, vUv + o).rgb + texture2D(t, vUv - o).rgb) * w[i]; } gl_FragColor = vec4(c, 1.); }');
    this.out = M({ t: { value: null }, b1: { value: null }, b2: { value: null }, uIris: { value: 0 }, uIrisC: { value: new THREE.Vector2(.5, .5) }, uAsp: { value: 1 }, uFlat: { value: 0 }, uTime: look.uTime, uGrade: { value: new THREE.Vector3() }, uLift: { value: C() }, uWarm: { value: C() }, uEdge: { value: C() } }, /* glsl */`uniform sampler2D t, b1, b2; uniform float uIris, uAsp, uFlat, uTime; uniform vec2 uIrisC; uniform vec3 uGrade, uLift, uWarm, uEdge;
      vec3 toS(vec3 c){ return mix(c * 12.92, 1.055 * pow(max(c, 1e-5), vec3(1. / 2.4)) - .055, step(.0031308, c)); }
      void main(){ vec3 c = texture2D(t, vUv).rgb; c += (texture2D(b1, vUv).rgb * .24 + texture2D(b2, vUv).rgb * .34) * uGrade.z;
        c *= uGrade.x; float l = dot(c, vec3(.3, .55, .15)); c *= mix(uGrade.y, 1.12, smoothstep(.0, .34, l)); l = dot(c, vec3(.3, .55, .15));          // film stock: the darks go down, and stay brown
        float hot = smoothstep(.25, .85, (c.r - c.b) / max(c.r, .02)); c = mix(vec3(l) * mix(vec3(1.), vec3(1.10, .99, .84), hot), c, mix(1.08, .92, hot)); vec3 h = max(c - .62, 0.); c = min(c, .62) + .38 * (1. - exp(-h / .38 * 1.0)); // paper-soft shoulder
        c = mix(c, c * uWarm + uLift, 1. - smoothstep(0., .22, l));
        vec2 q = (vUv - .5) * vec2(1.05, 1.); c *= mix(vec3(1.), uEdge, smoothstep(.36, .88, length(q))); c = toS(clamp(c, 0., 1.));
        if (uIris > 0. && uFlat > .5) c = mix(c, vec3(.085, .045, .026), uIris); else if (uIris > 0.) { vec2 e = (vUv - uIrisC) * vec2(uAsp, 1.); float r = length(e) + .014 * sin(atan(e.y, e.x) * 9.) + .008 * sin(atan(e.y, e.x) * 23.); float rad = (1. - uIris) * 1.35; c = mix(vec3(.085, .045, .026), c, smoothstep(rad, rad - .05 - .1 * (1. - uIris), r)); }
        gl_FragColor = vec4(c, 1.); }`); }
  // `lines` is for a screen on its side. an upright one gets about as many dots, not as many lines
  size(w, h) { this.w = w; this.h = h; const k = Math.min(1, w / h < 1.2 ? this.lines * Math.sqrt(1.2 / (w * h)) : this.lines / h), rw = Math.max(2, Math.round(w * k)), rh = Math.max(2, Math.round(h * k)); for (const n of ['rt', 'a1', 'b1', 'a2', 'b2']) this[n]?.dispose(); const O = { type: THREE.HalfFloatType, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter };
    this.rt = new THREE.WebGLRenderTarget(rw, rh, { ...O, samples: this.msaa ?? 4 }); const q = (d) => new THREE.WebGLRenderTarget(Math.max(2, rw / d | 0), Math.max(2, rh / d | 0), { ...O, depthBuffer: false }); this.a1 = q(4); this.b1 = q(4); this.a2 = q(12); this.b2 = q(12); this.out.uniforms.uAsp.value = w / h; }
  pass(m, rt) { this.quad.material = m; this.r.setRenderTarget(rt); this.r.render(this.scene, this.cam); }
  render(scene, camera, sky, over) { const r = this.r; r.setRenderTarget(this.rt); r.clear(); if (sky) { r.render(sky, camera); r.clearDepth(); } r.render(scene, camera); if (over) { r.clearDepth(); r.render(over.scene, over.cam); } const B = this.blur.uniforms; this.bright.uniforms.t.value = this.rt.texture; this.bright.uniforms.px.value.set(1 / this.rt.width, 1 / this.rt.height); this.pass(this.bright, this.a1);
    const go = (s, d, w, h) => { B.t.value = s.texture; B.d.value.set(w, h); this.pass(this.blur, d); }; go(this.a1, this.b1, 1 / this.a1.width, 0); go(this.b1, this.a1, 0, 1 / this.a1.height); go(this.a1, this.a2, 1 / this.a2.width, 0); go(this.a2, this.b2, 0, 1 / this.a2.height); go(this.b2, this.a2, 1.4 / this.a2.width, 0); go(this.a2, this.b2, 0, 1.4 / this.a2.height);
    const O = this.out.uniforms; O.t.value = this.rt.texture; O.b1.value = this.a1.texture; O.b2.value = this.b2.texture; this.pass(this.out, null); }
}
