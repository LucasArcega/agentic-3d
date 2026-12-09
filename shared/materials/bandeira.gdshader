shader_type spatial;
// Flag in the wind: waves growing from the pole (UV.x = 0) toward the tip, with a slight droop.
// Red field with a golden stripe and emblem; double-sided.
render_mode cull_disabled;

uniform vec3 field_color : source_color = vec3(0.45, 0.05, 0.04);
uniform vec3 emblem_color : source_color = vec3(0.85, 0.62, 0.18);
uniform float wave_speed = 4.5;
uniform float wave_amp = 0.22;

void vertex() {
	float k = UV.x;
	float ph = UV.x * 7.0 - TIME * wave_speed;
	float w = sin(ph) + 0.4 * sin(ph * 2.3 + UV.y * 3.0);
	VERTEX.z += w * wave_amp * k;
	VERTEX.y -= k * k * 0.12;
	// normal from the wave slope
	float dz = (cos(ph) * 7.0 + 0.4 * 2.3 * 7.0 * cos(ph * 2.3 + UV.y * 3.0)) * wave_amp * k / 2.2;
	NORMAL = normalize(vec3(-dz, 0.0, 1.0));
}

void fragment() {
	vec2 uv = UV;
	vec3 c = field_color;
	// golden horizontal stripe and a disc (emblem) near the pole
	if (abs(uv.y - 0.5) < 0.06) c = emblem_color;
	if (length((uv - vec2(0.3, 0.5)) * vec2(2.2, 1.3)) < 0.22) c = emblem_color;
	if (length((uv - vec2(0.3, 0.5)) * vec2(2.2, 1.3)) < 0.15) c = field_color * 0.8;
	// shading of the folds
	c *= 0.8 + 0.2 * sin(uv.x * 7.0 - TIME * wave_speed);
	ALBEDO = c;
	ROUGHNESS = 0.8;
	BACKLIGHT = c * 0.6;
}
