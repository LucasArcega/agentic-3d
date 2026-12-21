# Sub-plano: `horus_statue_pedestal`

Gerado por `tools/plan_check.py --model-plans` a partir de `horus_statue.plano.json` (não editar à mão).
Plano geral: `horus_statue.plano.md` (materiais, aparência, ordem de construção).

Técnica `sculta` · `modelos/horus_statue_pedestal.sculta` → `modelos/horus_statue_pedestal.glb`
- references — front, left, back, right
- validation — silhouette, multi_view, clay_review

Coordenadas do plano geral (Sculta, m, Z-up,
frente = −y); se o modelo for instanciado em outro lugar, subtraia a origem do grupo.

## Partes

| ID | Elemento | Forma | Caixa x × y × z (m) | Centro (x, y) · z0 | Apoio | Qtd | Material | Chanfro/raio | Onde na imagem (px) | Notas |
|---|---|---|---|---|---|---|---|---|---|---|
| P1 | Rodapé do pedestal | caixa com quinas lascadas | 5,08 × 5,0 × 0,47 | (0,0, 0,0) · 0 | ground | 1 | sandstone | 0,04 | [194, 2507, 1006, 2582] |  |
| P1.1 | Bloco do friso (afina 0,05 para cima) | tronco de pirâmide raso | 4,76 × 4,6 × 1,17 | (0,0, 0,0) · 0,45 | P1 | 1 | sandstone | 0,02 | [219, 2323, 981, 2510] |  |
| P1.2 | Laje do topo (cornija), quinas gastas | caixa com quinas lascadas | 4,74 × 4,54 × 0,47 | (0,0, 0,0) · 1,6 | P1.1 | 1 | sandstone | 0,05 | [221, 2251, 979, 2326] |  |
| P2 | Pilar dorsal (laje em trapézio, topo sob a peruca) | loft trapezoidal | 3,04 × 1,39 × 8,77 | (0,0, 0,99) · 2,05 | P1.2 | 1 | sandstone | 0,03 | [357, 851, 843, 2254] | seção: meia-largura 1,5 na frente (aparece por fora das pernas de z 2,2 a 6 e entre elas de z 2,05 a 4,9, com estrias verticais), 0,74 atrás em z 2,2 -> 0,52 em z 6 (logo abaixo do saiote); face de trás +1,69 em z 2,1 -> +1,45 em z 9-10; some sob o saiote e a aba da peruca |

## Materiais

- `sandstone`: arenito esculpido fino, ocre (biblioteca: sandstone)

## Detalhes (tabela §3 do plano geral, mesmos grupos)

| P1.a | Lascas e quebras na quina da laje e do rodapé | subtração (erosão de aresta, §5) | 0,05–0,25 | quinas de P1 e P1.2 | ~20 | sandstone | — | 200–1000 × 2250–2330 e 2505–2582 |
| P1.b | Juntas verticais na laje do topo (blocos de ~0,6 / 3,4 / 0,6 m) | sulco | 0,03 larg. × 0,03 prof. | x ≈ −1,72 e +1,64 em P1.2 | 2 por face | sandstone | — | 325 e 862 × 2250–2330 |
| P1.1.a | Friso de procissão (mesma composição nas 4 faces: 2 figuras ajoelhadas com oferenda nas pontas, 2 de pé, ankh no centro; as figuras de pé mudam: na frente e nas costas adultos com toucado ou cabeça animal, nos perfis pequenas/crianças) | painel de relevo por `source` de cada vista | 3,4 × 0,86, relevo 0,04 | face de P1.1, z 0,62–1,48, x ±1,70 | 4 faces | sandstone | — | 320–880 × 2345–2483 |
| P1.1.b | Quadros de glifos nas pontas, moldura dupla com divisória horizontal em z ~1,05; frente: falcão no quadro de cima e glifos no de baixo; costas e perfis: uma coluna alta (was/djed) em cada ponta | painel de relevo com moldura | 0,45 × 0,86 por ponta, moldura 0,04 | x ±(1,75…2,20), z 0,62–1,48 | 2 por face | sandstone | — | 248–320 e 880–952 × 2345–2483 |
| P1.1.c | Moldura em volta do friso (filete saliente) | filete | 0,05 × 0,02 | contorno do painel | 4 faces | sandstone | 0,01 | 240–960 × 2340–2490 |
| P2.a | Bordas do pilar gastas e quebradas; face da frente visível entre as pernas (z 2,05–4,9) com 4–5 estrias verticais (passo ~0,15, fundo 0,02) e erosão; face de trás lisa gasta | erosão de aresta + relevo | estrias 0,02 | arestas verticais de P2; frente entre as pernas | — | sandstone | — | 357–380 e 820–843 × 1400–2254; frente 530–690 × 1800–2250 |

## Imperfeições (do plano geral)

| ID alvo | Tipo | Onde | Tamanho |
|---|---|---|---|
| P1, P1.2 | borda gasta + lasca (geometria) | todas as quinas horizontais e verticais da laje e do rodapé; quebras maiores nos cantos | lascas 0,05–0,25 m, ~5 por quina; erosão de aresta procedural (princípio 29: arestas > 60° → tubos de raio por ruído → SDF → subtração) |
| P1.1 | perda de superfície | faces do bloco fora do painel, cantos inferiores | manchas de 0,1–0,4 m, 1–2 cm de fundo (erosão de face, princípio 29) |
| P2 | borda gasta e quebrada | arestas verticais do pilar, mais forte embaixo (z 2–6) | lascas 0,05–0,15 m contínuas; estrias verticais rasas na face |
