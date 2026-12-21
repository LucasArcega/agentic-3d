shader_type spatial;
render_mode diffuse_burley, cull_disabled;
// Shag rug: strands from tools/blender_soft_goods.py (kind rug_tile) or the backing under them. The colour comes from a
// patch map in world space (one texel per centimetre), so every tile shares one material.
// UV2.x = random per strand, UV2.y = height in the pile (0 = root: dark, occluded). UV2 = 0: backing.

uniform sampler2D patch_map : source_color, filter_nearest, repeat_disable;
uniform vec2 map_origin = vec2(-2.25, -0.17); // world xz of the first texel
uniform vec2 map_size = vec2(4.5, 3.0);       // metres
uniform float gain = 1.0;
uniform float root_dark : hint_range(0.0, 1.0) = 0.7;
uniform float strand_variation : hint_range(0.0, 1.0) = 0.34;

varying vec2 wpos;

void vertex() {
	vec3 w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	// each strand keeps the colour of its root: tufts of neighbouring patches interleave at the border
	vec3 r = (MODEL_MATRIX * vec4(UV.x, 0.0, -(1.0 - UV.y), 1.0)).xyz;
	NORMAL = normalize(mix(NORMAL, vec3(0.0, 1.0, 0.0), 0.55)); // light scatters through the pile: softer than bare tubes
	wpos = UV2.x > 0.0 ? r.xz : w.xz;
}

void fragment() {
	vec3 c = texture(patch_map, (wpos - map_origin) / map_size).rgb;
	float up = UV2.x > 0.0 ? smoothstep(0.1, 1.0, UV2.y) : 0.0;
	c *= 1.0 + (UV2.x - 0.5) * 2.0 * strand_variation;
	c = mix(c, c * c * 1.25, 0.35 * (1.0 - up)); // deeper, more saturated toward the root
	ALBEDO = c * gain * mix(1.0 - root_dark, 1.0, up);
	ROUGHNESS = 0.85;
	SPECULAR = 0.3;
	AO = mix(0.35, 1.0, up);
	AO_LIGHT_AFFECT = 0.5;
}
