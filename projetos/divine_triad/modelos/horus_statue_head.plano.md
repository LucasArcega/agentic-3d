# Sub-plano: `horus_statue_head`

Gerado por `tools/plan_check.py --model-plans` a partir de `horus_statue.plano.json` (não editar à mão).
Plano geral: `horus_statue.plano.md` (materiais, aparência, ordem de construção).

Técnica `blender_sculpt` · `modelos/horus_statue_head.sculpt.json` → `gerado/horus_statue_head.glb`
- references — front, left, back, right
- validation — silhouette, multi_view, clay_review, landmarks

Coordenadas do plano geral (Sculta, m, Z-up,
frente = −y); se o modelo for instanciado em outro lugar, subtraia a origem do grupo.

## Partes

| ID | Elemento | Forma | Caixa x × y × z (m) | Centro (x, y) · z0 | Apoio | Qtd | Material | Chanfro/raio | Onde na imagem (px) | Notas |
|---|---|---|---|---|---|---|---|---|---|---|
| P8.1 | Cabeça de falcão (olho grande, orelha humana, bico curvo) | orgânico (metaballs) | 1,66 × 1,57 × 1,3 | (0,0, -0,34) · 12,0 | — | 1 | sandstone | — | [467, 454, 733, 662] | ponta do bico (0, -1,1, 12,7); olho z ~13,0; orelha humana em x +-0,7-0,83, z 12,6-13,0, à mostra (o nemes começa atrás dela) |
| P8.2 | Barba postiça anelada, inclinada para a frente ~25° (topo (0, -0,38, 12,1) -> ponta (0, -0,72, 11,4)) | cilindro com anéis | 0,34 × 0,6 × 1,15 | (0,0, -0,55) · 11,35 | — | 1 | sandstone | — | [573, 582, 627, 766] |  |

## Materiais

- `sandstone`: arenito esculpido fino, ocre (biblioteca: sandstone)

## Detalhes (tabela §3 do plano geral, mesmos grupos)

| P8.1.a | Olho de falcão grande: íris ~0,16 m com pupila rebaixada, pálpebras superior e inferior em rolos de 0,03, anel orbital, crista supraorbital pesada em arco (saliência 0,05) e marca lacrimal descendo (olho de Hórus); campo de penas incisas (sulco 0,01) nas faces e na testa | metaball negativo + toro + relevo | olho r 0,12 | (±0,30, −0,60, 13,0) | 2 | sandstone | — | 520–560 e 640–680 × 480–520 |
| P8.1.b | Bico curvo: dorso alto, ponta em gancho para baixo, cera na base com narina | cadeia de metaballs achatada | 0,6 de comprimento | ponta (0, −1,1, 12,7) | 1 | sandstone | — | 570–630 × 490–560 |
| P8.1.c | Orelha humana atrás do olho, fora do nemes | metaball + toro | 0,25 × 0,40 | (±0,76, −0,05, 12,8) | 2 | sandstone | — | 478–510 e 707–740 × 490–560 |
| P8.2.a | Anéis da barba (10–12, perpendiculares ao eixo inclinado), ponta achatada um pouco mais larga que o fuste | anéis | passo 0,08 | ao longo de P8.2 | 1 | sandstone | — | 573–627 × 590–758 |
| P8.3.a | Faixas horizontais do nemes (passo ~0,10 m); lapelas da frente em grade (~14 faixas horizontais × 4 colunas, borda interna ±0,41); bloco de trás em degraus (±0,55 → ±0,95) com cauda ±0,84 e franja de estrias verticais de 0,2 m na base | relevo em sulco | sulco 0,03 | superfície de P8.3 | — | sandstone | — | 440–760 × 486–910; lapelas 484–544 e 677–737 × 640–807 |
