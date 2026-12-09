shader_type spatial;
// Terreno realista: chão de floresta (com manchas de folhas secas) no plano, rocha nas encostas e musgo
// sobre a rocha voltada para cima. Usa o mapa de escoamento do gerador (R = ravinas, G = sedimento) para
// escurecer/umedecer as ravinas e juntar folhas onde a água deposita. Anti-repetição: cada textura é
// amostrada em duas escalas com rotação, misturadas por ruído, e há variação de tom em grande escala.

uniform sampler2D ground_albedo : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D ground_normal : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D ground_arm : hint_default_white, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D leaves_albedo : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D leaves_normal : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D rock_albedo : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D rock_normal : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D rock_arm : hint_default_white, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D moss_albedo : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D moss_normal : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D flow_map : filter_linear, repeat_disable;
// trilha de terra batida (tools/gen_path.py): R = 1 no centro do caminho
uniform sampler2D path_map : hint_default_black, filter_linear, repeat_disable;
uniform vec3 path_tint : source_color = vec3(0.55, 0.45, 0.34);
uniform float terrain_size = 420.0;
uniform vec3 ground_tint : source_color = vec3(0.62, 0.62, 0.55);
uniform vec3 rock_tint : source_color = vec3(0.8, 0.78, 0.74);
uniform vec3 moss_tint : source_color = vec3(0.7, 0.78, 0.6);
uniform float ground_scale = 0.18;
uniform float rock_scale = 0.07;
uniform float slope_start = 0.62;
uniform float slope_end = 0.82;

varying vec3 wpos;
varying vec3 wnrm;

void vertex() {
	wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	wnrm = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
}

float hash(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float vnoise(vec2 p) {
	vec2 i = floor(p); vec2 f = fract(p); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y);
}
mat2 rot(float a) { return mat2(vec2(cos(a), sin(a)), vec2(-sin(a), cos(a))); }

// amostra plana (xz) com anti-repetição: duas escalas/rotações misturadas por ruído
uniform bool lite = false; // web: uma amostra só (sem anti-repetição)
vec4 flat_sample(sampler2D t, vec2 p, float mixn) {
	vec4 a = texture(t, p);
	if (lite) return a;
	vec4 b = texture(t, rot(1.1) * p * 0.57 + vec2(0.37, 0.71));
	return mix(a, b, mixn);
}
// triplanar comum (rocha/musgo); normal devolvida em mundo
vec4 tri(sampler2D t, vec3 p, vec3 w) {
	return texture(t, p.zy) * w.x + texture(t, p.xz) * w.y + texture(t, p.xy) * w.z;
}
vec3 tri_n(sampler2D t, vec3 p, vec3 w, vec3 n) {
	vec3 a = texture(t, p.zy).rgb * 2.0 - 1.0;
	vec3 b = texture(t, p.xz).rgb * 2.0 - 1.0;
	vec3 c = texture(t, p.xy).rgb * 2.0 - 1.0;
	vec3 nx = vec3(a.z * sign(n.x), a.y, a.x);
	vec3 ny = vec3(b.x, b.z * sign(n.y), b.y);
	vec3 nz = vec3(c.x, c.y, c.z * sign(n.z));
	return normalize(nx * w.x + ny * w.y + nz * w.z);
}

void fragment() {
	vec3 n = normalize(wnrm);
	vec3 w = pow(abs(n), vec3(4.0));
	w /= (w.x + w.y + w.z);
	vec2 fuv = (wpos.xz + terrain_size * 0.5) / terrain_size;
	vec2 flow = texture(flow_map, fuv).rg;
	float macro = vnoise(wpos.xz * 0.02) * 0.6 + vnoise(wpos.xz * 0.07) * 0.4;
	float mixn = smoothstep(0.3, 0.7, vnoise(wpos.xz * 0.11));

	// chão: floresta + manchas de folhas onde há sedimento/ruído
	vec2 gp = wpos.xz * ground_scale;
	vec3 g_alb = flat_sample(ground_albedo, gp, mixn).rgb;
	vec3 g_arm = flat_sample(ground_arm, gp, mixn).rgb;
	vec3 g_n = flat_sample(ground_normal, gp, mixn).rgb * 2.0 - 1.0;
	float leaf = smoothstep(0.45, 0.75, vnoise(wpos.xz * 0.05) * 0.7 + flow.g * 0.8);
	vec3 l_alb = texture(leaves_albedo, gp * 1.3).rgb;
	vec3 l_n = texture(leaves_normal, gp * 1.3).rgb * 2.0 - 1.0;
	g_alb = mix(g_alb, l_alb * vec3(0.8, 0.7, 0.6), leaf);
	g_n = mix(g_n, l_n, leaf);
	g_alb *= ground_tint * mix(0.75, 1.15, macro);
	vec3 g_nw = normalize(vec3(g_n.x, g_n.z, g_n.y));

	// rocha nas encostas + musgo na rocha voltada para cima
	vec3 rp = wpos * rock_scale;
	vec3 r_alb = tri(rock_albedo, rp, w).rgb * rock_tint * mix(0.8, 1.1, macro);
	vec3 r_arm = tri(rock_arm, rp, w).rgb;
	vec3 r_nw = tri_n(rock_normal, rp, w, n);
	float moss = smoothstep(0.35, 0.7, n.y + vnoise(wpos.xz * 0.3) * 0.35 - 0.1);
	vec3 m_alb = tri(moss_albedo, wpos * 0.25, w).rgb * moss_tint;
	vec3 m_nw = tri_n(moss_normal, wpos * 0.25, w, n);
	r_alb = mix(r_alb, m_alb, moss * 0.85);
	r_nw = normalize(mix(r_nw, m_nw, moss * 0.85));

	float rockness = 1.0 - smoothstep(slope_start, slope_end, n.y + (mixn - 0.5) * 0.12);
	vec3 alb = mix(g_alb, r_alb, rockness);
	vec3 arm = mix(g_arm, r_arm, rockness);
	vec3 pert = mix(g_nw - vec3(0.0, 1.0, 0.0), r_nw - n, rockness);
	// trilha: terra batida mais clara, sem folhas nem rocha, com sulcos de roda e borda irregular
	float path = texture(path_map, fuv).r;
	path = smoothstep(0.25, 0.6, path + (vnoise(wpos.xz * 1.7) - 0.5) * 0.35);
	if (path > 0.0) {
		vec3 dirt = flat_sample(ground_albedo, gp * 0.6, mixn).rgb;
		float lum = dot(dirt, vec3(0.33));
		float rut = smoothstep(0.55, 0.85, vnoise(wpos.xz * vec2(6.0, 0.6)) * 0.6 + vnoise(wpos.xz * 2.0) * 0.4);
		vec3 pc = mix(vec3(lum), dirt, 0.35) * path_tint * (lite ? 0.9 : 1.6) * mix(1.0, 0.75, rut) * mix(0.85, 1.1, macro);
		alb = mix(alb, pc, path);
		arm = mix(arm, vec3(1.0, 0.85, 0.0), path);
		pert = mix(pert, pert * 0.3, path);
		rockness *= 1.0 - path;
	}
	// ravinas: mais escuras e úmidas
	float wet = smoothstep(0.35, 0.9, flow.r);
	alb *= mix(1.0, 0.6, wet);
	float rough = mix(arm.g, arm.g * 0.55, wet);

	// normal do detalhe somada à normal da malha
	// detalhe das texturas (inclinação relativa ao "para cima") aplicado sobre a normal da malha
	vec3 nfinal = normalize(n + pert);
	ALBEDO = alb;
	AO = arm.r;
	AO_LIGHT_AFFECT = 0.3;
	ROUGHNESS = rough;
	NORMAL = normalize((VIEW_MATRIX * vec4(nfinal, 0.0)).xyz);
}
