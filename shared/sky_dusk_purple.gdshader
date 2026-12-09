shader_type sky;
// Céu de anoitecer roxo, procedural: degradê (horizonte quente perto do sol -> lilás -> zênite violeta escuro),
// sol amarelado baixo com halo, e duas camadas de nuvens (fbm) que derivam devagar, iluminadas por trás pelo sol
// (bordas douradas) e roxas do lado oposto. O sol do céu segue o DirectionalLight3D da cena (LIGHT0).
render_mode use_half_res_pass;

uniform vec3 zenith_color : source_color = vec3(0.10, 0.05, 0.22);
uniform vec3 mid_color : source_color = vec3(0.34, 0.13, 0.46);
uniform vec3 horizon_color : source_color = vec3(0.62, 0.32, 0.55);
uniform vec3 horizon_sun_color : source_color = vec3(1.0, 0.55, 0.3);
uniform vec3 sun_color : source_color = vec3(1.0, 0.78, 0.32);
uniform float sun_size = 0.022;            // raio angular do disco (rad)
uniform float sun_energy = 14.0;
uniform vec3 cloud_dark : source_color = vec3(0.18, 0.1, 0.26);
uniform vec3 cloud_lit : source_color = vec3(1.0, 0.62, 0.38);
uniform float cloud_coverage = 0.48;       // 0 = céu limpo, 1 = encoberto
uniform float cloud_scale = 0.9;
uniform vec2 wind = vec2(0.006, 0.002);
uniform float energy = 1.0;
uniform int cloud_octaves = 6;            // web: 3 (outdoor_preset.gd)
// anoitecer (outdoor_preset.gd set_dusk): 0 = preset como está, 1 = noite com estrelas
uniform float night = 0.0;
uniform vec3 night_zenith : source_color = vec3(0.012, 0.012, 0.045);
uniform vec3 night_horizon : source_color = vec3(0.07, 0.05, 0.13);
uniform vec3 afterglow_color : source_color = vec3(0.85, 0.28, 0.16);
uniform float star_density = 0.0025;

float hash(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float noise(vec2 p) {
	vec2 i = floor(p); vec2 f = fract(p); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y);
}
float fbm(vec2 p, int oct) {
	float v = 0.0; float a = 0.5;
	mat2 r = mat2(vec2(0.8, 0.6), vec2(-0.6, 0.8));
	for (int i = 0; i < 6; i++) {
		if (i >= oct) break;
		v += noise(p) * a; p = r * p * 2.03 + 1.7; a *= 0.5;
	}
	return v;
}

void sky() {
	vec3 d = EYEDIR;
	vec3 sd = LIGHT0_ENABLED ? LIGHT0_DIRECTION : normalize(vec3(0.0, 0.1, -1.0));
	float mu = dot(d, sd);
	float h = d.y;
	float toward_sun = pow(clamp(mu * 0.5 + 0.5, 0.0, 1.0), 7.0);

	// degradê
	vec3 hor = mix(horizon_color, horizon_sun_color, toward_sun);
	vec3 col = mix(hor, mid_color, smoothstep(0.0, 0.22, h));
	col = mix(col, zenith_color, smoothstep(0.18, 0.75, h));
	col = h < 0.0 ? mix(hor * 0.85, cloud_dark * 0.6, smoothstep(0.0, -0.3, h)) : col;
	// halo do sol (espalhamento) + disco
	col += sun_color * (pow(max(mu, 0.0), 30.0) * 0.35 + pow(max(mu, 0.0), 400.0) * 1.5);
	float disc = smoothstep(cos(sun_size), cos(sun_size * 0.85), mu);

	// nuvens (no passe de cubemap usa menos oitavas)
	int oct = AT_CUBEMAP_PASS ? 3 : cloud_octaves;
	if (h > 0.0) {
		vec2 uv = d.xz / (h + 0.12) * cloud_scale + TIME * wind;
		float n = fbm(uv, oct);
		float n2 = fbm(uv * 2.7 + 5.0 - TIME * wind * 1.6, oct);
		float dens = smoothstep(1.0 - cloud_coverage, 1.0 - cloud_coverage + 0.32, n * 0.75 + n2 * 0.35);
		dens *= smoothstep(0.0, 0.1, h); // somem no horizonte (névoa)
		// iluminação: borda fina e lado do sol ficam dourados; miolo e lado oposto, roxos
		float thin = 1.0 - smoothstep(0.0, 0.7, dens);
		float lit = clamp(toward_sun * 1.3 + thin * pow(max(mu, 0.0), 6.0) * 2.5, 0.0, 1.6);
		vec3 ccol = mix(cloud_dark, cloud_lit, clamp(lit * 0.8, 0.0, 1.0)) + cloud_lit * thin * pow(max(mu, 0.0), 40.0) * 3.0;
		col = mix(col, ccol, dens * 0.92);
		disc *= 1.0 - dens; // nuvem na frente esconde o sol
	}
	col +=sun_color * disc * sun_energy * smoothstep(-0.02, 0.01, sd.y); // disco some abaixo do horizonte

	if (night > 0.0) {
		// brilho residual (afterglow) na faixa do horizonte do lado do sol, que esfria e encolhe com a noite
		vec2 az = normalize(sd.xz + vec2(1e-4));
		float side = pow(max(dot(normalize(d.xz + vec2(1e-4)), az), 0.0), 3.0);
		float band = exp(-max(h, 0.0) * mix(9.0, 22.0, night));
		vec3 ncol = mix(night_horizon, night_zenith, smoothstep(0.0, 0.5, h));
		ncol += afterglow_color * side * band * (1.0 - night) * 1.4;
		ncol = h < 0.0 ? night_horizon * 0.5 : ncol;
		// nuvens viram silhuetas escuras contra o resto de luz
		col = mix(col, ncol, smoothstep(0.0, 1.0, night));
		// estrelas: uma por célula de uma grade no domo, piscando
		if (h > 0.04) {
			vec2 g = d.xz / (h + 0.35) * 70.0;
			vec2 cell = floor(g);
			float r = hash(cell);
			vec2 p = fract(g) - vec2(hash(cell + 3.1), hash(cell + 7.7)) * 0.8 - 0.1;
			float star = step(1.0 - star_density * 40.0, r) * smoothstep(0.11, 0.0, length(p)) * (0.4 + 0.6 * hash(cell + 11.3));
			star *= 0.6 + 0.4 * sin(TIME * (2.0 + r * 5.0) + r * 40.0);
			float clear = 1.0;
			if (h > 0.0 && !AT_CUBEMAP_PASS) {
				vec2 uv = d.xz / (h + 0.12) * cloud_scale + TIME * wind;
				float n = fbm(uv, 3);
				clear = 1.0 - smoothstep(1.0 - cloud_coverage, 1.0 - cloud_coverage + 0.32, n * 1.0);
			}
			col += vec3(0.9, 0.92, 1.0) * star * clear * smoothstep(0.35, 0.9, night) * smoothstep(0.04, 0.2, h) * 10.0;
		}
	}
	COLOR = col * energy;
}
