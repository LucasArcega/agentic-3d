# Biblioteca de materiais

`MaterialLibrary.apply(no)` troca cada material cujo nome (minúsculo) bate com `shared/materials/<nome>.tres`.
`MaterialLibrary.get_material("nome")` para uso em código. Tudo com projeção **triplanar em mundo** (não precisa de UV),
exceto onde indicado.

## Materiais

| Nome | Shader/tipo | Textura (Poly Haven) | Notas |
|---|---|---|---|
| `pedra` | `triplanar_relevo` | castle_wall_slates 2k | relevo 7 cm, musgo 0,5, sujeira 0,8 |
| `reboco` | `triplanar_relevo` | white_plaster_02 2k | corpo e torres do castelo, relevo 1,5 cm, sujeira 0,8 |
| `cantaria` | `triplanar_relevo` | rock_face_03 2k | pedra clara aparelhada, relevo 1,2 cm |
| `telha` | `triplanar_relevo` | clay_roof_tiles_02 1k | relevo 5 cm, musgo 0,35, tint terracota (1,05; 0,8; 0,62) |
| `rocha` | `triplanar_relevo` | rock_face_03 2k | relevo 15 cm, musgo 0,7 |
| `sandstone` | `triplanar_relevo` | worn_rock_natural_01 2k | arenito esculpido ocre-dourado (divine_triad), tint (1,08; 0,97; 0,74), relevo 4 cm, mais pálido que a areia |
| `sandstone_recess` | `triplanar_relevo` | worn_rock_natural_01 2k | fundo de painel entalhado: `sandstone` escurecido (tint 0,6×), sem pó, areia, lasca nem rachadura. Placa 4 mm à frente do piso do recorte; o relevo fica claro sobre ela. Relevo de 5 cm não projeta sombra que o mapa do sol resolva a 35 m: sem o fundo escuro o entalhe some |
| `sandstone_fine` | `triplanar_relevo` | worn_rock_natural_01 2k | corpos esculpidos (Hórus, Ísis): `sandstone` com estrato 0,12, relevo 2 cm, normal 0,55, contraste 0,28, para a luz ler a anatomia |
| `paving` | `triplanar_relevo` | sandstone_cracks 2k | lajes da avenida, tint (0,95; 0,8; 0,58), relevo 1,5 cm, escala 0,4 |
| `rock_desert` | `triplanar_relevo` | rock_06 2k | rochas e mesas do deserto, tint (1,05; 0,82; 0,58), saturação 0,35, relevo 4 cm; mesas distantes usam cópia com `tex_scale` 0,012 (senão vira grade) |
| `sand` | `triplanar_relevo` | sand_02 2k | areia das dunas, tint forte (1,9; 1,25; 0,5) medido contra a referência, ripples |
| `madeira` | `triplanar_relevo` | old_planks_02 1k | portão e galeria |
| `metal` | `triplanar_relevo` | rusty_metal_02 1k | ferragens, lampiões, calhas, pináculos |
| `casca` | `ORMMaterial3D` | bark_brown_02 | troncos |
| `chao` | `ORMMaterial3D` | forrest_ground_01 | chão genérico |
| `terreno` | `terreno.gdshader` | forest_ground_04 2k, forest_leaves_04, rock_face_03 2k, mossy_rock | ver abaixo |
| `folhagem` | `folhagem.gdshader` | `pine_frond.png` (gerada) | galhos de pinheiro |
| `grama`, `samambaia`, `hera` | `folhagem.gdshader` | `grass_tuft.png`, `fern.png`, `ivy.png` (geradas) | vento menor |
| `janela`, `janela_escura` | `janela.gdshader` | — (procedural) | precisa do UV de `ArchDetail` |
| `fibre_skin`, `fibre_dark`, `pearl`, `mantle` | `fibre.gdshader` | — (cor por vértice) | pele fibrosa, avesso escuro, olho e manto do `fractal_core`; a malha precisa trazer `COLOR` (alfa 0 = sem pintura) |
| `glass_shard`, `glass_blade`, `veil_back` | `veil_glass.gdshader` | `image` definida pela cena | vidro abstrato de luz: folha, lâmina e véu distante (`fractal_core`) |
| `light_flare`, `light_mist` | `light_flare.gdshader` | — | ponto de luz com halo e estrela, e mancha de névoa, em `QuadMesh` |
| `bead` | `bead.gdshader` | — | esfera pequena de vidro fumê para `MultiMesh`; cor da instância: rgb = tom, alfa = luz própria |
| (bandeira) | `bandeira.gdshader` | — | criada em código |

## Shaders

- **`fibre.gdshader`**: cor pintada por vértice (`COLOR.rgb` em sRGB, `COLOR.a` = onde há pintura) e fios finos ao
  longo de um eixo do UV, que somem antes de serrilhar. `paint_gain`/`paint_gamma` calibram contra a referência,
  `strands_along_v` troca o eixo, `base_color` vale sem pintura e em `--clay`. Malha sem `COLOR` lê branco: gere alfa 0.

- **`veil_glass.gdshader`**: folha aditiva sem luz (não precisa de ordenação). `UV` = lugar em `image`, `UV2.x` = distância à
  borda em metros (aresta acesa). `facing_fade` apaga a folha vista de lado, `near_fade` antes de a câmera atravessar.
  Para refazer uma pintura em camadas, divida a luz de cada pixel pelo número de folhas nele. Todo material aditivo leva
  `fog_disabled`, senão a névoa volumétrica soma a cor dela no quad inteiro. A cena que troca `image` guarda uma
  referência ao material: sem ela o recurso sai do cache e volta sem imagem.

- **`triplanar_relevo.gdshader`**: PBR triplanar + *parallax occlusion* com o mapa de altura (`_disp_`).
  Envelhecimento extra: `ao_volume`/`ao_strength` (oclusão em volume, `AOVolume`: escurece ambiente e cor nos cantos,
  faixa de fuligem sob beirais), `drip_amount` (escorridos sob janelas, máscara por vértice do `ArchDetail`),
  `peel_albedo`/`peel_normal`/`peel_amount` (reboco descascado mostrando a alvenaria; usado no `reboco` com
  castle_wall_slates).
  `mesh_normal` (padrão 0; use 1 em estátua e superfície curva: com 0 a normal se apoia nos eixos do mundo e a esfera
  parece um cubo). Parâmetros: `tex_scale` (repetições/m), `relief_depth` (m), `relief_steps`, `tint`, `normal_strength`,
  envelhecimento `moss_amount` (musgo nas faces para cima + manchas), `grime_amount` (sujeira subindo da **origem do
  objeto** até `grime_height` + escorridos verticais), `variation` (manchas de tom em grande escala contra repetição).
  Correção da foto e deserto (todos desligados por padrão): `albedo_contrast` (< 1 doma manchas fortes da foto, que em
  peça grande leem como camuflagem), `albedo_saturation` (< 1 puxa textura vermelha/roxa para o cinza antes do
  `tint`), `strata_amount`/`strata_spacing`/`strata_tint` (bandas horizontais de sedimento em altura de mundo, com
  ruído), `dust_amount`/`dust_color` (pó nas faces para cima), `ripple_amount`/`ripple_length`/`ripple_dir`
  (ondulações de vento na areia: normal procedural que some com a distância; perfil assimétrico, amplitude em manchas
  e direção que gira com ruído largo, senão lê como onda impressa), `foot_sand_amount`/`foot_sand_height`/
  `foot_sand_color`/`foot_sand_base` (areia do chão subindo no pé da peça, a partir da altura `foot_sand_base` acima
  da origem: peça sobre terraço usa a altura do terraço; a cor é a da areia do chão, não o pó da pedra),
  `edge_wear` (quinas gastas e claras), `spall_amount`/`spall_scale` (lascas, manchas de perda de superfície) e
  `crack_amount`/`crack_scale` (rachaduras), `roughness_floor` (rugosidade mínima: pedra fosca) e `specular_amount`
  (padrão 0,5 do Godot; rocha escura pede ~0,15, senão o reflexo do céu a acinzenta). A altura do `foot_sand_*` é
  medida da **origem do objeto**: peça do Blender com origem no centro (rochedos do `blender_rocks.py`) fica coberta
  de areia inteira, então use `foot_sand_amount` 0 nela (o contato vem dos montes de areia). Rachadura, lasca e aresta escurecem para um tom neutro
  (`shade_neutral`): multiplicar a cor de pedra quente dá traço laranja saturado que lê como ferrugem. Valores do deserto: `sandstone`
  contraste 0,4 e estratos 0,6; `rock_desert` saturação 0,35 e pó 0,6; `sand` ripples 0,35 (0,55 vira padrão). No modo
  `match` do `divine_triad` (2026-12-11) os tints foram medidos contra a referência dourada por ΔE em CIELAB (razão
  linear render × referência por região, aplicada com amortecimento): `sandstone` (1,35; 1,05; 0,245), `sand`
  (2,13; 1,38; 0,186), `paving` (0,92; 0,5; 0,143), `rock_desert` (0,78; 0,55; 0,12); o estado "photo" anterior está em
  `shared/presets/divine_triad_photo/`.
- **`terreno.gdshader`**: chão (duas escalas/rotações misturadas por ruído = sem repetição visível) + manchas de folhas
  onde o mapa de escoamento indica sedimento (canal G) + rocha triplanar nas encostas (`slope_start/end`) com musgo por
  cima + ravinas escuras e úmidas (canal R). Normais por perturbação (malha sem tangentes).
- **`folhagem.gdshader`**: cartões com recorte por alfa (`alpha_cut`), dupla face, vento (`wind_strength`), luz
  atravessando (`BACKLIGHT`); a cor por instância do MultiMesh **multiplica** a textura.
- **`janela.gdshader`**: interior falso (*interior mapping*): raio da câmera intersecta um cômodo virtual
  (`room_size`), com lambri, piso, teto, móvel, cantos escuros, lampião (`lamp_energy` ~16 por causa da exposição
  automática) e cortina em parte das janelas; caixilho de chumbo em losangos e reflexo. `lit` = 1 (acesa) ou 0,02.
- **`bandeira.gdshader`**: ondas crescendo do mastro (UV.x) com caimento; campo vermelho, faixa e emblema dourados.
- **`../sky_dusk_purple.gdshader`** (céu) e **`../film_finish.gdshader`** (pós) estão em `docs/ambiente-e-luz.md`.

## Material novo

1. `python tools/fetch_polyhaven.py <id> --res 1k` (2k só para superfícies grandes e próximas). O baixador já traz
   o mapa de altura (`_disp_`) quando existe.
2. Copie `pedra.tres` (com relevo) ou `casca.tres` (simples) e troque caminhos, `tex_scale`, `tint`, relevo e
   envelhecimento. Superfícies lisas (madeira, metal): `relief_depth` ≤ 0,01 e `moss_amount = 0`.
3. Nomeie igual ao `mat("...")` do Sculta.

## Tecidos (UV em metros)

- `corduroy` e `curtain_fabric` usam `corduroy.gdshader`: canelado desenhado no tamanho real (`wale_width` em metros, 0 = liso),
  que se dissolve na média antes de virar moiré. Precisa da malha do `tools/blender_soft_goods.py` (UV em metros).
- `rug_pile`: fios do ladrilho de tapete; a cor vem de um mapa de retalhos no mundo (`patch_map`, 1 px = 1 cm).
- Cena com canelado fino: `FilmFinish` sem aberração cromática (`aberration` 0), senão surgem franjas coloridas.

## Texturas geradas

- Cartões de vegetação: alfa **binário** (alpha scissor) e cor "sangrada" para o fundo transparente (sem borda escura
  nos mipmaps). Cobertura de alfa ~35% funciona bem; folhas/agulhas finas demais somem de longe.
- Textura escura (hera): clareie pela cor por instância: ~2,6× no desktop, 1× na web (sem exposição automática fica
  néon).

## Importação

`project.godot` → `[importer_defaults]`: mipmaps + compressão VRAM em toda textura. Sem isso elas cintilam de longe e a
web fica bem maior. Após mudar o padrão, apague os `.import` das texturas para reimportar (rodar `--import` duas vezes).
