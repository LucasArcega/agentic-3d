# Sub-plano: `rocks`

Gerado por `tools/plan_check.py --model-plans` a partir de `divine_triad_temple.plano.json` (não editar à mão).
Plano geral: `divine_triad_temple.plano.md` (materiais, aparência, ordem de construção).

Técnica `sculta` · `modelos/rocks.sculta` → `modelos/rocks.glb`
- references — reference
- validation — silhouette, clay_review

Coordenadas do plano geral (Sculta, m, Z-up,
frente = −y); se o modelo for instanciado em outro lugar, subtraia a origem do grupo.

## Partes

| ID | Elemento | Forma | Caixa x × y × z (m) | Centro (x, y) · z0 | Apoio | Qtd | Material | Chanfro/raio | Onde na imagem (px) | Notas |
|---|---|---|---|---|---|---|---|---|---|---|
| P11.6 | Maciço rochoso atrás do pedestal | rocha | 50 × 20 × 15 | (0, 36) · 0 | ground | 1 | rock_desert | 0,02-0,10 | — | atrás do terraço (y 26…46); sobe junto às laterais do pedestal |

## Materiais

- `rock_desert`: rochas e penhascos (novo)

## Detalhes (tabela §3 do plano geral, mesmos grupos)

| P11.0 | Raios das rochas | arestas de P11.3–P11.10 com raio 2–10 cm; fraturas frescas 0,5–1 cm | — | — | — | rock_desert | — |
| P11.1 | Dunas | cristas sinuosas com face de escorregamento íngreme (~32°) e face de barlavento suave; altura 2–8 m | — | toda a área fora da avenida | — | sand | toda a metade inferior |
| P11.2 | Ondulações de vento (ripples) | comprimento de onda 8–15 cm, amplitude 1–2 cm, perpendiculares ao vento | normal/altura | — | — | sand | g3_r3c1, g3_r3c3 |
| P11.3 | Rochas do primeiro plano esquerdo | 7 blocos de arenito intemperizado, 0,6–3,5 m, estratos horizontais, arestas arredondadas | — | x −12…−4, y −60…−50 | 7 + seixos | rock_desert | g3_r3c1 |
| P11.4 | Rochas do primeiro plano direito | 6 blocos 0,6–3,0 m + cascalho | — | x 5…14, y −58…−45 | 6 + seixos | rock_desert | g3_r3c3 |
| P11.5 | Pedras e entulho espalhados | fragmentos 0,1–0,8 m nas bordas da avenida, ao pé das estelas e em faixa ao pé do muro do terraço e dos blocos dos chacais (20–30 a mais) | — | — | ≈60 | sandstone / rock_desert | g3_r3c1 |
| P11.6 | Maciço rochoso atrás do pedestal | penhasco natural de arenito abraçando as duas laterais do pedestal: pico junto a ele, descendo em talude até o terraço por volta de x ±25, atrás dos chacais; estratos e fraturas verticais | 50 larg × 20 prof × 13–16 alt | (0, 30, 0) | 1 | rock_desert | g3_r2c2 |
| P11.7 | Afloramentos atrás dos colossos laterais | penhascos médios | 15–20 alt | x ±40, y 40–80 | 2 | rock_desert | g3_r2c1, g3_r2c3 |
| P11.8 | Mesas/buttes distantes | silhuetas com topo plano e encostas em talude, estratos | 30–120 alt | 800–3000 m, horizonte entre x≈±1500 | 10–14 | rock_desert (sem detalhe) | horizonte |
| P11.9 | Afloramento médio direito | crista de 6–10 blocos de 2–5 m sobre as dunas | — | x 40–60, y −20…0 | 1 | rock_desert | g3_r3c3 x700–1024 y150–245 |
| P11.10 | Taludes de rocha junto às bases laterais | rampa de rocha erodida até a coxa, separada do pilar dorsal, com estratos e fraturas: 5–6 × 4 × 8–10 junto ao lado externo de Hórus (x ≈ −30, y 4…9); menor 2 × 2 × 5 no lado de dentro da base de Ísis; e massa externa à direita de Ísis ~4 × 4 × 10–12 (x≈+28, além do fim do terraço, y 4…9), da barra do vestido até a mão pendente, com estrias/fraturas verticais e blocos caídos no pé | — | — | 3 | rock_desert | g3_r2c1 x160–380 y600–790; g3_r2c3 x300–345 e x640–800 |
