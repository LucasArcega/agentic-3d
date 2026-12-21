# Sub-plano: `horus_statue`

Gerado por `tools/plan_check.py --model-plans` a partir de `horus_statue.plano.json` (não editar à mão).
Plano geral: `horus_statue.plano.md` (materiais, aparência, ordem de construção).

Técnica `sculta` · `modelos/horus_statue.sculta` → `modelos/horus_statue.glb`
- depends_on — horus_statue_body
- references — front, left, back, right
- validation — silhouette, multi_view, clay_review

Coordenadas do plano geral (Sculta, m, Z-up,
frente = −y); se o modelo for instanciado em outro lugar, subtraia a origem do grupo.

## Partes

| ID | Elemento | Forma | Caixa x × y × z (m) | Centro (x, y) · z0 | Apoio | Qtd | Material | Chanfro/raio | Onde na imagem (px) | Notas |
|---|---|---|---|---|---|---|---|---|---|---|
| P4 | Saiote de penas (shendyt envolvente) | orgânico (casca sobre o corpo) | 2,84 × 1,85 × 3,5 | (0,0, 0,02) · 5,55 | — | 1 | sandstone | — | [373, 1134, 827, 1694] | barra lateral z 5,6; barra da frente sobe em V até a ponta do avental; meia-largura 1,40 em z 6 -> 1,05 em z 9 |
| P4.1 | Avental central com painel de glifos | caixa | 0,8 × 0,43 × 1,45 | (-0,05, -0,77) · 4,95 | — | 1 | sandstone | 0,01 | [528, 1558, 656, 1790] |  |
| P4.2 | Cinto com disco solar | anel | 2,16 × 1,65 × 0,38 | (0,0, 0,02) · 8,98 | P4 | 1 | sandstone | — | [427, 1084, 773, 1145] |  |
| P5.1 | Colar largo (usekh) em fileiras | anel cônico | 2,5 × 1,5 × 0,8 | (0,0, -0,05) · 10,85 | — | 1 | sandstone | — | [400, 718, 800, 846] |  |
| P5.2 | Peitoral: ankh com asas abertas | caixa | 1,5 × 0,12 × 1,0 | (0,0, -0,76) · 9,95 | — | 1 | sandstone | — | [480, 830, 720, 990] |  |
| P8.3 | Nemes listrado (sino cortado atrás da orelha, abas na frente, bloco atrás) | sino com abas | 2,0 × 2,06 × 2,52 | (0,0, 0,63) · 10,78 | — | 1 | sandstone | — | [440, 454, 760, 857] | laterais terminam em z 11,9; abas da frente x +-0,41-0,79 (centro x +0,06), y -0,30, z 12,35 -> 11,2, em grade (~14 faixas x 4 colunas); bloco de trás em degraus (+-0,55 -> +-0,95) com rabo +-0,75 até z 10,8 (costas: 10,95; perfis: 10,6; encosta no topo do pilar) e franja estriada de 0,2 m na base; faixas horizontais |
| P9.1 | Coroa: faixa (vermelha) com friso de lótus, inclinada ~9° para trás (frente mais alta) | cilindro | 1,78 × 1,88 × 0,65 | (0,03, 0,39) · 13,2 | P8.3 | 1 | sandstone | 0,02 | [462, 366, 747, 470] |  |
| P9.2 | Coroa: bulbo (branca) afunilado, deslocado para trás | loft (bulbo) | 1,68 × 1,31 × 1,25 | (0,04, 0,71) · 13,8 | P9.1 | 1 | sandstone | — | [472, 174, 741, 374] |  |
| P9.3 | Coroa: bola do topo | esfera | 0,79 × 0,72 × 0,77 | (0,05, 0,78) · 14,95 | P9.2 | 1 | sandstone | — | [546, 67, 672, 190] |  |
| P9.4 | Uraeus e haste em fita (seção 0,26 x 0,16) com voluta à frente do bulbo | tubo curvo + voluta | 0,5 × 0,87 × 2,54 | (0,05, -0,18) · 13,25 | — | 1 | sandstone | — | [568, 56, 648, 462] |  |

## Materiais

- `sandstone`: arenito esculpido fino, ocre (biblioteca: sandstone)

## Detalhes (tabela §3 do plano geral, mesmos grupos)

| P4.a | Saiote em três zonas: (1) frente: dois leques de penas longas com raque que se cruzam em V (vértice sobre o avental, z ~6,3), penas ~0,9 m, passo ~0,08 na borda; (2) laterais e perfis: 8–9 fileiras horizontais de penas-escama sobrepostas, inclinadas para trás, escama 0,12–0,15, fileira ~0,35; (3) abaixo do V da frente: pregas verticais finas (passo ~0,06); costas: chevron (penas em V invertido) | relevo em 3 bandas (§8) | ver zonas | superfície de P4 | — | sandstone | — | 373–827 × 1140–1690 |
| P4.1.a | Painel do avental: olho de Hórus no alto, duas figuras de pé e glifos, com moldura; faixa de glifos incisos no pano entre o V do saiote e o topo da moldura; faces laterais (0,43 m) com olho e colunas de glifos | painel de relevo com moldura, nas 3 faces | 0,7 × 1,2, relevo 0,02 | faces de P4.1 | 1 | sandstone | 0,01 | 536–648 × 1590–1782; faixa 560–650 × 1500–1590 |
| P4.2.a | Disco solar (roseta) no centro do cinto, faixa de glifos em toda a volta | disco 0,32 + painel de relevo | disco r 0,16 sal. 0,06 | (0, −0,82, 9,17) | 1 + faixa | sandstone | 0,01 | 570–630 × 1100–1150; faixa 427–773 × 1084–1145 |
| P5.a | Musculatura: peitorais com mamilos, 6 gomos do abdômen + linha alba, serrátil, oblíquos, umbigo; costas: trapézio, V do grande dorsal, sulco da coluna, escápulas, eretores | massas primitivas fundidas + ordem do pincel (§8) | gomos ~0,35 × 0,30 | z 9,3–11,2 | — | sandstone | — | 430–770 × 760–1080 |
| P5.1.a | Colar, de fora para dentro: borda de gotas embaixo, faixa de meandro, 2–3 fileiras de contas, filete junto ao pescoço; nas costas, dos dois lados da cauda do nemes, peças triangulares sobre os ombros com borda em meandro | anéis em relevo | fileiras 0,10–0,14 | sobre ombros e peito | 1 | sandstone | 0,01 | 400–800 × 718–846; costas 390–470 e 730–800 × 740–800 |
| P5.2.a | Ankh com a argola (z ~10,8–11,0) sobre o centro de asas abertas (z 10,3–10,8); a haste desce abaixo delas até z ~10,1; conta pequena (0,08) no colar, sob a barba, ligando ao ankh | relevo alto | ankh 0,30 × 0,90; asas 1,4 de envergadura | argola (0, −0,80, 10,9); conta (0, −0,7, 11,0) | 1 | sandstone | 0,01 | 480–720 × 790–990 |
| P8.1.a | Olho de falcão grande: íris ~0,16 m com pupila rebaixada, pálpebras superior e inferior em rolos de 0,03, anel orbital, crista supraorbital pesada em arco (saliência 0,05) e marca lacrimal descendo (olho de Hórus); campo de penas incisas (sulco 0,01) nas faces e na testa | metaball negativo + toro + relevo | olho r 0,12 | (±0,30, −0,60, 13,0) | 2 | sandstone | — | 520–560 e 640–680 × 480–520 |
| P8.1.b | Bico curvo: dorso alto, ponta em gancho para baixo, cera na base com narina | cadeia de metaballs achatada | 0,6 de comprimento | ponta (0, −1,1, 12,7) | 1 | sandstone | — | 570–630 × 490–560 |
| P8.1.c | Orelha humana atrás do olho, fora do nemes | metaball + toro | 0,25 × 0,40 | (±0,76, −0,05, 12,8) | 2 | sandstone | — | 478–510 e 707–740 × 490–560 |
| P8.2.a | Anéis da barba (10–12, perpendiculares ao eixo inclinado), ponta achatada um pouco mais larga que o fuste | anéis | passo 0,08 | ao longo de P8.2 | 1 | sandstone | — | 573–627 × 590–758 |
| P8.3.a | Faixas horizontais do nemes (passo ~0,10 m); lapelas da frente em grade (~14 faixas horizontais × 4 colunas, borda interna ±0,41); bloco de trás em degraus (±0,55 → ±0,95) com cauda ±0,84 e franja de estrias verticais de 0,2 m na base | relevo em sulco | sulco 0,03 | superfície de P8.3 | — | sandstone | — | 440–760 × 486–910; lapelas 484–544 e 677–737 × 640–807 |
| P9.1.a | Friso da faixa da coroa: palmetas/lótus atrás, glifos na frente | painel de relevo | 0,5 de altura | em volta de P9.1 | 1 | sandstone | — | 465–745 × 375–475 |
| P9.1.b | Bordas da faixa em lábio saliente (alto e baixo); faixa e bulbo inclinados ~9° para trás em torno de x (frente mais alta); bulbo de perfil: frente quase reta inclinada, costas convexas, bola sobre as costas | anel | 0,06 × 0,04 | z ~13,2 e ~13,85 (na frente) | 2 | sandstone | 0,01 | 462–747 × 367–380 e 460–470 |
| P9.4.a | Cobra (uraeus) em **fita achatada** (seção elíptica 0,26 × 0,16, não tubo): corpo em laço de 2 voltas verticais na face da frente da faixa (z 13,2–13,8); capelo aberto e cabeça erguida acima da faixa (0, −0,6, 14,05); sobe em S de perfil, colada ao bulbo até z ~14,6, depois afastada ~0,1 m até a voluta em espiral (2 voltas, diâmetro ~0,38) acima da bola | fita varrida + voluta | fita 0,26 × 0,16; voluta r 0,19 | do laço (0, −0,58, 13,5) ao topo (0,05, 0, 15,6) | 1 | sandstone | — | 568–648 × 55–470 |

## Imperfeições (do plano geral)

| ID alvo | Tipo | Onde | Tamanho |
|---|---|---|---|
| P9.2 | fissuras maiores | bulbo da coroa | sulcos 3–5 mm, polígonos 0,2–0,5 m |
| P4.1, P1.1 | relevo levemente gasto | figuras do friso e do avental | arestas do relevo arredondadas ~1 cm |
