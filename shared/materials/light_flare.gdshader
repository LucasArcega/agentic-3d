shader_type spatial;
render_mode blend_add, unshaded, fog_disabled, cull_disabled, depth_draw_never, shadows_disabled;
// A point of light as the eye sees it: hot centre, soft halo and a thin star, on a QuadMesh that always faces the
// camera. Additive, needs no sorting. Works in Compatibility. Give the light itself with a real OmniLight3D.

uniform vec3 centre_color = vec3(1.0, 0.96, 0.92);
uniform vec3 halo_color = vec3(1.0, 0.6, 0.5);
uniform float centre_strength = 4.0;
uniform float centre_size = 0.05; // fraction of the half quad
uniform float halo_strength = 0.25;
uniform float halo_size = 0.35;
uniform float ray_strength = 0.8;
uniform float ray_length = 0.5;
uniform float ray_width = 0.012;
uniform float ray_angle = 0.4; // radians
uniform float near_fade = 2.0; // gone before the camera reaches it

void vertex() {
	MODELVIEW_MATRIX = VIEW_MATRIX * mat4(INV_VIEW_MATRIX[0], INV_VIEW_MATRIX[1], INV_VIEW_MATRIX[2], MODEL_MATRIX[3]);
}

float ray(vec2 p) {
	return exp(-abs(p.y) / ray_width) * exp(-abs(p.x) / (ray_length * 0.35));
}

void fragment() {
	vec2 p = UV * 2.0 - 1.0;
	float r = length(p);
	float c = cos(ray_angle), s = sin(ray_angle);
	vec2 q = vec2(p.x * c - p.y * s, p.x * s + p.y * c);
	vec3 light = centre_color * centre_strength * exp(-r * r / (centre_size * centre_size));
	light += halo_color * halo_strength * exp(-r * r / (halo_size * halo_size));
	light += centre_color * ray_strength * (ray(q) + ray(q.yx));
	ALBEDO = light * (1.0 - smoothstep(0.7, 1.0, r)) * smoothstep(0.2, near_fade, -VERTEX.z);
}
