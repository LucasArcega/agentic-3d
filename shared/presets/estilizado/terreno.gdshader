shader_type spatial;
// Terreno: chão de floresta nas áreas planas, rocha nas encostas íngremes (projeção triplanar em mundo).
uniform sampler2D ground_albedo : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D ground_normal : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D rock_albedo : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D rock_normal : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec3 ground_tint : source_color = vec3(0.42, 0.46, 0.38);
uniform vec3 rock_tint : source_color = vec3(0.85);
uniform float ground_scale = 0.12;
uniform float rock_scale = 0.08;
uniform float slope_start = 0.55;
uniform float slope_end = 0.8;

varying vec3 wpos;
varying vec3 wnrm;

void vertex() {
	wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	wnrm = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
}

vec4 tri(sampler2D t, vec3 p, vec3 w) {
	return texture(t, p.zy) * w.x + texture(t, p.xz) * w.y + texture(t, p.xy) * w.z;
}

void fragment() {
	vec3 w = pow(abs(wnrm), vec3(4.0));
	w /= (w.x + w.y + w.z);
	float rockness = 1.0 - smoothstep(slope_start, slope_end, wnrm.y);
	vec3 g = texture(ground_albedo, wpos.xz * ground_scale).rgb * ground_tint;
	vec3 r = tri(rock_albedo, wpos * rock_scale, w).rgb * rock_tint;
	ALBEDO = mix(g, r, rockness);
	vec3 gn = texture(ground_normal, wpos.xz * ground_scale).rgb;
	vec3 rn = tri(rock_normal, wpos * rock_scale, w).rgb;
	NORMAL_MAP = mix(gn, rn, rockness);
	ROUGHNESS = 0.95;
}
