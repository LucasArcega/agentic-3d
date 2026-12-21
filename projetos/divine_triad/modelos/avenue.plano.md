# Sub-plano: `avenue`

Gerado por `tools/plan_check.py --model-plans` a partir de `divine_triad_temple.plano.json` (não editar à mão).
Plano geral: `divine_triad_temple.plano.md` (materiais, aparência, ordem de construção).

Técnica `sculta` · `modelos/avenue.sculta` → `modelos/avenue.glb`
- references — reference
- validation — silhouette, clay_review

Coordenadas do plano geral (Sculta, m, Z-up,
frente = −y); se o modelo for instanciado em outro lugar, subtraia a origem do grupo.

## Partes

| ID | Elemento | Forma | Caixa x × y × z (m) | Centro (x, y) · z0 | Apoio | Qtd | Material | Chanfro/raio | Onde na imagem (px) | Notas |
|---|---|---|---|---|---|---|---|---|---|---|
| P9.1 | Avenida de lajes | lajes | 6,8 × 55 × 0,25 | (0, -34,5) · 0 | ground | 1 | paving | 0,01-0,04 | — | sem image_box: a avenida passa por baixo da câmera |
| P10.1 | Estela grande | caixa | 1,1 × 1,1 × 2,4 | (-5,2 e espelho, -48) · 0 | ground | 2 | sandstone | 0,03 | [400, 844, 481, 986] |  |
| P10.2 | Estela com remate | caixa | 0,8 × 0,8 × 2,3 | (-4,6 e espelho, -37) · 0 | ground | 2 | sandstone | 0,03 | [520, 827, 563, 926] |  |
| P10.3 | Coluna com capitel campaniforme | caixa | 0,8 × 0,8 × 2,7 | (-4,0 e espelho, -28) · 0 | ground | 2 | sandstone | 0,02 | [580, 799, 611, 894] |  |

## Materiais

- `paving`: lajes da avenida (novo)
- `sandstone`: arenito esculpido (novo)

## Detalhes (tabela §3 do plano geral, mesmos grupos)

| P9.1 | Lajes | retângulos irregulares, quinas lascadas, alturas desniveladas ±3 cm, algumas inclinadas; ~5 na largura | 1,2–2,2 × 0,8–1,3 × 0,25 | faixa x −3,4…3,4 (~6,8 m, ≈0,75 da escada), y −62…−7 | ≈200 | paving | 0,01–0,04 | g3_r3c2 |
| P9.2 | Juntas | 1–4 cm, preenchidas de areia | — | — | — | sand | n/a (areia) | — |
| P9.3 | Rachaduras nas lajes | 1 a 3 por laje em ~40% das lajes | — | — | — | — | n/a (no material) | — |
| P9.4 | Lajes soltas/deslocadas nas bordas | lajes fora do alinhamento, meio enterradas | — | bordas da avenida | ≈25 | paving | 0,02 + lascas | g3_r3c1, g3_r3c3 |
| P9.5 | Areia invadindo as bordas | línguas de areia sobre as lajes, 0–0,4 m | — | bordas | — | sand | n/a (areia) | — |
| P10.1 | Estela grande | pilar quadrado + plinto único de 0,25 + capitel-laje saliente lascado (alt/larg ≈ 2,1) | 0,9 × 0,9 × 1,9 | x −4,4, y −48 | 2 | sandstone | 0,03 + lascas | g3_r3c1, g3_r3c3 |
| P10.1.c | Painel rebaixado emoldurado na face frontal | nicho retangular que contém o ankh | 0,65 × 1,25, prof. 0,03–0,05, moldura 0,06 | face frontal (−y) | 2 | sandstone | 0,01 | g3_r3c1 x750–845 y360–540 |
| P10.1.a | Ankh + feixe de papiro | ankh em relevo sobre 3 hastes de papiro abertas | 1,2 alt | face frontal, voltada para −y (a face lateral voltada para o eixo leva a coluna de hieróglifos P10.1.b) | 2 | sandstone | 0,01 | g3_r3c1 / g3_r3c2 / g3_r3c3 |
| P10.1.b | Coluna de hieróglifos | faixa vertical | 0,2 × 1,3 | face lateral voltada para o eixo | 4 | sandstone | 0,01 | g3_r3c1 / g3_r3c2 / g3_r3c3 |
| P10.2 | Estela com remate | pilar mais esbelto com remate em botão de lótus (0,35) sobre 2 discos | 0,6 × 0,6 × 1,8 | x −4,2, y −37 | 2 | sandstone | 0,03 | g3_r3c2 |
| P10.2.b | Painel rebaixado emoldurado | proporcional ao P10.1.c | 0,45 × 0,9, prof. 0,03 | frente | 2 | sandstone | 0,01 | g3_r3c2 |
| P10.2.a | Ankh com papiro | igual a P10.1.a, menor | 1,0 | frente | 2 | sandstone | 0,01 | g3_r3c1 / g3_r3c2 / g3_r3c3 |
| P10.3 | Coluna com capitel campaniforme | bloco quadrado 0,6 × 0,6 × 1,05 com painel de ankh + pescoço redondo Ø0,4 × 0,3 + capitel de papiro aberto 0,55 + ábaco | 2,1 alt | x −4,0, y −28 | 2 | sandstone | 0,02 | g3_r3c2 |
| P10.3.a | Ankh no bloco quadrado | relevo pequeno | 0,7 | frente | 2 | sandstone | 0,01 | g3_r3c1 / g3_r3c2 / g3_r3c3 |
| P10.4 | Marcos baixos | pilares quadrados com tampo; alguns com ankh, outros lisos | 0,4 × 0,4 × 0,9 | x −4,0, y −21 a −9 a cada 3 m (dentro do vão da escada) | 10 (5 por lado) | sandstone | 0,02 | fileira junto à escada |
| P10.5 | Areia nas bases | montículos com sombra de vento do lado protegido | — | — | — | sand | n/a (areia) | — |

## Imperfeições (do plano geral)

| ID alvo | Tipo | Onde | Tamanho |
|---|---|---|---|
| P10.1 | capitel lascado | quinas do tampo das estelas grandes quebradas | 2–3 lascas por tampo |
| P9.1 | lajes quebradas | ver P9.3/P9.4 | — |
