shader_type spatial;
// Acabamento de lente/filme em tela cheia: aberração cromática leve nas bordas, vinheta e granulação.
// Fica num quad preso à câmera (FilmFinish.attach). Funciona no Forward+ e no Compatibility.
render_mode unshaded, depth_test_disabled, skip_vertex_transform, cull_disabled, shadows_disabled, fog_disabled;

uniform sampler2D screen : hint_screen_texture, filter_linear_mipmap;
uniform float aberration = 0.0018;
uniform float vignette = 0.32;
uniform float grain = 0.035;

void vertex() {
	POSITION = vec4(VERTEX.xy * 2.0, 1.0, 1.0);
}

float hash(vec2 p) { return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }

void fragment() {
	vec2 uv = SCREEN_UV;
	vec2 c = uv - 0.5;
	float r2 = dot(c, c);
	vec2 off = c * r2 * aberration * 8.0;
	vec3 col;
	// limita às bordas da tela (fora dela a textura repete e aparecem linhas coloridas)
	col.r = texture(screen, clamp(uv + off, vec2(0.001), vec2(0.999))).r;
	col.g = texture(screen, uv).g;
	col.b = texture(screen, clamp(uv - off, vec2(0.001), vec2(0.999))).b;
	col *= 1.0 - vignette * smoothstep(0.1, 0.55, r2 * 1.6);
	float n = hash(uv * vec2(1920.0, 1080.0) + fract(TIME * 7.13) * 100.0) - 0.5;
	col += n * grain * (0.35 + col);   // grão mais visível nos médios, como em sensor/filme
	ALBEDO = col;
}
