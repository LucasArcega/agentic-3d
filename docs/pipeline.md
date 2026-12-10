# Pipeline: visão geral

```
projetos/<p>/modelos/<m>.sculta ──sculta eval --scene──► <m>.glb
                                               │ instanciar no Godot
                                               ▼
                         ArchDetail.process()  (imperfeição, UV de janelas, luzes das janelas)
                                               ▼
                         MaterialLibrary.apply()  (mat("pedra") → shared/materials/pedra.tres)
                                               ▼
   preset de ambiente (shared/outdoor_<clima>.tscn | studio.tscn) + cena (relevo, vegetação, luzes, câmera)
                                               ▼
               prints desktop/web ──► VoxelGI (cache) ──► export web (build/web) + janela desktop
```

## Renderizadores

- Desktop: **Forward+** (SDFGI, VoxelGI, SSAO/SSIL, névoa volumétrica, FogVolume, TAA).
- Web: **Compatibility** (`rendering_method.web="gl_compatibility"`). Sem os recursos acima; a cena precisa continuar
  bonita só com luzes diretas, céu, névoa simples e emissivos.
- Mobile: `mobile` (não validado ainda).

## Arquivos compartilhados (`shared/`)

| Arquivo | Para quê |
|---|---|
| `studio.tscn`, `studio_environment.tres`, `floor_material.tres` | Preset de estúdio para objetos/peças |
| `outdoor_dusk.tscn` + `env_dusk.tres` | Preset externo: entardecer com HDRI e lua |
| `outdoor_dusk_purple.tscn` + `env_dusk_purple.tres` + `sky_dusk_purple.gdshader` | Preset externo: anoitecer roxo, sol amarelado baixo, nuvens procedurais animadas (**atual do castelo**) |
| `outdoor_preset.gd` | Script dos presets externos: cria a névoa de vale (FogVolume) só fora do Compatibility |
| `camera_outdoor.tres` | Exposição automática + desfoque de fundo das cenas externas |
| `presets/estilizado/` | Snapshot do visual "PS3" anterior (ver `LEIAME.md` lá) |
| `material_library.gd` (`MaterialLibrary`) | Troca materiais do Sculta pelos da biblioteca; `get_material(nome)` |
| `arch_detail.gd` (`ArchDetail`) | Pós-processo de construções: ondulação, UV/luzes de janelas, máscara de escorrido sob as janelas (`COLOR.r`) |
| `ao_volume.gd` (`AOVolume`) | Oclusão em volume (textura 3D por raios de física) para cantos, beirais e contato com o chão; cache em `gerado/` |
| `terrain_data.gd` (`TerrainData`) | Lê o relevo gerado; `height(x, z)`, `build_mesh()` |
| `pine_builder.gd` (`PineBuilder`) | Malha de pinheiro (cartões de galho + miolo) |
| `ground_cover.gd` (`GroundCover`) | Malhas de capim e samambaia |
| `film_finish.gd/.gdshader` (`FilmFinish`) | Vinheta, grão e aberração na câmera |
| `scene_base.gd` (`SceneBase`) | Base das cenas: câmera orbital, cinemática em tomada única, flags `--cam`/`--cine-t`/`--bake-gi`/`--mute`, perfil `WEB`, FilmFinish, música, cache de VoxelGI. A cena só implementa `_build()` e ganchos |
| `screenshot.gd` (autoload) | `--shot`/`--shot-delay` (print), `--bench`, `--tris`, `--no=` (medição; ver `docs/desempenho.md`) |
| `mesh_set.gd` (`MeshLibraryLite`) | Lista de malhas salva como recurso (pedras simplificadas) |
| `materials/` | Biblioteca de materiais e shaders (ver `docs/materiais.md`) |

## Ferramentas (`tools/`)

| Comando | Saída |
|---|---|
| `python tools/fetch_polyhaven.py <id> [...] --res 1k` | Texturas (cor, normal GL, ARM, altura), HDRIs (`--res 2k`) e modelos CC0 em `assets/<tipo>/<id>/` |
| `python tools/gen_terrain.py --out projetos/<p>/gerado [--seed] [--drops] [--preview p.png]` | `terrain.bin` + `terrain_flow.png` do projeto (relevo com erosão, ~5 s); a cena passa o caminho para `TerrainData.load_file()` e injeta o `flow_map` no material `terreno` |
| `python tools/gen_path.py --dir projetos/<p>/gerado --from=x,z --to=x,z [--avoid=x0,z0,x1,z1] [--via=x,z]` | `terrain_path.png`: trilha de menor custo (A* penalizando inclinação) sobre o relevo; o `terreno` desenha terra batida e a cena tira árvores/pedras/mato de cima |
| `python tools/image_tiles.py <imagem> [--out=DIR] [--grids=2,3]` | Recortes ampliados e sobrepostos da imagem de referência com régua na margem em px da imagem original (`full.png`, `full_grid.png`, `g<N>_r<l>c<c>.png`, `index.md`); usado pela skill `image-to-plan` |
| `python tools/plan_check.py <peca>.plano.json [--fit-camera] [--write] [--model-plans]` | Confere o plano de criação: apoios, sobreposições, materiais, projeção das caixas pela câmera contra a imagem; ajusta a câmera, gera as tabelas do `.plano.md`, os sub-planos por modelo e o shot `reference` do `validate.json` |
| `python tools/print_check.py <peca>.spec.json [--targets] [--coupon]` | Peça para impressão 3D: diâmetros a modelar, conferência de cada medida da spec na malha (furo inscrito, paredes, balanços, camada, mesa) e exportação `modelos/print/<peca>.3mf/.stl/.svg/.png/.report.md`; cupom de ajuste (ver `docs/impressao-3d.md`) |
| `python tools/check_setup.py [--sculta]` | Confere as dependências (Python, numpy, Pillow, Node, Godot 4.7.2, templates web, ffmpeg) e mostra o comando que corrige cada falta (ver `docs/instalacao.md`) |
| `python tools/validate.py <projeto> [--full] [--bake] [--export]` | Validação em um comando: prints desktop+web, folha de contato, erros, FPS, triângulos (ver `docs/validacao-e-exportacao.md`) |
| `python tools/gen_pine_frond.py` | `assets/generated/pine_frond.png` |
| `python tools/gen_ground_cover.py` | `grass_tuft.png`, `fern.png`, `ivy.png` |
| `G --headless --path . --script tools/gen_rock_lods.gd` | `rocks_mid.res` / `rocks_low.res` (pedras simplificadas, 2000/400 tris) |
| `npx -y sculta-3d eval --scene --out m.glb m.sculta` | Modelo multi-peça (uma malha por parte/material) |
| `powershell -File tools/gravar_video.ps1 [-Cena] [-Segundos] [-Saida]` | MP4 1080p 24 fps da cena com áudio (Movie Maker + ffmpeg; ver `docs/validacao-e-exportacao.md`) |
| MCP `elevenlabs` (`.mcp.json`, nó `music`, `eleven_music_v2_5`, instrumental) | Trilha em `projetos/<p>/audio/` + `ORIGEM.md` com prompt e IDs (exceção à regra de assets CC0); ~900 créditos por faixa de 60 s. No Godot: `AudioStreamMP3.loop = true` por script |

Dependências Python: `numpy`, `Pillow`.

## Cena de referência

`projetos/draculas_castle/` (cena `castelo.tscn`, script `castelo.gd`, modelo `modelos/castelo.sculta`): tudo o que está nos docs aparece ali (relevo, floresta, rochas,
vegetação rasteira, castelo com detalhes, holofotes, janelas, lampiões, bandeira, hera, cinemática). `projetos/teste_flange/main.tscn` é a cena
de teste de física com o estúdio (flanges caindo).

## Ferramentas de modelagem disponíveis

- Sculta (modelagem CSG por código) e Hullyeah (casco convexo): MCPs em `.mcp.json`.
- Animação: no próprio Godot (sem Mixamo).
