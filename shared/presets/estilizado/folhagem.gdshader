shader_type spatial;
// Folhagem em "cartões" (galhos texturizados com transparência): recorte por alfa, dupla face,
// tom por instância (MultiMesh) x sombreamento por vértice, luz atravessando as agulhas e vento.
render_mode cull_disabled;

uniform sampler2D frond_tex : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform float alpha_cut = 0.4;
uniform vec3 backlight_color : source_color = vec3(0.12, 0.2, 0.08);
uniform float wind_strength = 0.12;
uniform float wind_speed = 1.3;
uniform vec2 wind_dir = vec2(1.0, 0.3);

void vertex() {
	// vento: balança mais nas pontas dos galhos (UV.y = 0 na ponta) e no alto da árvore
	vec3 origin = (MODEL_MATRIX * vec4(0.0, 0.0, 0.0, 1.0)).xyz;
	float phase = dot(origin.xz, vec2(0.13, 0.07));
	float tip = 1.0 - UV.y;
	float sway = sin(TIME * wind_speed + phase + VERTEX.y * 0.25) * (0.3 + 0.7 * tip) * (VERTEX.y * 0.04 + tip * 0.6);
	VERTEX.xz += normalize(wind_dir) * sway * wind_strength;
	VERTEX.y += sin(TIME * wind_speed * 1.7 + phase * 3.0) * tip * 0.04 * wind_strength * 8.0;
}

void fragment() {
	vec4 t = texture(frond_tex, UV);
	ALBEDO = t.rgb * COLOR.rgb;
	ALPHA = t.a;
	ALPHA_SCISSOR_THRESHOLD = alpha_cut;
	ROUGHNESS = 0.85;
	SPECULAR = 0.2;
	BACKLIGHT = backlight_color * COLOR.rgb * 4.0;
}
