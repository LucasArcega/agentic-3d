# Pipeline: visão geral

[Fluxos compartilhados, builds, validação e sincronização de skills](workflows.md)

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
| `studio_softbox.tscn/.gd`, `env_studio_softbox.tres` | Estúdio de foto para móveis: `AreaLight3D` grande + preenchimento + SDFGI (Forward+), direcionais no resto |
| `outdoor_dusk.tscn` + `env_dusk.tres` | Preset externo: entardecer com HDRI e lua |
| `outdoor_dusk_purple.tscn` + `env_dusk_purple.tres` + `sky_dusk_purple.gdshader` | Preset externo: anoitecer roxo, sol amarelado baixo, nuvens procedurais animadas (**atual do castelo**) |
| `outdoor_preset.gd` | Script dos presets externos: cria a névoa de vale (FogVolume) só fora do Compatibility |
| `camera_outdoor.tres` | Exposição automática + desfoque de fundo das cenas externas |
| `presets/estilizado/` | Snapshot do visual "PS3" anterior (ver `LEIAME.md` lá) |
| `material_library.gd` (`MaterialLibrary`) | Troca materiais do Sculta pelos da biblioteca; `get_material(nome)`; `clay(no)` zera o detalhe de textura (flag `--clay` do `SceneBase`, etapas de forma de um match) |
| `arch_detail.gd` (`ArchDetail`) | Pós-processo de construções: ondulação, UV/luzes de janelas, máscara de escorrido sob as janelas (`COLOR.r`) |
| `ao_volume.gd` (`AOVolume`) | Oclusão em volume (textura 3D por raios de física) para cantos, beirais e contato com o chão; cache em `gerado/` |
| `terrain_data.gd` (`TerrainData`) | Lê o relevo gerado; `height(x, z)`, `build_mesh()` |
| `pine_builder.gd` (`PineBuilder`) | Malha de pinheiro (cartões de galho + miolo) |
| `ground_cover.gd` (`GroundCover`) | Malhas de capim e samambaia |
| `film_finish.gd/.gdshader` (`FilmFinish`) | Vinheta, grão e aberração na câmera |
| `scene_base.gd` (`SceneBase`) | Base das cenas: câmera orbital, cinemática em tomada única, flags `--cam`/`--cine-t`/`--bake-gi`/`--mute`/`--tele=altura[,fov]` (teleobjetiva quase ortográfica, pranchas)/`--ortho` (perde sombra e SSAO), perfil `WEB`, FilmFinish, música, cache de VoxelGI. A cena só implementa `_build()` e ganchos |
| `screenshot.gd` (autoload) | `--shot`/`--shot-delay` (print), `--bench`, `--tris`, `--no=` (medição; ver `docs/desempenho.md`) |
| `mesh_set.gd` (`MeshLibraryLite`) | Lista de malhas salva como recurso (pedras simplificadas) |
| `materials/` | Biblioteca de materiais e shaders (ver `docs/materiais.md`) |

## Ferramentas (`tools/`)

| Comando | Saída |
|---|---|
| `python tools/fetch_polyhaven.py <id> [...] --res 1k` | Texturas (cor, normal GL, ARM, altura), HDRIs (`--res 2k`) e modelos CC0 em `assets/<tipo>/<id>/` |
| `python tools/gen_terrain.py --out projetos/<p>/gerado [--seed] [--drops] [--preview p.png]` | `terrain.bin` + `terrain_flow.png` do projeto (relevo com erosão, ~5 s); a cena passa o caminho para `TerrainData.load_file()` e injeta o `flow_map` no material `terreno` |
| `python tools/gen_dunes.py --out projetos/<p>/gerado --core=x0,x1,y0,y1 [--flat=... --flat-level] [--ramp] [--small-height] [--preview p.png]` | `terrain.bin` de dunas transversais (mesmo formato do `TerrainData`), plano no núcleo e na faixa `--flat` (coordenadas Sculta); comando do divine_triad no docstring |
| `"C:\Program Files\Blender Foundation\Blender 4.5\blender.exe" -b --python tools/<script>.py -- <args>` | Etapa Blender opcional (sempre `-b`, sem janela). Extensão **MPFB** (MakeHuman) instalada: `from bl_ext.blender_org.mpfb.services.humanservice import HumanService; HumanService.create_human()` dá o corpo humano base (malha CC0, ~19 mil vértices) para figuras orgânicas; reinstalar com `blender -b --online-mode --command extension install --enable mpfb` |
| `<blender 5.3> --factory-startup --python tools/blender_brush.py -- <peca>.brush.json` | Traços de pincel de escultura gravados em JSON reaplicados num `.glb` (Grab, Draw, Clay Strips, Inflate, Smooth...): vista ortográfica da prancha (`front/back/left/right`), início, vetor, raio em m, queda, e máscara opcional por segmento (só o membro se move, peso ao longo dele). Abre a janela, aplica, limpa normais, tira o sufixo `.001` dos materiais, exporta e fecha; marca o glb (`brush_spec`) e não reaplica. Roda depois do gerador do glb (ex.: `blender_figure.py`). Hórus: antebraço que a junta não movia (+0,2 m em x), braço 0,61 → 0,68 de frente e 0,67 → 0,76 de costas |
| `C:\Users\lucas\Apps\blender-5.3.1-windows-x64\blender.exe --online-mode` | Blender 5.3.1 portátil (zip oficial, SHA-256 conferido; configuração em `portable/`, ao lado do 4.5, que segue com o MPFB) com o complemento **MCP do Blender Lab** (repositório `https://lab.blender.org/`, GPL-3, fora do repositório): com a janela aberta o servidor sobe sozinho em `localhost:9876` e o conector `Blender` desta sessão executa código ao vivo e tira captura de tela. `--online-mode` é obrigatório (o complemento exige "acesso online" mesmo só em localhost; vale só para a sessão). **Só com janela o pincel de escultura funciona por script**: `bpy.ops.sculpt.brush_stroke` com `temp_override` da área `VIEW_3D` e cada ponto com todos os campos de `OperatorStrokeElement` (`name, location, mouse, mouse_event, pressure, size, x_tilt, y_tilt, time, is_start`). Sem janela: `blender -b --online-mode --command blender_mcp` (MCP sem pincel). Janela aberta vale quando traz ganho ao processo (pincel, captura); o resto continua com `-b` |
| `blender -b --python tools/blender_sculpt.py -- <forma>.sculpt.json [--preview p.png] [--context a.glb;b.glb]` | Forma orgânica por metaballs (fusão suave que o CSG do Sculta não faz): elipsoides (`ell`, negativos para cavar), cadeias de bolas (`chain`: bico, chifre, focinho), esferas e aros soltos; meia-medida = 0,572 × size já convertida; saída glb Y-up com o material nomeado |
| `blender -b --python tools/blender_rocks.py -- <grupos>.rocks.json` | Rochedos fraturados: caixa cortada por planos aleatórios (`bisect`), subdividida e com ruído (`cuts`/`rough` globais ou por grupo: pilha gasta = mais dos dois); `clusters` (um rochedo principal + satélites meio enterrados, altura em fração do tamanho) e `rocks` soltas; saída glb Y-up com o material da biblioteca. Fragmento < ~0,5 m lê como cubo repetido |
| `blender -b --python tools/blender_chip_edges.py -- <peca>.chips.json` | Quinas e arestas lascadas em bloco de pedra: conchas (parabolóides) que dependem só da posição no mundo, então atravessam laje, folhas de `relief_panel.py` e quina sem emenda nem booleana. `chips` colocadas a partir da referência + aleatórias por `groups` (`corner`/`top`/`bottom`); peça lisa com `solid` (voxel remesh), folha de relevo com `open`; `cracks`/`pits` na peça (profundidade das rachaduras finas e furos do `statue_kit.py`), `cracks` no grupo (`step`, `depth`, `width`: rachaduras abertas descendo pelas faces) e `half_top` no grupo para quina de parede inclinada. Saída: um glb com tudo. Na cena: `MaterialLibrary.apply`, sem `ArchDetail` |
| `blender -b --python tools/blender_soft_goods.py -- <peca>.soft.json [modelo,...]` | Estofado e tecido: almofada costurada (corpo + tampas, franzido na costura), cortina com pregas tiradas do brilho da foto, ladrilho de tapete felpudo, tubo dobrado, etiqueta. UV em metros para `corduroy.gdshader`; o exportador glTF inverte o V dos dois UVs |
| `blender -b --python tools/blender_figure.py -- <figura>.body.json [--preview p.png] [--context m.glb] [--cam '{...}']` | Corpo humano do MPFB posado para estátua colossal (`aim`: aponta mão e dedos por direção no mundo, lida nas vistas; `reliefs`: tendões e veias por caminho no osso, ângulo da palma em `frame: "palm"`; `targets`: alvos de detalhe do MPFB como `arms/l-upperarm-muscle-incr`, para musculatura; `drapes`: colar largo e faixas assentados na pele por raios, sem Solidify): macros (gênero, músculo, peso), escala, articulações-alvo em coordenadas Sculta (Stretch To mantém a espessura), rotações de mão/dedos, corte do que fica escondido, braçadeiras que abraçam o braço (`bands`), seções do tronco para o Sculta vestir (`sections`), subdivisão e teto de triângulos → `.glb` em `gerado/` com material da biblioteca. `fit` (proporção do MPFB igualada aos alvos antes de posar: tronco, ombros, braço, antebraço, coxa, canela, por sondagem linear dos alvos de medida; o MPFB para em peso 1) e `deform` (preservar volume + suavização corretiva nas juntas) fazem a pose quase só girar: Hórus tronco 0,90 → 0,94 de frente |
| `blender -b --factory-startup --disable-autoexec --python tools/blender_face.py -- <figura>_head.face.json [--preview p.png] [--measure]` | Cabeça de estátua a partir de uma cabeça humana base (Human Base Meshes do Blender Studio, CC0, em `assets/external/`): assa o Multires no nível pedido (`Head - Planar` guarda os planos do rosto nos níveis altos; nível 4 roda em ~40 s, o 5 passa de 5 min), encaixa por marcos (queixo e sobrancelha dão a escala vertical, ponta do nariz a profundidade, `aspect` alarga o rosto egípcio), corta o que a coroa esconde, relaxa os planos e aplica traços de pincel do `bx_sculpt` (skill `scenario-blender-sculpting`) em coordenadas da cena, com pontos projetados de frente (`front: [[x, z]...]`): pálpebra pesada, arco da sobrancelha, sorriso, lábio, asas do nariz, orelhas abertas (`grab`). `--measure` imprime o perfil da linha média da fonte para achar os marcos. Osíris: rosto de primitivas → rosto humano em planos |
| `python tools/gen_path.py --dir projetos/<p>/gerado --from=x,z --to=x,z [--avoid=x0,z0,x1,z1] [--via=x,z]` | `terrain_path.png`: trilha de menor custo (A* penalizando inclinação) sobre o relevo; o `terreno` desenha terra batida e a cena tira árvores/pedras/mato de cima |
| `python tools/image_tiles.py <imagem> [--out=DIR] [--grids=2,3]` | Recortes ampliados e sobrepostos da imagem de referência com régua na margem em px da imagem original (`full.png`, `full_grid.png`, `g<N>_r<l>c<c>.png`, `index.md`); usado pela skill `image-to-plan` |
| `python tools/plan_check.py <peca>.plano.json [--fit-camera] [--write] [--model-plans]` | Confere o plano de criação: apoios, sobreposições, materiais, projeção das caixas pela câmera contra a imagem; ajusta a câmera, gera as tabelas do `.plano.md`, os sub-planos por modelo e o shot `reference` do `validate.json` |
| `python tools/plan_blockout.py <peca>.plano.json [--min-iou=0.85] [--max-skyline=0.04] [--no-sky]` | Portão de blockout (etapa 0): caixas do plano pela câmera do plano sobre a referência (`build/blockout/<peca>/blockout.png`: referência, blockout cinza, overlay), IoU/largura/altura/deslocamento por modelo, topo contra o céu e aviso de caixa grossa (figura numa caixa só); código de saída 1 se falhar. Antes de modelar qualquer coisa |
| `python tools/relief_trace.py <painel>.trace.json [...] [--preview-only]` | Relevo lido do **sombreado** de uma vista ortogonal (prancha ou foto de fachada, ~150 px/m ou mais, uma luz suave): `planes` (nichos) + `masses` (contorno grosseiro encaixado nas bordas da imagem) + entalhe por shape-from-shading com variação total, dobrado sobre parede inclinada, com degrau ou cavetto pela tabela `rows`. O sinal sai com corpo arredondado; o `relief_panel.py` desenha duas valas em volta dele. Saída `<out>.glb` + `.height.png`. Exemplo: 16 painéis de `osiris_statue_pedestal_gen.py` |
| `tools/statue_kit.py` (importado pelos geradores no Blender) | Peças comuns de estátua: grades e tubos paramétricos, curvas suaves, `load_base` (malha humana CC0), desgaste em função da posição (`cracks`, `pits`, `plates`, `cells`), `refine`, `decimate`, `export` |
| `python tools/relief_panel.py <painel>.relief.json [--preview-only]` | Painel de relevo (etapa 3, entalhe; figuras arredondadas por contorno com `poly` e `line`): campo de altura a partir do recorte retificado da referência (`source.quad` → sulcos nas linhas Canny, opcional luminância) e/ou formas (`rect`, `disc`, `ankh`, `bars`) → folha deslocada com saia, `gerado/<painel>_relief.glb` com o material da biblioteca + `.height.png`. Na cena: `MaterialLibrary.apply`, sem `ArchDetail` |
| `python tools/project_relief.py <peca>.project.json [--maps-only]` (+ `tools/blender_project_relief.py`) | Relevo projetado em superfície curva (etapa 3): mapa de altura por vista da prancha (sulcos nas linhas Canny + luminância em banda, zero fora da figura e junto ao contorno) → no Blender sem janela, cada vértice é projetado nas vistas que o veem (de frente e sem oclusão) e deslocado pela normal → `gerado/<parte>_relief.glb`. Imprime por vista os vértices vistos e a parcela dentro da figura. Só depois da forma secundária aprovada |
| `python tools/item_pairs.py <ref> <render> --boxes <peca>.regions.json [--item nome]` | Par de recortes por item (referência, render, linhas) com grade A1–C3, para o `visual-reviewer` no modo `comparador`; o `validate.py` grava em `<shot>_pairs/` |
| `python tools/figure_rows.py <ref> [<render>] --box x0,y0,x1,y1 [--bg]` | Proporção de figura medida: largura da silhueta por linha como fração da altura, cabeça+coroa, pescoço e ombros, referência × render; alimenta `joints`/`pose_scale` do `.body.json`. `pose_scale` aceita `[x, y, z]` (y = comprimento; mover `joints` não encurta o membro). Junta não é pele: subir a clavícula quase não alarga o ombro, e cotovelo dobrado acima de ~120° fecha a pele do MPFB; meça a malha (vértice mais baixo, extremos por faixa) com `subdiv` 0 antes de validar. Membro mais grosso que o alvo máximo do MPFB (peso 1): `thicken` no `.body.json` (escala radial anisotrópica por osso, sem janela); `FIGURE_BONES=spine_03,...` imprime cabeça, cauda e eixos 0°/90° dos ossos posados para escrever `reliefs` |
| `python tools/print_check.py <peca>.spec.json [--targets] [--coupon]` | Peça para impressão 3D: diâmetros a modelar, conferência de cada medida da spec na malha (furo inscrito, paredes, balanços, camada, mesa) e exportação `modelos/print/<peca>.3mf/.stl/.svg/.png/.report.md`; cupom de ajuste (ver `docs/impressao-3d.md`) |
| `python tools/check_setup.py [--sculta]` | Confere as dependências (Python, numpy, Pillow, Node, Godot 4.7.2, templates web, ffmpeg) e mostra o comando que corrige cada falta (ver `docs/instalacao.md`) |
| `python tools/validate.py <projeto> [--full] [--bake] [--export]` | Validação em um comando: prints desktop+web, folha de contato, erros, FPS, triângulos (ver `docs/validacao-e-exportacao.md`) |
| `python tools/canny_lines.py edges <imagem>` / `compare <ref> <render> --boxes <peca>.regions.json --out-dir <pasta>` | Mapas de linhas Canny (o esqueleto do ControlNet-Canny, para medir, não gerar): mapa de qualquer imagem; sobreposição render × referência (vermelho = linha só na referência = entalhe faltando, verde = sobrando, amarelo = os dois), cobertura, precisão, F1 e melhor deslocamento por item. Guia a modelagem um item por vez (ver `docs/validacao-e-exportacao.md`) |
| `python tools/control_maps.py mlsd|color <imagem>` / `compare <ref> <render> --boxes ... --out-dir ...` | Mapas clássicos do ControlNet (sem rede neural): segmentos retos H/V/O, linhas paralelas por item (degraus, fiadas, pregas, colunas de glifos), grade de ΔE com o eixo que erra e SSIM por escala |
| `python tools/sheet_views.py <peca>.sheet.json` | Prancha de modelo (várias vistas): recorte por vista, escala x retificada por par, `<peca>.<vista>.ref.png` + `<peca>.match.json` para `validate.py --config=` (ver `docs/validacao-e-exportacao.md`) |
| `python tools/match_color.py <dir> <shots> <prefixo ref> --rows=y0:y1` / `python tools/sheet_rows.py ...` | Fator de tint por razão linear (referência ÷ render) / larguras da silhueta por linha em metros, referência × render |
| `python tools/gen_pine_frond.py` | `assets/generated/pine_frond.png` |
| `python tools/gen_ground_cover.py` | `grass_tuft.png`, `fern.png`, `ivy.png` |
| `G --headless --path . --script tools/gen_rock_lods.gd` | `rocks_mid.res` / `rocks_low.res` (pedras simplificadas, 2000/400 tris) |
| `npx -y sculta-3d eval --scene --out m.glb m.sculta` | Modelo multi-peça (uma malha por parte/material) |
| `powershell -File tools/gravar_video.ps1 [-Cena] [-Segundos] [-Saida]` | MP4 1080p 24 fps da cena com áudio (Movie Maker + ffmpeg; ver `docs/validacao-e-exportacao.md`) |
| Malha gerada por IA (imagem/texto → malha) ou malha pronta de acervo livre (evite nuvem e pago; download gratuito vale, até não comercial, em `assets/external/` se não puder redistribuir) | Base para peça orgânica que primitiva e relevo não fecham (estátua, rosto, pano). Salvar em `projetos/<p>/modelos/` ou `gerado/` com `ORIGEM.md` (fonte, link, licença, prompt/imagem, data); depois `MaterialLibrary`, corte de triângulos e validação como qualquer peça. Restrição 4 do `CLAUDE.md` |
| `python tools/ai_mesh.py --front=F.png [--back --left --right] --out=<p>/gerado/<n>_ai.glb` | Malha base por IA, sem custo: envia as vistas ao Space `tencent/Hunyuan3D-2mv` (`pip install gradio_client`), salva o `.glb` e `<n>_ai.origem.json`. Só forma; ~10 s. Depois `blender -b --python tools/blender_fit_mesh.py -- in.glb out.glb --height=H --center=x,y --mat=<material> --tris=N` põe na escala/posição do Sculta e corta triângulos; `--conform=<json de tools/sheet_spans.py <peca>.project.json out.json>` casa largura e profundidade com a prancha por faixa de altura |
| `python tools/views_to_refs.py --front= --left= --back= --right= --out=<prefixo> --height=<m> [--ppm --crop --suffix]` | Vistas separadas (uma imagem por vista) → recortes na geometria dos shots de prancha; rodar em duas escalas (40 px/m para validar, maior para cor). Com `"texture": 4096` no `.project.json`, `tools/project_relief.py` assa a cor das vistas em textura (`tools/blender_project_texture.py`) em vez de cor por vértice (teto ~45 px/m). Padrão do projeto: `python tools/views_to_refs.py <peca>.views.json` (todas as escalas de uma vez). |
| MCP `elevenlabs` (`.mcp.json`, nó `music`, `eleven_music_v2_5`, instrumental) | Trilha em `projetos/<p>/audio/` + `ORIGEM.md` com prompt e IDs (exceção à regra de assets CC0); ~900 créditos por faixa de 60 s. No Godot: `AudioStreamMP3.loop = true` por script |

Dependências Python: `numpy`, `Pillow`.

## Cena de referência

`projetos/draculas_castle/` (cena `castelo.tscn`, script `castelo.gd`, modelo `modelos/castelo.sculta`): tudo o que está nos docs aparece ali (relevo, floresta, rochas,
vegetação rasteira, castelo com detalhes, holofotes, janelas, lampiões, bandeira, hera, cinemática). `projetos/teste_flange/main.tscn` é a cena
de teste de física com o estúdio (flanges caindo).

## Ferramentas de modelagem disponíveis

- Sculta (modelagem CSG por código) e Hullyeah (casco convexo): MCPs em `.mcp.json`.
- Animação: no próprio Godot (sem Mixamo).
