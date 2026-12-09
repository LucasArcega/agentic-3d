shader_type spatial;
// Material PBR triplanar (projeção em coordenadas de mundo, sem precisar de UV) com relevo por
// parallax occlusion mapping: cada pedra/telha "salta" da superfície conforme o mapa de altura.
// Usado pelos materiais da biblioteca (pedra, rocha, telha). Mapas: cor, normal OpenGL, ARM, altura.

uniform sampler2D albedo_tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D normal_tex : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D arm_tex : hint_default_white, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D height_tex : hint_default_white, filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec3 tint : source_color = vec3(1.0);
uniform float tex_scale = 0.33;          // repetições por metro
uniform float relief_depth = 0.05;       // profundidade do relevo, em metros
uniform int relief_steps : hint_range(4, 32) = 14;
uniform float normal_strength = 1.0;
uniform float blend_sharpness = 6.0;

varying vec3 wpos;
varying vec3 wnrm;

void vertex() {
	wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	wnrm = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
}

// Marcha de parallax numa projeção: devolve o UV deslocado.
vec2 parallax(vec2 uv, vec3 v_ts, vec2 dx, vec2 dy) {
	if (relief_depth <= 0.0 || v_ts.z <= 0.05) {
		return uv;
	}
	float layer = 1.0 / float(relief_steps);
	// deslocamento total em UV para atravessar toda a profundidade do relevo
	vec2 total = (v_ts.xy / v_ts.z) * relief_depth * tex_scale;
	vec2 delta = total * layer;
	vec2 cur = uv;
	float depth = 0.0;
	float h = 1.0 - textureGrad(height_tex, cur, dx, dy).r;
	float prev_h = h;
	for (int i = 0; i < 32; i++) {
		if (i >= relief_steps || depth >= h) {
			break;
		}
		prev_h = h;
		cur -= delta;
		depth += layer;
		h = 1.0 - textureGrad(height_tex, cur, dx, dy).r;
	}
	// interpola entre a última camada acima e a primeira abaixo da superfície
	float after = h - depth;
	float before = prev_h - (depth - layer);
	float w = after / (after - before + 1e-4);
	return mix(cur, cur + delta, clamp(w, 0.0, 1.0));
}

void fragment() {
	vec3 n = normalize(wnrm);
	vec3 cam = INV_VIEW_MATRIX[3].xyz;
	vec3 V = normalize(cam - wpos);
	vec3 w = pow(abs(n), vec3(blend_sharpness));
	w /= (w.x + w.y + w.z);

	// três projeções: X (UV = zy), Y (UV = xz), Z (UV = xy). T/B = eixos de mundo do UV, N = eixo da face.
	vec3 axN[3] = vec3[](vec3(sign(n.x), 0.0, 0.0), vec3(0.0, sign(n.y), 0.0), vec3(0.0, 0.0, sign(n.z)));
	vec3 axT[3] = vec3[](vec3(0.0, 0.0, 1.0), vec3(1.0, 0.0, 0.0), vec3(1.0, 0.0, 0.0));
	vec3 axB[3] = vec3[](vec3(0.0, 1.0, 0.0), vec3(0.0, 0.0, 1.0), vec3(0.0, 1.0, 0.0));
	vec2 uvs[3] = vec2[](wpos.zy, wpos.xz, wpos.xy);
	float ws[3] = float[](w.x, w.y, w.z);

	vec3 alb = vec3(0.0);
	vec3 arm = vec3(0.0);
	vec3 nrm = vec3(0.0);
	for (int k = 0; k < 3; k++) {
		if (ws[k] < 0.01) {
			continue;
		}
		vec2 uv = uvs[k] * tex_scale;
		vec2 dx = dFdx(uv);
		vec2 dy = dFdy(uv);
		vec3 v_ts = vec3(dot(V, axT[k]), dot(V, axB[k]), dot(V, axN[k]));
		vec2 puv = parallax(uv, v_ts, dx, dy);
		alb += textureGrad(albedo_tex, puv, dx, dy).rgb * ws[k];
		arm += textureGrad(arm_tex, puv, dx, dy).rgb * ws[k];
		vec3 tn = textureGrad(normal_tex, puv, dx, dy).rgb * 2.0 - 1.0;
		tn.xy *= normal_strength;
		// normal do mapa (tangente) -> mundo, no referencial desta projeção
		nrm += (axT[k] * tn.x + axB[k] * tn.y + axN[k] * tn.z) * ws[k];
	}
	ALBEDO = alb * tint;
	AO = arm.r;
	ROUGHNESS = arm.g;
	METALLIC = arm.b;
	NORMAL = normalize((VIEW_MATRIX * vec4(normalize(nrm), 0.0)).xyz);
}
