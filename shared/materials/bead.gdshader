shader_type spatial;
// Small smoky glass spheres for MultiMesh: they veil what is behind them instead of punching a hole in it.
// Instance colour: rgb = tint, a = own light (0 = only lit from outside). Works in Compatibility.

uniform vec3 base_color = vec3(0.07, 0.085, 0.11); // linear
uniform float opacity : hint_range(0.0, 1.0) = 0.5;
uniform vec3 light_color = vec3(0.8, 0.86, 0.9);
uniform float light_strength = 0.5;
uniform float roughness = 0.45;

void fragment() {
	float facing = clamp(dot(NORMAL, VIEW), 0.0, 1.0);
	ALBEDO = base_color * COLOR.rgb;
	EMISSION = light_color * light_strength * COLOR.a * facing;
	ROUGHNESS = roughness;
	ALPHA = mix(opacity, 1.0, COLOR.a);
}
