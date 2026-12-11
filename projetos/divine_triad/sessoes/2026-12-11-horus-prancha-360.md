# 2026-12-11: Hórus da prancha 360 (modo match)

Pedido: "No divine triad, vá até a pasta 360 e observe a referência de horus. Precisamos fazer a modelagem 3d dele,
usando o exact match." Escolhas: peça isolada (o Hórus do templo não muda), pedestal faz parte, metas IoU ≥ 0,9,
ΔE ≤ 10, SSIM ≥ 0,5. Depois: "Se a textura atrapalha, por que ela ainda ta entrando nessa fase?"
Snapshot antes: não houve (peça nova).

## Feito
1. `tools/sheet_views.py` + `modelos/horus_statue.sheet.json`: recorta as 4 vistas da prancha (40 px = 1 m, chão na
   linha 645,5), retifica a escala x por par de vistas (a prancha de IA deriva 5–10% entre vistas, medido na largura do
   pedestal) e escreve `horus_statue.<vista>.ref.png` + `horus_statue.match.json`.
2. `tools/validate.py`: `--config=<arquivo>` (vários validate por projeto), silhueta contra fundo liso
   (`"silhouette": "background"`), cor por faixa de linhas (`bands`), SSIM mascarado pela figura, `ssim_width` e
   `lowpass_px`.
3. `shared/scene_base.gd`: `--ortho=metros` e `--tele=metros` (teleobjetiva fov 5°, quase ortográfica, com sombras).
4. Preset `shared/studio_sheet.tscn` + `env_studio_sheet.tres`: fundo creme da prancha, sem chão, chave do alto à
   direita (~60° do eixo, 32° de altura), tonemap linear.
5. Cena `horus_statue.tscn/.gd` (estátua gira com `--turn=`, `--clay`) e `validate.horus_statue.json` (4 vistas + 3/4).
6. Modelo: corpo MPFB (`horus_statue_body.body.json`), cabeça por metaballs (`horus_statue_head.sculpt.json`),
   acessórios (`horus_statue_gen.py`: coroa dupla, khabet, peruca, lappets, colar, ankh, cinto, saiote, avental),
   pedestal (`horus_statue_pedestal_gen.py`, relevos do falcão e glifos, recesso de 10 cm).
7. `tools/match_color.py` (razão linear de cor por faixa) e `tools/sheet_rows.py` (larguras da silhueta por linha,
   referência × render, em metros).

## Aprendizados
- **Textura fora da fase de forma.** Comparar render texturizado com a prancha mede poros, não forma. Render "clay"
  (`--clay`: só cor média) + mesmo passa-baixa nas duas imagens (`lowpass_px` 1,5 ≈ 4 cm) levou o SSIM de 0,20–0,27
  a 0,32–0,43 sem mudar o modelo. Textura vira fase própria, com métrica própria.
- **Câmera ortográfica do Godot perde sombra projetada e SSAO.** Cinto, ankh e relevos do pedestal sumiam nas vistas;
  na perspectiva apareciam. `--tele` (fov 5° a ~190 m, near/far apertados em ±25 m) é quase ortográfica e mantém
  ambos. Não comparar forma com `--ortho`.
- **`shadow_normal_bias` 2 apaga entalhe raso:** nada com menos de ~20 cm projetava sombra. Prancha: bias 0,03,
  normal bias 0,4, uma divisão ortogonal (`directional_shadow_mode = 0`).
- **Medir o teto antes de perseguir a meta:** a própria referência sem textura (mediana 9 px) dá SSIM 0,83–0,86
  contra ela mesma; deslocada 1 px dá 0,93. Então 0,5 é alcançável e o que falta é forma, não ruído da prancha.
- **Luz mais dura não substitui geometria:** contraste local do render ~65% do da referência; endurecer a luz (mais
  sol, menos ambiente, SSAO forte) baixou o SSIM 0,01–0,02. O termo de estrutura quer a sombra no mesmo lugar.
- **Decompor o SSIM:** luminância 0,99, contraste ~0,80, estrutura 0,43–0,54; o mapa por faixa é baixo em toda a
  altura e as bordas da silhueta deslocadas 1–2 px viram faixas pretas.
- **Loft sólido engole o que está dentro:** o saiote fechado escondia as pernas (lia como vestido). Abertura em V
  recortada na frente (prisma `extrude2d`) mostra as canelas sem mudar o perfil lateral (as abas laterais o definem).
- **Acessório que não segue o corpo vira prateleira:** colar como anel revolvido saía 40 cm à frente do peito; casca
  sobre as seções medidas do torso (+7 cm) e borda inferior em V por dois cortes inclinados resolve.
- **Cor por razão linear responde ~quadrático ao tint** neste shader: amortecer com expoente 0,5 (0,6–0,8 oscilou).
- **Janela maior que a tela é cortada** (1320 → 1061 px): vistas 400×880.
- **Platô:** r11–r15, cinco rodadas de geometria sem subir o SSIM → parar e perguntar (escultura peça por peça).

## Medições
r15 (clay, `--tele`, passa-baixa 1,5 px, SSIM a 150 px):

| Vista | IoU | ΔE estátua / pedestal | SSIM |
|---|---|---|---|
| frente | 0,91 | 2,2 / 3,4 | 0,36 |
| esquerda | 0,89 | 2,0 / 1,5 | 0,40 |
| costas | 0,90 | 2,9 / 2,9 | 0,43 |
| direita | 0,84 | 2,7 / 2,2 | 0,32 |

Direita limitada pela prancha: a mão erguida aparece ~1,5 m à frente na vista direita e não na esquerda. FPS: ainda
não medido (só no fecho).

## Pendências
- Decisão do usuário: esculpir peça por peça (torso com musculatura, saiote envelope com pregas diagonais, peruca em
  mechas, cabeça), fechar a forma por IoU + cor, ou meta intermediária SSIM ≥ 0,45.
- Fase de textura (sem `--clay`) com métrica própria; retocar cor depois.
- `--full` (FPS) uma vez no fecho.
