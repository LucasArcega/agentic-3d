shader_type spatial;
render_mode diffuse_burley;
// Ribbed or plain fabric for meshes with UV in metres (tools/blender_soft_goods.py): u along the wale, v across it.
// The rib is drawn analytically at its real size and fades to its average before it aliases (no texture, no tiling).
// Bump by surface derivatives (Mikkelsen), so the mesh needs no tangents. UV2.x = seam mask (1 on the stitch line).

uniform vec3 base_color : source_color = vec3(0.27, 0.262, 0.258);
uniform float wale_width = 0.007;       // metres between ribs; 0 = plain weave
uniform float wale_depth = 0.0008;      // metres, crest to groove
uniform float groove_dark : hint_range(0.0, 1.0) = 0.3; // occlusion inside the groove
uniform float thread_size = 0.0011;     // metres, fine cross weave
uniform float thread_depth = 0.00012;
uniform float nap_variation : hint_range(0.0, 1.0) = 0.16; // brushed patches: lighter and darker pile
uniform float nap_scale = 9.0;          // features per metre
uniform float roughness_base : hint_range(0.0, 1.0) = 0.93;
uniform float specular_amount : hint_range(0.0, 1.0) = 0.22;
uniform float sheen : hint_range(0.0, 1.0) = 0.35; // light caught by the fibre tips at grazing angles
uniform float seam_dark : hint_range(0.0, 1.0) = 0.4;

varying vec3 opos;

float hash(vec3 p) {
	p = fract(p * vec3(0.1031, 0.1030, 0.0973));
	p += dot(p, p.yxz + 33.33);
	return fract((p.x + p.y) * p.z);
}

float vnoise(vec3 p) {
	vec3 i = floor(p);
	vec3 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(mix(hash(i), hash(i + vec3(1, 0, 0)), f.x), mix(hash(i + vec3(0, 1, 0)), hash(i + vec3(1, 1, 0)), f.x), f.y),
		mix(mix(hash(i + vec3(0, 0, 1)), hash(i + vec3(1, 0, 1)), f.x), mix(hash(i + vec3(0, 1, 1)), hash(i + vec3(1, 1, 1)), f.x), f.y), f.z);
}

void vertex() {
	opos = VERTEX;
}

void fragment() {
	vec3 n = normalize(NORMAL);
	vec3 dpx = dFdx(VERTEX);
	vec3 dpy = dFdy(VERTEX);
	vec2 slope = vec2(0.0); // screen-space derivatives of the height
	float shade = 1.0;
	if (wale_width > 0.0) {
		float wobble = (vnoise(vec3(UV * vec2(7.0, 30.0), 1.0)) - 0.5) * 0.35;
		float w = UV.y / wale_width + wobble;
		vec2 dw = vec2(dFdx(w), dFdy(w));
		float keep = 1.0 - smoothstep(0.28, 0.75, length(dw));
		float c = cos(PI * w);
		float crest = sqrt(c * c + 0.02); // rounded crest, narrow groove
		slope += dw * (-PI * c * sin(PI * w) / crest) * wale_depth * keep;
		shade *= mix(1.0 - groove_dark * 0.33, 1.0 - groove_dark * (1.0 - smoothstep(0.05, 0.75, crest)), keep);
	}
	vec2 th = UV / thread_size;
	float tkeep = 1.0 - smoothstep(0.2, 0.6, max(length(fwidth(th)), 0.0));
	slope += (dFdx(th) * cos(th.x * PI) * sin(th.y * PI) + dFdy(th) * 0.0) * PI * thread_depth * tkeep;
	vec3 r1 = cross(dpy, n);
	vec3 r2 = cross(n, dpx);
	float det = dot(dpx, r1);
	NORMAL = normalize(abs(det) * n - sign(det) * (slope.x * r1 + slope.y * r2));

	float nap = vnoise(opos * nap_scale) * 0.6 + vnoise(opos * nap_scale * 3.7) * 0.4 - 0.5;
	float fibre = vnoise(vec3(UV * vec2(90.0, 420.0), 3.0)) - 0.5;
	float seam = UV2.x;
	vec3 col = base_color * shade * (1.0 + nap * 2.0 * nap_variation + fibre * 0.14);
	col *= 1.0 - seam * seam_dark;
	float graze = pow(1.0 - clamp(dot(n, VIEW), 0.0, 1.0), 3.0);
	ALBEDO = col * (1.0 + sheen * 2.0 * graze);
	ROUGHNESS = clamp(roughness_base + nap * 0.08, 0.0, 1.0);
	SPECULAR = specular_amount;
	AO = mix(1.0, 0.7, seam);
	AO_LIGHT_AFFECT = 0.6;
}
