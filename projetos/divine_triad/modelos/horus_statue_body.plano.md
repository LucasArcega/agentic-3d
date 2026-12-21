# Sub-plano: `horus_statue_body`

Gerado por `tools/plan_check.py --model-plans` a partir de `horus_statue.plano.json` (não editar à mão).
Plano geral: `horus_statue.plano.md` (materiais, aparência, ordem de construção).

Técnica `blender_figure` · `modelos/horus_statue_body.body.json` → `gerado/horus_statue_body.glb`
- references — front, left, back, right
- validation — silhouette, multi_view, clay_review, landmarks

Coordenadas do plano geral (Sculta, m, Z-up,
frente = −y); se o modelo for instanciado em outro lugar, subtraia a origem do grupo.

## Partes

| ID | Elemento | Forma | Caixa x × y × z (m) | Centro (x, y) · z0 | Apoio | Qtd | Material | Chanfro/raio | Onde na imagem (px) | Notas |
|---|---|---|---|---|---|---|---|---|---|---|
| P3.1 | Pé (dedos ~1,45 à frente) | orgânico | 0,88 × 1,93 × 0,57 | (0,89 e espelho, -0,52) · 2,03 | P1.2 | 2 | sandstone | — | [672, 2166, 813, 2257] |  |
| P3.2 | Perna (canela + coxa até a barra do saiote) | orgânico | 0,88 × 1,0 × 3,7 | (0,89 e espelho, 0,05) · 2,5 | P3.1 | 2 | sandstone | — | [672, 1590, 813, 2182] |  |
| P5 | Tronco (abdômen a ombros) | orgânico | 2,3 × 1,55 × 2,35 | (0,0, 0,03) · 9,2 | P4 | 1 | sandstone | — | [416, 734, 784, 1110] | meia-largura 0,94 em z 9,5 -> deltoides +-1,88 em z 10,5-10,75; ombros altos e largos (z 11,3-11,5 a +-1,5) |
| P6.1 | Braço direito: braço e cotovelo (caído) | orgânico | 0,76 × 0,75 × 2,4 | (-1,6, 0,03) · 8,7 | — | 1 | sandstone | — | [283, 806, 405, 1190] |  |
| P6.2 | Braço direito: antebraço e mão aberta junto à coxa | orgânico | 0,96 × 0,75 × 2,85 | (-1,78, 0,08) · 5,9 | — | 1 | sandstone | — | [238, 1182, 392, 1638] |  |
| P7.1 | Braço esquerdo: braço até o cotovelo (à frente do tronco) | orgânico | 1,05 × 1,5 × 2,0 | (1,88, -0,45) · 9,3 | — | 1 | sandstone | — | [816, 774, 984, 1094] |  |
| P7.2 | Braço esquerdo: antebraço erguido (cotovelo ao pulso) | orgânico | 1,1 × 1,15 × 2,45 | (2,3, -1,27) · 9,3 | — | 1 | sandstone | — | [880, 702, 1056, 1094] | cotovelo (2,1, -0,9, 9,45) -> pulso (2,55, -1,6, 11,5) |
| P7.3 | Mão esquerda com a palma para cima | orgânico | 1,17 × 1,25 × 1,45 | (2,88, -2,02) · 11,5 | — | 1 | sandstone | — | [968, 510, 1155, 742] | perfis discordam 0,7 m na frente da mão (-1,98 x -2,66): média -2,3; dedos para fora e para a frente na altura do bico |

## Materiais

- `sandstone`: arenito esculpido fino, ocre (biblioteca: sandstone)

## Detalhes (tabela §3 do plano geral, mesmos grupos)

| P3.1.a | Dedos dos pés separados, unhas (0,005 de fundo), tendões no dorso do pé, tornozelo marcado | relevo da malha MPFB + pincel | dedos 0,12–0,22 | pontas em y ≈ −1,45 | 10 | sandstone | — | 380–530 e 670–820 × 2170–2255 |
| P3.2.a | Joelho com patela e tendões (frente), panturrilha em gota (costas), tíbia marcada | pincel (vinco + argila), §8 | — | z 3–5,6 | 2 | sandstone | — | 400–530 e 670–800 × 1650–2050 |
| P5.a | Musculatura: peitorais com mamilos, 6 gomos do abdômen + linha alba, serrátil, oblíquos, umbigo; costas: trapézio, V do grande dorsal, sulco da coluna, escápulas, eretores | massas primitivas fundidas + ordem do pincel (§8) | gomos ~0,35 × 0,30 | z 9,3–11,2 | — | sandstone | — | 430–770 × 760–1080 |
| P5.1.a | Colar, de fora para dentro: borda de gotas embaixo, faixa de meandro, 2–3 fileiras de contas, filete junto ao pescoço; nas costas, dos dois lados da cauda do nemes, peças triangulares sobre os ombros com borda em meandro | anéis em relevo | fileiras 0,10–0,14 | sobre ombros e peito | 1 | sandstone | 0,01 | 400–800 × 718–846; costas 390–470 e 730–800 × 740–800 |
| P5.2.a | Ankh com a argola (z ~10,8–11,0) sobre o centro de asas abertas (z 10,3–10,8); a haste desce abaixo delas até z ~10,1; conta pequena (0,08) no colar, sob a barba, ligando ao ankh | relevo alto | ankh 0,30 × 0,90; asas 1,4 de envergadura | argola (0, −0,80, 10,9); conta (0, −0,7, 11,0) | 1 | sandstone | 0,01 | 480–720 × 790–990 |
| P6.a | Bracelete do braço (alto) com meandro, braço direito | anel | larg. 0,30, sal. 0,05 | z 10,15–10,6 em P6.1 | 1 | sandstone | 0,01 | 286–418 × 887–959 |
| P6.b | Bracelete do pulso direito com glifos | anel | larg. 0,35, sal. 0,04 | z 7,28–7,66 | 1 | sandstone | 0,01 | 255–342 × 1357–1418 |
| P6.c | Mão direita em meia-concha relaxada, de logo abaixo do bracelete (z 7,28) às pontas dos dedos (z ~6,0), ~1,25 m: indicador e médio dobrados ~60–70°, anelar e mínimo ~40°; no perfil os quatro dedos envolvem, polegar sobre o indicador | MPFB `pose.hand_r` + pincel | ~1,25 de comprimento | z 6,0–7,28 | 1 | sandstone | — | 245–352 × 1415–1620 |
| P7.a | Bracelete do braço esquerdo (alto) | anel | larg. 0,30 | z 10,6–10,9 em P7.1 | 1 | sandstone | 0,01 | 790–908 × 836–887 |
| P7.b | Bracelete do pulso esquerdo | anel | larg. 0,38 | z 11,36–11,74 | 1 | sandstone | 0,01 | 964–1045 × 704–765 |
| P7.c | Mão esquerda: palma para cima, dedos abertos para fora e para a frente, polegar erguido; pregas da palma com 0,01 de fundo, unhas 0,005 | MPFB `pose.hand_l` + pincel (parte P7.3) | 1,0 | ponta dos dedos (3,35, −2,3, 12,85) | 1 | sandstone | — | 960–1160 × 510–700 |
| P6.d / P7.d | Veias e tendões salientes: 2–3 veias longitudinais por antebraço (r 0,02–0,03, relevo 0,01–0,02), cordões no antebraço direito, tendões no dorso dos pulsos, veia no bíceps | `reliefs` do `blender_figure.py` (caminhos na pele) | — | P6.2, P7.2, P6.1/P7.1 | 2 | sandstone | — | left 420–560 × 950–1300; back 790–870 × 1100–1300 |
