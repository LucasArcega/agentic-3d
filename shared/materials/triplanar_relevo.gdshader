shader_type spatial;
// Triplanar PBR material (world-space projection, no UVs needed) with relief via
// parallax occlusion mapping: each stone/tile "pops" out of the surface following the height map.
// Used by the library materials (pedra, rocha, telha). Maps: color, OpenGL normal, ARM, height.

uniform sampler2D albedo_tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D normal_tex : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D arm_tex : hint_default_white, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D height_tex : hint_default_white, filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec3 tint : source_color = vec3(1.0);
uniform float tex_scale = 0.33;          // repeats per meter
uniform float relief_depth = 0.05;       // relief depth, in meters
uniform int relief_steps : hint_range(4, 32) = 14;
uniform float normal_strength = 1.0;
uniform float blend_sharpness = 6.0;
// 0 = texture normals sit on the three world planes (flat masonry; flattens round shapes into facets),
// 1 = they sit on the mesh normal: use it on statues and anything curved
uniform float mesh_normal : hint_range(0.0, 1.0) = 0.0;
// weathering: moss on upward faces and grime/damp rising from the object's base
uniform sampler2D moss_tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform float moss_amount : hint_range(0.0, 1.0) = 0.0;
uniform vec3 moss_tint : source_color = vec3(0.55, 0.62, 0.4);
uniform float grime_height = 1.6;      // meters above the object's origin (model base)
uniform float grime_amount : hint_range(0.0, 1.0) = 0.0;
// wind-blown sand coating the foot of a piece (desert contact): blends toward dust_color up to foot_sand_height
uniform float foot_sand_amount : hint_range(0.0, 1.0) = 0.0;
uniform float foot_sand_height = 0.8;
uniform float foot_sand_base = 0.0; // height above the model origin where the piece meets the ground (e.g. a terrace)
uniform vec3 foot_sand_color : source_color = vec3(0.83, 0.55, 0.33); // the ground sand, not the stone's dust
uniform float variation = 0.18;         // large-scale tone variation (breaks up tiling)
// volumetric occlusion (AOVolume): inner corners, roof/ground joints; G = shelter from above (eaves)
uniform sampler3D ao_volume : filter_linear, repeat_disable;
uniform vec3 ao_origin = vec3(0.0);
uniform vec3 ao_size = vec3(1.0);
uniform float ao_strength = 0.0;
uniform float ao_lo = 0.22;             // openness treated as "enclosed" (corner)
uniform float ao_hi = 0.55;             // openness of a flat wall in the open
// drips below windows (ArchDetail per-vertex mask: COLOR.r = 1 - drip)
uniform float drip_amount = 0.0;
// peeling plaster revealing the masonry underneath
uniform sampler2D peel_albedo : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D peel_normal : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform float peel_amount = 0.0;
uniform float peel_scale = 0.33;
// albedo contrast around the texture's own average (< 1 tames blotchy photo stains that read as "camouflage")
uniform float albedo_contrast = 1.0;
// albedo saturation (< 1 pulls a too-red/purple photo texture toward its own gray before the tint)
uniform float albedo_saturation = 1.0;
uniform float roughness_floor : hint_range(0.0, 1.0) = 0.0; // matte stone: a glossy ARM reads as a pale sheen in the sun
uniform float specular_amount : hint_range(0.0, 1.0) = 0.5; // Godot default; dark rock: lower, or the sky reflection greys it
// horizontal sedimentary bands (sandstone, desert rock): world-height bands, warped by noise
uniform float strata_amount : hint_range(0.0, 1.0) = 0.0;
uniform float strata_spacing = 0.45;    // meters between bands
uniform vec3 strata_tint : source_color = vec3(1.08, 1.03, 0.92);
// light dust/sand settled on upward faces (ledges, folds, tops)
uniform float dust_amount : hint_range(0.0, 1.0) = 0.0;
uniform vec3 dust_color : source_color = vec3(0.91, 0.72, 0.44);
// wind ripples on sand (procedural normal, fades out with distance)
uniform float ripple_amount : hint_range(0.0, 1.0) = 0.0;
uniform float ripple_length = 0.12;     // wavelength (m)
uniform vec2 ripple_dir = vec2(0.9, 0.42);
// weathering (level 4): convex edges worn lighter / concave folds darker (screen-space curvature),
// spalls (freshly exposed lighter stone with a shadowed rim), hairline cracks, strata that fade by region
uniform float edge_wear : hint_range(0.0, 1.0) = 0.0;
uniform float spall_amount : hint_range(0.0, 1.0) = 0.0;
uniform float spall_scale = 0.5;        // patches per meter
uniform float crack_amount : hint_range(0.0, 1.0) = 0.0;
uniform float crack_scale = 0.35;
uniform float strata_patchiness : hint_range(0.0, 1.0) = 0.0;

varying vec3 wpos;
varying vec3 wnrm;
varying float local_y;
varying float drip;

void vertex() {
	wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	wnrm = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
	local_y = wpos.y - MODEL_MATRIX[3].y;
	drip = 1.0 - COLOR.r;
}

float hash(vec3 p) { return fract(sin(dot(p, vec3(127.1, 311.7, 74.7))) * 43758.5453); }
float vnoise(vec3 p) {
	vec3 i = floor(p); vec3 f = fract(p); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(mix(hash(i), hash(i + vec3(1, 0, 0)), f.x), mix(hash(i + vec3(0, 1, 0)), hash(i + vec3(1, 1, 0)), f.x), f.y),
		mix(mix(hash(i + vec3(0, 0, 1)), hash(i + vec3(1, 0, 1)), f.x), mix(hash(i + vec3(0, 1, 1)), hash(i + vec3(1, 1, 1)), f.x), f.y), f.z);
}

// Parallax march on one projection: returns the offset UV.
vec2 parallax(vec2 uv, vec3 v_ts, vec2 dx, vec2 dy) {
	if (relief_depth <= 0.0 || v_ts.z <= 0.05) {
		return uv;
	}
	float layer = 1.0 / float(relief_steps);
	// total UV offset to traverse the whole relief depth
	vec2 total = (v_ts.xy / v_ts.z) * relief_depth * tex_scale;
	vec2 delta = total * layer;
	vec2 cur = uv;
	float depth = 0.0;
	float h = 1.0 - textureGrad(height_tex, cur, dx, dy).r;
	float prev_h = h;
	for (int i = 0; i < 32; i++) {
		if (i >= relief_steps || depth >= h) {
			break;
		}
		prev_h = h;
		cur -= delta;
		depth += layer;
		h = 1.0 - textureGrad(height_tex, cur, dx, dy).r;
	}
	// interpolates between the last layer above and the first below the surface
	float after = h - depth;
	float before = prev_h - (depth - layer);
	float w = after / (after - before + 1e-4);
	return mix(cur, cur + delta, clamp(w, 0.0, 1.0));
}

// Darkens toward a neutral shadow instead of scaling the colour: a plain multiply turns thin cracks and pits on
// warm stone into saturated orange-brown lines that read as rust stains (level-4 review).
vec3 shade_neutral(vec3 c, float k) {
	float l = dot(c, vec3(0.3, 0.59, 0.11));
	return mix(c, mix(c, vec3(l), 0.6) * 0.35, clamp(k, 0.0, 1.0));
}

void fragment() {
	vec3 n = normalize(wnrm);
	vec3 cam = INV_VIEW_MATRIX[3].xyz;
	vec3 V = normalize(cam - wpos);
	vec3 w = pow(abs(n), vec3(blend_sharpness));
	w /= (w.x + w.y + w.z);

	// three projections: X (UV = zy), Y (UV = xz), Z (UV = xy). T/B = world axes of the UV, N = face axis.
	vec3 axN[3] = vec3[](vec3(sign(n.x), 0.0, 0.0), vec3(0.0, sign(n.y), 0.0), vec3(0.0, 0.0, sign(n.z)));
	vec3 axT[3] = vec3[](vec3(0.0, 0.0, 1.0), vec3(1.0, 0.0, 0.0), vec3(1.0, 0.0, 0.0));
	vec3 axB[3] = vec3[](vec3(0.0, 1.0, 0.0), vec3(0.0, 0.0, 1.0), vec3(0.0, 1.0, 0.0));
	vec2 uvs[3] = vec2[](wpos.zy, wpos.xz, wpos.xy);
	float ws[3] = float[](w.x, w.y, w.z);

	vec3 alb = vec3(0.0);
	vec3 arm = vec3(0.0);
	vec3 nrm = vec3(0.0);
	for (int k = 0; k < 3; k++) {
		if (ws[k] < 0.01) {
			continue;
		}
		vec2 uv = uvs[k] * tex_scale;
		vec2 dx = dFdx(uv);
		vec2 dy = dFdy(uv);
		vec3 v_ts = vec3(dot(V, axT[k]), dot(V, axB[k]), dot(V, axN[k]));
		vec2 puv = parallax(uv, v_ts, dx, dy);
		alb += textureGrad(albedo_tex, puv, dx, dy).rgb * ws[k];
		arm += textureGrad(arm_tex, puv, dx, dy).rgb * ws[k];
		vec3 tn = textureGrad(normal_tex, puv, dx, dy).rgb * 2.0 - 1.0;
		tn.xy *= normal_strength;
		// map normal (tangent) -> world, in this projection's frame
		nrm += (axT[k] * tn.x + axB[k] * tn.y + mix(axN[k], n, mesh_normal) * tn.z) * ws[k];
	}
	if (albedo_contrast != 1.0) {
		vec3 avg = textureLod(albedo_tex, vec2(0.5), 12.0).rgb;
		alb = max(mix(avg, alb, albedo_contrast), vec3(0.0));
	}
	if (albedo_saturation != 1.0) {
		alb = mix(vec3(dot(alb, vec3(0.299, 0.587, 0.114))), alb, albedo_saturation);
	}
	vec3 col = alb * tint;
	float roughness = max(arm.g, roughness_floor);
	if (strata_amount > 0.0) {
		float sy = wpos.y / strata_spacing + (vnoise(wpos * 0.25) - 0.5) * 1.6 + (vnoise(wpos * 2.0) - 0.5) * 0.25;
		float band = sin(sy * 6.2832) * 0.5 + 0.5;
		float thick = vnoise(vec3(0.0, floor(sy) * 3.7, 0.0)); // each band light or dark
		float reg = mix(1.0, smoothstep(0.35, 0.7, vnoise(wpos * 0.07 + vec3(7.0))), strata_patchiness);
		col *= mix(vec3(1.0), mix(vec3(2.0) - strata_tint, strata_tint, thick), band * strata_amount * reg);
	}
	if (ripple_amount > 0.0) {
		// direction swings with a broad noise, amplitude comes in patches and the profile is asymmetric (gentle
		// windward, steep lee): a constant sine reads as a printed wave texture (level-4 review)
		float sw = (vnoise(wpos * 0.045 + 7.0) - 0.5) * 0.9;
		vec2 d = normalize(vec2(ripple_dir.x * cos(sw) - ripple_dir.y * sin(sw), ripple_dir.x * sin(sw) + ripple_dir.y * cos(sw)));
		float ph = dot(wpos.xz, d) / ripple_length + (vnoise(wpos * 0.6) - 0.5) * 6.0 + (vnoise(wpos * 0.13 + 3.0) - 0.5) * 14.0; // two noise scales: no regular bands
		float fade = 1.0 - smoothstep(0.25, 1.0, fwidth(ph)); // no aliasing far away
		float patch = smoothstep(0.25, 0.75, vnoise(wpos * 0.08 + 11.0));
		float fr = fract(ph);
		float prof = fr < 0.7 ? fr / 0.7 : (1.0 - fr) / 0.3; // triangle: long windward ramp, short lee face
		float slope = (fr < 0.7 ? 0.6 : -1.4) * mix(0.35, 1.0, patch) * ripple_amount * fade * smoothstep(0.6, 0.95, n.y);
		slope *= 0.5 + 0.5 * prof;
		nrm += vec3(d.x, 0.0, d.y) * slope;
	}
	// volume occlusion: darkens ambient in corners and the color a little (built-up dirt)
	float occ = 1.0;
	float shelter = 0.0;
	if (ao_strength > 0.0) {
		vec3 uvw = (wpos + n * 0.4 - ao_origin) / ao_size;
		vec2 a = texture(ao_volume, uvw).rg;
		occ = smoothstep(ao_lo, ao_hi, a.r);
		shelter = a.g;
	}
	// peeling plaster: irregular patches, more near the ground and in corners
	if (peel_amount > 0.0) {
		float pm = vnoise(wpos * 0.3) * 0.7 + vnoise(wpos * 1.5) * 0.2 + vnoise(wpos * 6.0) * 0.1;
		pm += (1.0 - smoothstep(0.0, 2.5, local_y)) * 0.18 + (1.0 - occ) * 0.12;
		float peel = smoothstep(0.71, 0.73, pm) * peel_amount;
		float rim = smoothstep(0.68, 0.71, pm) * (1.0 - peel) * peel_amount;
		if (peel > 0.001) {
			int k = w.x > w.y ? (w.x > w.z ? 0 : 2) : (w.y > w.z ? 1 : 2);
			vec2 puv = uvs[k] * peel_scale;
			vec3 pc = texture(peel_albedo, puv).rgb;
			vec3 ptn = texture(peel_normal, puv).rgb * 2.0 - 1.0;
			col = mix(col, pc, peel);
			nrm = normalize(mix(nrm, axT[k] * ptn.x + axB[k] * ptn.y + mix(axN[k], n, mesh_normal) * ptn.z, peel));
			roughness = mix(roughness, 0.9, peel);
		}
		col *= 1.0 - 0.35 * rim; // plaster edge: thin shadow
	}
	// large-scale variation (tone patches), avoids the "wallpaper" look
	float big = vnoise(wpos * 0.15) * 0.6 + vnoise(wpos * 0.6) * 0.4;
	col *= mix(1.0 - variation, 1.0 + variation * 0.5, big);
	// grime/damp rising from the base, with a ragged edge
	float grime = (1.0 - smoothstep(0.0, grime_height, local_y + (vnoise(wpos * 1.3) - 0.5) * 0.8)) * grime_amount;
	// thin vertical streaks
	float streak = smoothstep(0.55, 0.9, vnoise(vec3(wpos.x * 3.0, wpos.y * 0.15, wpos.z * 3.0))) * (1.0 - abs(n.y)) * grime_amount * 0.5;
	col *= 1.0 - 0.45 * grime - 0.25 * streak;
	if (foot_sand_amount > 0.0) {
		float fy = local_y - foot_sand_base;
		float fs = 1.0 - smoothstep(0.0, foot_sand_height, fy + (vnoise(wpos * 2.1 + 5.0) - 0.5) * foot_sand_height * 0.9);
		col = mix(col, foot_sand_color, fs * foot_sand_amount);
		col *= 1.0 - 0.35 * (1.0 - smoothstep(0.0, 0.15, abs(fy))) * foot_sand_amount; // contact line
	}
	if (ao_strength > 0.0) {
		col *= mix(1.0 - 0.35 * ao_strength, 1.0, occ);
		// band just below eaves/sills: dust and soot with streaks
		float band = shelter * smoothstep(0.35, 0.75, vnoise(vec3((wpos.x + wpos.z) * 4.0, wpos.y * 0.6, 0.0)));
		col *= 1.0 - 0.3 * band * ao_strength * (1.0 - abs(n.y));
	}
	if (drip_amount > 0.0 && drip > 0.0) {
		float st = smoothstep(0.35, 0.8, vnoise(vec3((wpos.x + wpos.z) * 7.0, wpos.y * 0.35, 3.0)));
		float d = drip * (0.45 + 0.55 * st) * drip_amount;
		col *= 1.0 - 0.7 * d;
		roughness = mix(roughness, roughness * 0.75, d);
	}
	roughness = mix(roughness, roughness * 0.7, grime);
	// moss: upward faces (merlon tops, sills, ledges) + patches at the base
	if (moss_amount > 0.0) {
		float up = smoothstep(0.35, 0.85, n.y);
		float patches = smoothstep(0.45, 0.75, vnoise(wpos * 0.9) * 0.7 + vnoise(wpos * 4.0) * 0.3);
		float m = clamp((up * 0.9 + grime * 0.6) * patches * moss_amount * 1.6, 0.0, 1.0);
		vec3 mc = texture(moss_tex, (wpos.xz + wpos.y) * 0.4).rgb * moss_tint;
		col = mix(col, mc, m);
		roughness = mix(roughness, 0.95, m);
	}
	if (spall_amount > 0.0) {
		float sm = vnoise(wpos * spall_scale) * 0.65 + vnoise(wpos * spall_scale * 4.0) * 0.25 + vnoise(wpos * spall_scale * 16.0) * 0.1;
		float th = 1.0 - 0.3 * spall_amount;
		float sp = smoothstep(th, th + 0.015, sm);
		float rim = smoothstep(th - 0.035, th, sm) * (1.0 - sp);
		col = mix(col, col * vec3(1.22, 1.14, 1.04), sp);
		col = shade_neutral(col, 0.65 * rim);
		// pits: small dark erosion holes, denser near the spalls
		float pit = smoothstep(0.78, 0.84, vnoise(wpos * 5.0) * 0.7 + vnoise(wpos * 17.0) * 0.3 + sm * 0.15);
		col = shade_neutral(col, 0.5 * pit * spall_amount);
		roughness = mix(roughness, 0.98, sp);
	}
	if (crack_amount > 0.0) {
		vec3 q = wpos * crack_scale;
		float c1 = abs(vnoise(q + vnoise(q * 3.0) * 0.6) - 0.5);
		float lw = fwidth(c1) * 1.2 + 0.004;
		float line = 1.0 - smoothstep(0.0, lw, c1);
		float region = smoothstep(0.38, 0.62, vnoise(wpos * 0.12 + vec3(3.0)));
		col = shade_neutral(col, 0.75 * line * region * crack_amount);
	}
	if (edge_wear > 0.0) {
		vec3 dn_x = dFdx(n); vec3 dn_y = dFdy(n);
		vec3 dp_x = dFdx(wpos); vec3 dp_y = dFdy(wpos);
		float curv = (dot(dn_x, dp_x) + dot(dn_y, dp_y)) / max(dot(dp_x, dp_x) + dot(dp_y, dp_y), 1e-6);
		float conv = smoothstep(0.3, 3.0, curv) * (0.6 + 0.4 * vnoise(wpos * 3.0));
		float conc = smoothstep(0.3, 3.0, -curv);
		col *= 1.0 + 0.35 * conv * edge_wear - 0.3 * conc * edge_wear;
		roughness = mix(roughness, 0.99, conv * edge_wear);
	}
	if (dust_amount > 0.0) {
		float up = smoothstep(0.45, 0.9, n.y) * (0.6 + 0.4 * vnoise(wpos * 1.7));
		float dm = clamp(up * dust_amount, 0.0, 1.0);
		col = mix(col, dust_color, dm);
		roughness = mix(roughness, 0.95, dm);
	}
	ALBEDO = col;
	AO = arm.r * mix(1.0, occ, ao_strength);
	ROUGHNESS = roughness;
	METALLIC = arm.b;
	SPECULAR = specular_amount;
	NORMAL = normalize((VIEW_MATRIX * vec4(normalize(nrm), 0.0)).xyz);
}
