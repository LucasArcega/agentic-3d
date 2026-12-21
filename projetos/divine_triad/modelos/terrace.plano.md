# Sub-plano: `terrace`

Gerado por `tools/plan_check.py --model-plans` a partir de `divine_triad_temple.plano.json` (não editar à mão).
Plano geral: `divine_triad_temple.plano.md` (materiais, aparência, ordem de construção).

Técnica `sculta` · `modelos/terrace.sculta` → `modelos/terrace.glb`
- references — reference
- validation — silhouette, clay_review

Coordenadas do plano geral (Sculta, m, Z-up,
frente = −y); se o modelo for instanciado em outro lugar, subtraia a origem do grupo.

## Partes

| ID | Elemento | Forma | Caixa x × y × z (m) | Centro (x, y) · z0 | Apoio | Qtd | Material | Chanfro/raio | Onde na imagem (px) | Notas |
|---|---|---|---|---|---|---|---|---|---|---|
| P1.1 | Corpo do terraço | caixa | 51 × 26 × 3,8 | (-3, 13) · 0 | ground | 1 | sandstone | 0,06 | [198, 735, 1202, 817] |  |
| P1.6 | Trecho final esquerdo, mais baixo e recuado | caixa | 3 × 26 × 3,3 | (-30, 14) · 0 | ground | 1 | sandstone | 0,08 | [92, 749, 198, 817] |  |
| P1.6.a | Bloco terminal direito em talude | caixa | 2 × 26 × 3,8 | (23,5, 13) · 0 | ground | 1 | sandstone | 0,06 | [1195, 735, 1251, 813] |  |
| P2.1 | Escadaria (18 degraus) | degraus | 9 × 7 × 3,8 | (0, -3,5) · 0 | ground | 1 | sandstone | 0,02 | [643, 749, 837, 853] |  |
| P2.2 | Bloco do chacal | caixa | 8,5 × 4,5 × 4,6 | (-8,75 e espelho, 1,75) · 0 | ground | 2 | sandstone | 0,05 | [495, 732, 658, 820] |  |

## Materiais

- `sandstone`: arenito esculpido (novo)

## Detalhes (tabela §3 do plano geral, mesmos grupos)

| P1.1 | Corpo do terraço | caixa | 51 × 26 × 3,8 | centro (−3, 13), x −28,5…+22,5, z0=0 (pontas: P1.6 à esquerda, P1.6.a à direita) | 1 | sandstone | 0,06 | faixa horizontal, y≈0,68–0,75 |
| P1.2 | Coroamento do muro | laje chata pouco saliente com friso de pequenos signos em relevo raso (0,01) e juntas de bloco a cada 1,5–2 m | alt 0,4, saliência 0,15 | topo, z 3,4–3,8 | 1 | sandstone | 0,03 | g3_r3c1 x380–930 y115–145 |
| P1.3 | Pilastra esquerda | caixa com 1–2 figuras gastas em relevo rebaixado (como P1.4.a) | 2,0 × 0,6 × 3,9 | x = −26,5 (à direita o painel termina no bloco terminal P1.6.a) | 1 | sandstone | 0,05 | g3_r3c1 x350–480 y120–260 |
| P1.3.a | Embasamento (plinto) do muro | faixa saliente mais escura sob os painéis, parcialmente enterrada | alt 0,5, saliência 0,2 | ao longo da frente, z 0–0,5 | 1 | sandstone | 0,04 | g3_r3c1 x380–930 y240–275 |
| P1.4 | Painéis de relevo frontais | relevo rebaixado (0,04–0,08 de profundidade) | 2 painéis contínuos: esquerdo ~12,4 × 2,6 (x −13…−25,5), direito ~9,5 × 2,6 (x +13…+22,5) | entre o bloco do chacal e a pilastra (esq.) / o bloco terminal (dir.), z 0,6–3,2 | 2 | sandstone | borda do rebaixo 0,01 | figuras sentadas e em pé |
| P1.4.a | Figuras dos painéis | divindades sentadas em trono (de perfil, voltadas para o eixo), oferentes em pé, um deus com braços abertos/asas no centro de cada bloco de chacal | 2,2–2,5 de altura | ~6 por painel + 3 em cada bloco de chacal (≈18 no total) | ≈18 | sandstone | arestas do relevo 0,01 | g3_r3c1, g3_r3c2, g3_r3c3 |
| P1.4.b | Faixa de hieróglifos acima e abaixo dos painéis | relevo 0,02 | faixas de 0,3 | z 0,6 e 3,2 | 2 por painel | sandstone | 0,005 | g3_r3c2 |
| P1.5 | Fiadas de blocos | juntas horizontais a cada 0,9–1,1, verticais desencontradas a cada 1,4–2,2; juntas 1–2 cm, rebaixadas 1 cm | toda a face | — | — | sandstone | arestas dos blocos 0,02–0,05, irregulares | visível no muro esquerdo |
| P1.6 | Trecho final esquerdo, mais baixo e recuado | bloco com topo ~0,5 abaixo do terraço e face recuada ~1 m; face com 1–2 figuras gastas em relevo | 5,5 × 26 × 3,3 | centro x −31,25 (x −34…−28,5, toda à esquerda das pernas de Hórus), y 14, z0=0, face em y=+1 | 1 | sandstone | 0,08 | full x65–180 y530–575 |
| P1.6.a | Bloco terminal direito em talude | extremidade tipo pilone, face externa inclinada ~10°, topo no nível do coroamento | 4 × 26 × 3,8 | x +22,5…+26,5 (centro 24,5), y 13, z0=0; borda inclinada atrás da base de Ísis, cuja parte externa se apoia na rocha P11.10 | 1 | sandstone | 0,06 | g3_r3c3 x520–650 y120–260 |
| P1.7 | Base exposta e areia acumulada | rampa de areia encostada no muro, 0,3–1,0 de altura, mais alta à esquerda | — | ao longo de y≈−1 | — | sand | n/a (areia) | todo o pé do muro |
| P2.1 | Degraus | caixas | largura 9, espelho 0,21, piso 0,38 | de y=−7 (base) a y=0 (topo, z=3,8) | 18 | sandstone | 0,02; quinas gastas no centro (até 0,06) | g3_r3c2 |
| P2.2 | Blocos dos chacais (ladeiam a escada) | caixa com relevos na face frontal (deus de asas abertas ao centro, oferentes ao lado), face quase no plano do muro; coroamento de topo saliente com friso (alt 0,35, saliência 0,12, chanfro 0,03, juntas de bloco) | 8,5 × 4,5 × 4,6 (topo ~0,8 acima do terraço; y −0,5…+4, sem cruzar o pedestal) | x de ±4,5 a ±13 (centro ±8,75), face frontal em y −0,5 | 2 | sandstone | 0,05 | full x350–465 e x575–690 |
| P2.2.a | Alfardas (muretas inclinadas da escada) | muretas que descem do topo dos blocos até o pé da escada, quinas chanfradas, areia acumulada no pé | 0,6 larg, de z 4,6 a z 0,4 | x ±4,8, y −7…−0,5 | 2 | sandstone | 0,04 | g3_r3c2 x370–415 e x650–700 |
| P2.3 | Areia nos degraus | acúmulos nos cantos de cada degrau e na base | — | — | — | sand | n/a (areia) | degraus de baixo meio cobertos |
| P2.4 | Continuação no topo | patamar de 9 × 4 até a base do pedestal | — | y 0…4, z 3,8 | 1 | paving | 0,02 | entre os chacais |
