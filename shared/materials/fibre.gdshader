shader_type spatial;
// Fibrous skin whose colour is stored per vertex: COLOR.rgb = paint (sRGB encoded, 8 bits would band in the darks if
// linear), COLOR.a = 1 where the mesh is painted, 0 where only base_color applies. Fine strands run along one UV axis
// and stand for what the vertices cannot hold up close. Works in Compatibility.

uniform vec3 base_color = vec3(0.52, 0.54, 0.57); // linear, used without paint and in clay
uniform float paint_amount : hint_range(0.0, 1.0) = 1.0;
uniform float paint_gain = 1.0;
uniform float paint_gamma = 1.0; // > 1 deepens the darks of the paint
uniform vec3 tint = vec3(1.0);
uniform float strand_amount : hint_range(0.0, 1.0) = 0.25;
uniform float strand_count = 700.0; // strands across the whole UV range
uniform bool strands_along_v = false; // default: strands run along u
uniform float roughness = 0.55;
uniform float specular = 0.5;

varying vec4 paint;

float hash(vec2 p) {
	return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453);
}

float value_noise(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(i), hash(i + vec2(1.0, 0.0)), f.x), mix(hash(i + vec2(0.0, 1.0)), hash(i + vec2(1.0, 1.0)), f.x), f.y);
}

void vertex() {
	paint = COLOR;
}

void fragment() {
	vec2 st = strands_along_v ? UV.yx : UV; // x along the strand, y across
	vec2 p = vec2(st.x * 14.0, st.y * strand_count);
	float strand = value_noise(p) - 0.5;
	strand *= 1.0 - smoothstep(0.25, 0.8, fwidth(p.y)); // gone before it can alias
	vec3 painted = pow(max(paint.rgb, vec3(0.0)), vec3(2.2 * paint_gamma)) * paint_gain * tint;
	float weight = paint.a * paint_amount;
	ALBEDO = min(mix(base_color, painted, weight) * (1.0 + 2.0 * strand * strand_amount * weight), vec3(0.95));
	ROUGHNESS = clamp(roughness - strand * strand_amount * weight * 0.6, 0.05, 1.0);
	SPECULAR = specular;
}
