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
| `madeira` | `triplanar_relevo` | old_planks_02 1k | portão e galeria |
| `metal` | `triplanar_relevo` | rusty_metal_02 1k | ferragens, lampiões, calhas, pináculos |
| `casca` | `ORMMaterial3D` | bark_brown_02 | troncos |
| `chao` | `ORMMaterial3D` | forrest_ground_01 | chão genérico |
| `terreno` | `terreno.gdshader` | forest_ground_04 2k, forest_leaves_04, rock_face_03 2k, mossy_rock | ver abaixo |
| `folhagem` | `folhagem.gdshader` | `pine_frond.png` (gerada) | galhos de pinheiro |
| `grama`, `samambaia`, `hera` | `folhagem.gdshader` | `grass_tuft.png`, `fern.png`, `ivy.png` (geradas) | vento menor |
| `janela`, `janela_escura` | `janela.gdshader` | — (procedural) | precisa do UV de `ArchDetail` |
| (bandeira) | `bandeira.gdshader` | — | criada em código |

## Shaders

- **`triplanar_relevo.gdshader`**: PBR triplanar + *parallax occlusion* com o mapa de altura (`_disp_`).
  Envelhecimento extra: `ao_volume`/`ao_strength` (oclusão em volume, `AOVolume`: escurece ambiente e cor nos cantos,
  faixa de fuligem sob beirais), `drip_amount` (escorridos sob janelas, máscara por vértice do `ArchDetail`),
  `peel_albedo`/`peel_normal`/`peel_amount` (reboco descascado mostrando a alvenaria; usado no `reboco` com
  castle_wall_slates).
  Parâmetros: `tex_scale` (repetições/m), `relief_depth` (m), `relief_steps`, `tint`, `normal_strength`,
  envelhecimento `moss_amount` (musgo nas faces para cima + manchas), `grime_amount` (sujeira subindo da **origem do
  objeto** até `grime_height` + escorridos verticais), `variation` (manchas de tom em grande escala contra repetição).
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

## Texturas geradas

- Cartões de vegetação: alfa **binário** (alpha scissor) e cor "sangrada" para o fundo transparente (sem borda escura
  nos mipmaps). Cobertura de alfa ~35% funciona bem; folhas/agulhas finas demais somem de longe.
- Textura escura (hera): clareie pela cor por instância: ~2,6× no desktop, 1× na web (sem exposição automática fica
  néon).

## Importação

`project.godot` → `[importer_defaults]`: mipmaps + compressão VRAM em toda textura. Sem isso elas cintilam de longe e a
web fica bem maior. Após mudar o padrão, apague os `.import` das texturas para reimportar (rodar `--import` duas vezes).
