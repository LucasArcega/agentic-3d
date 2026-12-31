shader_type spatial;
render_mode blend_add, unshaded, fog_disabled, cull_back, depth_draw_never, shadows_disabled;
// Thin sheet of light for abstract glass: additive, so any number of overlapping sheets needs no sorting.
// UV = place in `image` (optional picture of the light the sheet carries), UV2.x = distance to the border in world
// units (lit edge). Works in Compatibility.

uniform sampler2D image : source_color, filter_linear_mipmap, repeat_disable, hint_default_black;
uniform float image_gain = 1.0;
uniform float image_gamma = 1.0;
uniform vec3 body = vec3(0.0); // linear light of the sheet itself
uniform vec3 edge_color = vec3(0.5, 0.56, 0.62);
uniform float edge_strength = 0.1;
uniform float edge_width = 0.02;
uniform float edge_falloff = 0.25; // soft light that leaks inwards from the border
uniform float sheen = 0.0; // extra light at grazing angles
uniform float facing_fade : hint_range(0.0, 1.0) = 0.0; // 1 = invisible when seen edge-on
uniform float near_fade = 1.5; // the sheet dissolves before the camera crosses it

void fragment() {
	vec3 light = pow(texture(image, UV).rgb, vec3(image_gamma)) * image_gain;
	float d = max(UV2.x, 0.0);
	float px = max(fwidth(UV2.x), 1e-5);
	float line = (1.0 - smoothstep(0.0, max(edge_width, px * 1.5), d)) * min(1.0, edge_width / px);
	float leak = exp(-d / max(edge_falloff, 1e-3));
	float facing = min(abs(dot(NORMAL, VIEW)), 1.0); // above 1 the pow below is NaN: black dots
	light += body * (0.55 + 0.45 * leak) + edge_color * edge_strength * (line + 0.12 * leak);
	light += edge_color * sheen * pow(1.0 - facing, 3.0);
	light *= mix(1.0, smoothstep(0.35, 0.95, facing), facing_fade);
	ALBEDO = light * smoothstep(0.15, max(near_fade, 0.16), -VERTEX.z);
}
