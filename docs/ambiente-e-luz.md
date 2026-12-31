# Ambiente, luz e câmera

## Presets

| Preset | Uso | Conteúdo |
|---|---|---|
| `shared/studio.tscn` | Objetos/peças | Céu, sol 1,25, preenchimento, chão albedo ~0,36 (acima de ~0,5 estoura na web), ambiente 0,3, névoa 0,005, Filmic |
| `shared/studio_sheet.tscn` | Prancha de modelo (a peça gira, câmera fixa) | Sem chão, fundo creme (0,957; 0,914; 0,874), chave do alto à direita (~60° do eixo da vista, 32° de altura, 2,1), preenchimento 0,2, ambiente 0,18, tonemap linear, SSAO; sombra com bias 0,03 / normal 0,4 e uma divisão (entalhe de 5–10 cm precisa projetar sombra). Mais dura (2,6 / 0,08) baixou o SSIM |
| `shared/studio_sheet_soft.tscn` | Prancha ilustrada com sombra clara (Ísis) | Herda a anterior: chave 1,42 sem tamanho angular (a penumbra pontilhava sombra pequena), preenchimento 0,7, ambiente 0,80, SSAO 2,6. Escolher pelos percentis de brilho da prancha: 25% / 75% perto de 0,8 pede esta; abaixo de 0,65, a dura |
| `shared/studio_sheet_front.tscn` | Prancha iluminada quase de frente, do alto à esquerda (Osíris) | Herda `studio_sheet`: chave `rotation (-0.95, -0.8, 0)`, 1,42, sem tamanho angular; preenchimento 0,4 pela direita. Escolher quando os terços esquerdo, central e direito da figura têm brilho parecido (até ~10%) na vista de frente |
| `shared/studio_softbox.tscn` | Móveis e interiores | Softbox (`AreaLight3D` 2,4 × 1,8 m) no alto à esquerda: tampos claros e frentes escuras; preenchimento fraco à direita, AgX, SSAO/SSIL. SDFGI a 0,45: acima disso o tapete tinge o estofado escuro de laranja |
| `shared/void_cold.tscn` | Peça abstrata no vazio (fractal_core) | Sem chão nem céu, fundo quase preto azulado, chave 0,75 do alto à esquerda, contraluz azul 0,7 com sombra, AgX, SSAO, brilho, névoa volumétrica ligada com densidade 0 (a cena cria os `FogVolume`). A luz que pertence à peça é criada pela cena |
| `shared/outdoor_dusk.tscn` | Externo, entardecer | HDRI `belfast_sunset_puresky` (energia 0,35), lua fraca azulada |
| `shared/outdoor_dusk_purple.tscn` | Externo, anoitecer roxo (castelo) | Céu procedural roxo, **sol** amarelado a ~7° (`rotation (-0.13, 3.8, 0)`, cor (1, 0.74, 0.42), energia 1,4) |
| `shared/outdoor_desert_noon.tscn` | Externo, deserto ao meio-dia (divine_triad) | `ProceduralSkyMaterial` azul saturado, **sol** a 45° da direita-frente (`rotation (-0.785, 1.222, 0)`, energia 2,5), ambiente 0,3, névoa 0,0008 com perspectiva aérea 0,6, exposição fixa (`camera_desert.tres`, sem DOF). Usado no nível 4 (só desktop) |
| `shared/presets/estilizado/` | Visual "PS3" anterior | Snapshot de ambiente, câmera, materiais e código |

Clima novo = copiar um `outdoor_*.tscn` + `env_*.tres` e ajustar. O ambiente padrão do projeto (`project.godot`) é o do estúdio.

## Céu procedural (`shared/sky_dusk_purple.gdshader`)

- Degradê horizonte (quente perto do sol, lilás longe) → `mid_color` → zênite violeta escuro.
- Sol: disco + halo apertado; segue o `DirectionalLight3D` da cena (`LIGHT0_DIRECTION`). Para o sol aparecer no quadro,
  gire a luz no Y até a direção do sol (−frente da luz) cair perto da direção da câmera.
- Nuvens: duas camadas de fbm projetadas no domo, derivando com `wind`; borda fina e lado do sol douradas, miolo roxo;
  escondem o sol quando passam na frente. `cloud_coverage` controla a cobertura.
- Céu animado exige `Sky.process_mode = 3` (tempo real) e `radiance_size = 2` (256).
- Abaixo do horizonte a cor emenda com o horizonte (senão aparece uma "linha de mar" além do terreno).
- Noite (`night` 0–1): degradê `night_horizon`/`night_zenith`, brilho residual (`afterglow_color`) na faixa do
  horizonte do lado do sol, estrelas numa grade no domo (escondidas pelas nuvens; `star_density`). O disco do sol some
  abaixo do horizonte. Com `night = 0` o céu é o mesmo de antes.

## Anoitecer animado (`outdoor_preset.gd` → `set_dusk(t)`)

- A cena chama `$<Preset>.set_dusk(t)` (0 = preset como está, 1 = noite) em vez de mexer na luz/céu: a luz continua
  só no preset. O preset duplica o Environment e o material do céu no `_ready` (o `.tres` não muda).
- Sol desce no mesmo azimute até `sun_night_pitch` (0,12 rad abaixo do horizonte), avermelha (`sun_set_color`) e apaga
  entre t 0,35–0,62 (sombra desligada quando apagado); lua `Moon` (direcional azulada, sem sombra, energia
  `moon_energy` 0,12) acende na segunda metade; ambiente 0,4 → `ambient_night` 0,12; névoa escurece.
- Exposição automática da câmera compensa a queda de luz: as luzes da cena (janelas, lampiões, holofotes) ganham força
  sozinhas. Na web a radiância do céu é calculada uma vez (reflexos não escurecem); o ambiente escurece pela energia.
- Snapshot anterior (sol fixo, plano único): `shared/presets/anoitecer_roxo/`.

## Ambiente externo (`env_*.tres`)

- Tonemap **AgX** (`tonemap_mode = 4`), glow leve, saturação 1,1–1,15.
- Ambiente vindo do céu (~0,4) + SSAO/SSIL + **SDFGI** (4 cascatas, célula 0,3).
- Névoa de distância + névoa de altura (`fog_height` 12) + **volumetrica** (densidade ~0,0045). Contra o sol, mantenha
  `fog_sun_scatter` (~0,06) e `volumetric_fog_anisotropy` (~0,25) baixos: valores altos lavam a cena de laranja.
- Névoa de vale: FogVolume criado por `outdoor_preset.gd` **só fora do Compatibility** (no `.tscn` dá erro na web).

## Luzes da cena

- Holofotes/pontuais com sombra: `shadow_bias` ~0,12 e `shadow_normal_bias` ~2 (senão anéis de *shadow acne* na web);
  `light_volumetric_fog_energy` dá o facho visível na névoa.
- Janelas acesas: `OmniLight3D` fraca (0,7, alcance 3,2) 1,6 m para fora de cada vidro (posições de `ArchDetail`).
- Lampiões: `OmniLight3D` 1,6 com sombra, chama tremulando no `_process` (soma de senos).

## Iluminação global

- Desktop: **VoxelGI** sobre o castelo/topo (subdiv 256, energia 1,2), calculado em ~20 s e salvo em
  `projetos/draculas_castle/gerado/castelo_gi.res` (por projeto). Recalcular com `-- --bake-gi` sempre que modelo ou relevo mudarem.
  O cache fica fora da exportação web (`exclude_filter`) e não é carregado no Compatibility.
- Lightmaps (LightmapGI) só calculam pelo editor (não há `bake()` por script): não usar.

## Princípios de luz externa (vídeo "Desert Lighting Breakdown", dez/2026)

- **Luz cedo, junto com a forma:** um sol provisório já no blockout mostra onde a sombra esconde (não precisa de
  detalhe) e onde a luz rasante revela (precisa). Complementa a ordem forma → entalhe → material → luz do
  `staged-match`: a luz *final* é a última etapa, mas a luz de leitura entra no começo.
- **Sol de frente (atrás da câmera) mata a cena:** sem sombra não há leitura nem mistério. Sol baixo, lateral ou
  voltado para a câmera; a sombra esconde e organiza. Duna e relevo dão sombras longas: use.
- **No sol só a rotação importa** (sem queda com a distância); sol mais baixo = mais quente. Zonas de luz de
  Ansel Adams: separar realce, meio-tom e sombra.
- **Sombreador fora de quadro:** um bloco invisível à câmera que só projeta sombra quebra áreas grandes e sugere um
  prédio ou muro fora de cena. Entra no preset ou na cena como objeto de sombra, não como luz nova (restrição 2).
- **Preencher sombra pelo ambiente (cor do céu/mundo), não por luz extra;** perspectiva aérea tira contraste com a
  distância (névoa por material/ambiente).

## Câmera

- `shared/camera_outdoor.tres`: exposição automática com faixa estreita (escala 0,11, sensibilidade 100–300; mais larga
  "vira dia") + desfoque de fundo leve. A cinemática ajusta o desfoque conforme a distância.
- `FilmFinish.attach(camera)`: vinheta 0,32, grão 0,035, aberração leve nas bordas (UV limitado à tela, senão aparecem
  linhas coloridas nas bordas). Funciona nos dois renderizadores.
- Anti-serrilhado: MSAA 4x + TAA (`use_taa.web=false`).
