# Sub-plano: `horus_colossus`

Gerado por `tools/plan_check.py --model-plans` a partir de `divine_triad_temple.plano.json` (não editar à mão).
Plano geral: `divine_triad_temple.plano.md` (materiais, aparência, ordem de construção).

Técnica `sculta` · `modelos/horus_colossus.sculta` → `modelos/horus_colossus.glb`
- depends_on — horus_body, horus_head
- references — reference
- validation — silhouette, clay_review

Coordenadas do plano geral (Sculta, m, Z-up,
frente = −y); se o modelo for instanciado em outro lugar, subtraia a origem do grupo.

## Partes

| ID | Elemento | Forma | Caixa x × y × z (m) | Centro (x, y) · z0 | Apoio | Qtd | Material | Chanfro/raio | Onde na imagem (px) | Notas |
|---|---|---|---|---|---|---|---|---|---|---|
| P7.0 | Envelope do colosso de Hórus (mãos incluídas) | orgânico | 19 × 7 × 36 | (-22, 6) · 3,8 | P1.1 | 1 | sandstone | orgânico | [153, 14, 549, 735] |  |

## Materiais

- `sandstone`: arenito esculpido (novo)

## Detalhes (tabela §3 do plano geral, mesmos grupos)

| P7.1 | Pernas (dois pilares ligados ao pilar dorsal) | duas pernas-pilar de ~3,5 de largura separadas por vão fundo e sombreado (~1 larg × 1,5 prof), perna esquerda dele 1 m à frente; avental plissado pende entre elas; cada face com 2–3 figuras em relevo (~2 alt) e colunas de signos | conjunto 9 × 7 × 12 | (−24, 6, z0=3,8) | 1 | sandstone | 0,08 | g3_r2c1 x370–720 y500–790 |
| P7.2 | Pilar dorsal | pilar retangular atrás do corpo, visível na lateral do braço pendente (suposição, ver §10) | 3 larg × 2 prof × 30 | atrás | 1 | sandstone | 0,06 | g3_r1c1 / g3_r2c1 |
| P7.3 | Saiote shendyt | saia plissada até o joelho, pregas radiais (≈60 visíveis) partindo da cintura, avental triangular frontal sobreposto, barra diagonal | alt 7,5 | — | 1 | sandstone | 0,01 nas pregas | g3_r2c1 |
| P7.4 | Cinto | faixa larga com fivela circular (medalhão Ø0,9) ao centro | alt 0,8 | cintura | 1 | sandstone | 0,015 | g3_r1c1 / g3_r2c1 |
| P7.5 | Tronco | anatômico, abdômen definido, umbigo | alt 9; ombros ≈12,8, cintura ≈7, profundidade do peito ≈4,5 | — | 1 | sandstone | orgânico, sem aresta | g3_r1c1 / g3_r2c1 |
| P7.6 | Braço direito dele (nosso esquerdo) pendente | reto ao longo do corpo, mão fechada solta à altura da coxa | ombro→cotovelo ≈7, cotovelo→punho ≈6, mão ≈2,8 (≈16–17); ponta dos dedos em z ≈ +5,5 acima do terraço | — | 1 | sandstone | orgânico, sem aresta | g3_r1c1 / g3_r2c1 |
| P7.7 | Braço esquerdo dele (nosso direito) erguido | cotovelo dobrado ~90°, antebraço vertical, mão aberta palma para a frente à altura da cabeça, dedos levemente separados | ombro→cotovelo ≈7, antebraço ≈6, mão ≈2,8 | — | 1 | sandstone | orgânico, sem aresta | g3_r1c1 |
| P7.8 | Braçadeiras | faixas largas com friso de hieróglifos | alt 0,7 | parte superior dos braços | 2 | sandstone | 0,015 | g3_r1c1 / g3_r2c1 |
| P7.9 | Pulseiras | faixas com 3–4 aros | alt 0,6 | pulsos | 2 | sandstone | 0,015 | g3_r1c1 / g3_r2c1 |
| P7.10 | Peitoral: ankh alado | ankh pendurado com asas abertas sob o colar | 3,0 envergadura, ankh 2,2 | peito | 1 | sandstone | 0,015 | g3_r1c1 |
| P7.11 | Colar largo | meia-lua listrada | raio 2,8 | — | 1 | sandstone | 0,015 | g3_r1c1 / g3_r2c1 |
| P7.12 | Cabeça de falcão | bico curvo forte, olho grande com contorno e "lágrima" (marca de falcão) abaixo, penas da face em relevo fino, **orelha humana** visível na lateral | alt 5,0 (queixo +23,5 à faixa +28,5); largura ≈3,5 | — | 1 | sandstone | orgânico, sem aresta | g3_r1c1 |
| P7.13 | Barba divina | cilindro com ≈7 anéis, sai de sob o bico | 3,5 × Ø0,9 | — | 1 | sandstone | 0,02 nos anéis | g3_r1c1 / g3_r2c1 |
| P7.14 | Peruca tripartida/nemes | abas listradas horizontalmente caindo à frente dos ombros até o colar | — | — | 2 | sandstone | 0,015 | g3_r1c1 / g3_r2c1 |
| P7.15 | Coroa dupla (pschent) — parte vermelha | gorro cilíndrico com faixa/aro, parte traseira alta | alt 3,0, Ø base ≈4,8, aro 0,4 alt × 0,1 saliência | — | 1 | sandstone | 0,04 | g3_r1c1 / g3_r2c1 |
| P7.16 | Coroa dupla — espiral (khabet) | haste fina que sobe da parte vermelha e termina em espiral | 3,5; seção ≈0,3, volta da espiral Ø≈1,0 | lado direito da imagem da coroa | 1 | sandstone | 0,04 | g3_r1c1 |
| P7.17 | Coroa dupla — parte branca | bulbo alto com botão no topo | alt 5,5, Ø bulbo ≈3,0, botão Ø≈1,5 | — | 1 | sandstone | 0,04 | g3_r1c1 / g3_r2c1 |
| P7.18 | Uraeus | cobra na frente da coroa, com detalhe de escamas | 1,3 | — | 1 | sandstone | 0,015 | g3_r1c1 / g3_r2c1 |
