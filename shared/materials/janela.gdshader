shader_type spatial;
// Janela com interior falso ("interior mapping"): atrás do vidro aparece um cômodo com paredes, piso, teto,
// luminária e às vezes cortina/móvel, com paralaxe correta conforme a câmera. Vidro com caixilho de chumbo em
// losangos e reflexo do céu. UV (0..1 no vidro) e id da janela (UV2.x) vêm de ArchDetail.process().

uniform float lit = 1.0;                       // 1 = cômodo aceso, ~0.03 = apagado (só lua)
uniform vec3 lamp_color : source_color = vec3(1.0, 0.62, 0.3);
uniform float lamp_energy = 16.0;
uniform vec3 room_size = vec3(2.8, 2.6, 2.4);  // largura, altura, profundidade (m)
uniform vec2 window_size = vec2(0.8, 1.4);
uniform float lattice = 1.0;
uniform bool debug_uv = false;

varying vec3 wpos;
varying vec3 wnrm;

void vertex() {
	wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	wnrm = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
}

float hash(float n) { return fract(sin(n * 91.345) * 47453.5453); }

void fragment() {
	float id = UV2.x;
	vec3 n = wnrm; n.y = 0.0; n = normalize(n);
	vec3 up = vec3(0.0, 1.0, 0.0);
	vec3 right = normalize(cross(up, n));
	vec3 cam = INV_VIEW_MATRIX[3].xyz;
	vec3 V = normalize(wpos - cam);
	// raio em coordenadas do cômodo (0..1 em cada eixo); entra pela parede da frente (z = 0)
	vec3 rd = vec3(dot(V, right), dot(V, up), dot(V, -n)) / room_size;
	vec2 uv = vec2(UV.x, 1.0 - UV.y);
	float off = (hash(id) - 0.5) * 0.3;
	vec3 ro = vec3(0.5 + off + (uv.x - 0.5) * window_size.x / room_size.x,
		0.5 + (uv.y - 0.5) * window_size.y / room_size.y, 0.0);
	rd.z = max(rd.z, 1e-3);
	vec3 t3 = vec3(
		rd.x > 0.0 ? (1.0 - ro.x) / rd.x : -ro.x / rd.x,
		rd.y > 0.0 ? (1.0 - ro.y) / rd.y : -ro.y / rd.y,
		(1.0 - ro.z) / rd.z);
	float t = min(t3.x, min(t3.y, t3.z));
	vec3 h = ro + rd * t;

	vec3 wall = mix(vec3(0.55, 0.45, 0.33), vec3(0.45, 0.42, 0.38), hash(id + 3.0));
	vec3 col;
	if (t == t3.z) {
		// parede do fundo: lambri escuro embaixo, reboco em cima
		col = h.y < 0.35 ? vec3(0.28, 0.16, 0.09) : wall;
		// móvel/quadro escuro na parede do fundo
		vec2 b = h.xy;
		float m = hash(id + 7.0);
		if (m > 0.35 && b.x > 0.15 + m * 0.3 && b.x < 0.45 + m * 0.3 && b.y < 0.45 + m * 0.2) col *= 0.35;
	} else if (t == t3.y) {
		// piso de madeira (tábuas) ou teto com vigas
		if (rd.y < 0.0) col = vec3(0.3, 0.18, 0.1) * (0.8 + 0.2 * step(0.5, fract(h.x * 9.0)));
		else col = vec3(0.4, 0.33, 0.25) * (0.6 + 0.4 * step(0.25, fract(h.z * 5.0)));
	} else {
		col = wall * 0.8;
	}
	// cantos do cômodo mais escuros (oclusão)
	vec3 e = min(h, 1.0 - h);
	float ao = mix(0.35, 1.0, smoothstep(0.0, 0.2, min(e.x, e.y))) * mix(0.55, 1.0, smoothstep(0.0, 0.3, 1.0 - h.z));
	col *= ao;
	// luminária no teto, ao centro: luz cai com a distância
	vec3 lamp = vec3(0.3 + hash(id + 5.0) * 0.4, 0.55, 0.75);   // vela/lampião em cima de um móvel ao fundo
	float d = length((h - lamp) * vec3(1.0, 1.2, 1.0));
	float bright = (0.12 + 1.8 / (1.0 + d * d * 10.0)) * mix(0.5, 1.3, hash(id + 1.0));
	vec3 inside = col * lamp_color * bright * lamp_energy * lit + col * vec3(0.04, 0.05, 0.08);
	// cortina em algumas janelas (pano quente, translúcido)
	float curtain = step(0.5, hash(id + 11.0)) * (1.0 - smoothstep(0.18, 0.26, min(uv.x, 1.0 - uv.x)));
	inside = mix(inside, vec3(0.6, 0.22, 0.1) * lamp_color * lamp_energy * 0.5 * lit * (0.7 + 0.3 * sin(uv.x * 70.0)), curtain);
	// caixilho de chumbo em losangos
	vec2 g = vec2(uv.x * window_size.x, uv.y * window_size.y) * 6.0;
	vec2 dg = vec2(g.x + g.y, g.x - g.y);
	float lx = smoothstep(0.42, 0.5, abs(fract(dg.x) - 0.5));
	float ly = smoothstep(0.42, 0.5, abs(fract(dg.y) - 0.5));
	float frame = 1.0 - smoothstep(0.0, 0.06, min(min(uv.x, 1.0 - uv.x), min(uv.y, 1.0 - uv.y)));
	float leadmask = clamp(max(max(lx, ly) * lattice, frame), 0.0, 1.0);
	EMISSION = inside * (1.0 - leadmask);
	ALBEDO = mix(vec3(0.02), vec3(0.05, 0.05, 0.05), leadmask);
	ROUGHNESS = mix(0.06, 0.6, leadmask);
	METALLIC = mix(0.0, 0.5, leadmask);
	SPECULAR = 0.6;
	if (debug_uv) { EMISSION = vec3(UV, fract(UV2.x * 0.37)) * 2.0; }
}
