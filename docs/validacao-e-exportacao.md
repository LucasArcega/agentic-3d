# Validação e exportação

`G` = `%LOCALAPPDATA%\Microsoft\WinGet\Packages\GodotEngine.GodotEngine_Microsoft.Winget.Source_8wekyb3d8bbwe\Godot_v4.7.2-stable_win64_console.exe`

## Validação em um comando

`python tools/validate.py <projeto> [--full] [--bake] [--export] [--only=desktop|web] [--shots=a,b] [--skip-import]
[--args="--no=a,b"] [--tag=nome]`

- Lê `projetos/<projeto>/validate.json` (cena, enquadramentos, orçamento) e faz: `--import` → prints de cada
  enquadramento no desktop **e** na web (dois Godot em paralelo) → folha de contato → varredura de erros de script e
  shader. `--full` soma `--bench` no desktop (1920×1080, FPS mínimo do orçamento) e `--tris` na web (teto de
  triângulos); `--bake` recalcula GI/oclusão antes; `--export` exporta a web no fim.
- Saída em `build/validate/<projeto>/`: um PNG por enquadramento e renderizador, `contact.png` (linhas =
  enquadramentos, colunas = desktop | web) e `report.md`. Código de saída 1 se houver erro ou orçamento estourado.
- Tempos no castelo: só prints ~2 min; `--full` ~3,5 min; `--export` +1 min.
- As janelas do Godot abrem **ocultas** (Windows: `STARTUPINFO` com `SW_HIDE` + `CREATE_NO_WINDOW`): a janela oculta
  continua renderizando, o print e o FPS saem iguais e nada aparece na tela. `--show` mostra as janelas.
  O `..._console.exe` é só um lançador e o processo filho ignora o `SW_HIDE` (a janela aparecia mesmo assim): ao
  ocultar, `validate.py` (`gui_exe()`) e `gravar_video.ps1` chamam o `..._win64.exe` direto; a saída continua no pipe.
  Não funcionam: `--headless` (não renderiza), `--window-minimized`/`--position` (o Godot ignora) e minimizar por
  código (janela minimizada para de desenhar e o print trava).
- `ignore_errors` no json lista erros conhecidos e inofensivos (ex.: `leaked` de textura ao fechar no Compatibility).
- `--args` acrescenta argumentos da cena a todos os prints, bench e tris (ex.: `--args="--no=sdfgi,trees"` para isolar
  um custo); `--tag=antes` grava em `build/validate/<projeto>/antes/` para comparar antes × depois.
- Cena com sorteio (ex.: flanges) deve fixar a semente quando houver `--shot` para os prints serem comparáveis.
- Enquadramento com `"resolution": "LxA"` abre a janela nesse tamanho; com `"ref": "projetos/<p>/modelos/x.ref.png"`
  grava `<enquadramento>_<renderizador>_vs_ref.png` (referência | render | mistura 50%) para o agente
  `visual-reviewer` no modo `referência`. O shot com a câmera da imagem sai pronto de `tools/plan_check.py` (skill
  `image-to-plan`).
- Todo print do desktop ganha métricas de imagem no `report.md` (tabela "Image (desktop)", CIELAB): `black_pct`
  (% com L* < 3, preto esmagado), `clip_pct` (% estourado), `cast` (dominante de cor dos meios-tons) e `chroma_mid`
  (saturação média dos meios-tons). Com `"realism_level": 4` no json o projeto é **só desktop** (sem prints, `--tris`
  nem `--export` da web) e as métricas viram orçamento (`black_pct` ≤ 5, `clip_pct` ≤ 1, `cast` ≤ 15,
  `chroma_mid` ≤ 30; sobrescrever em `"image_budget"`). Regras em `.claude/rules/realismo-nivel-4.md`.

## Prints

| Comando | Para quê |
|---|---|
| `G --path . -- --shot=saida.png --shot-delay=6` | Desktop (6 s: exposição automática e SDFGI estabilizam) |
| `G --path . --rendering-method gl_compatibility -- --shot=saida.png --shot-delay=4` | Como na web |
| `... -- --cam=yaw,pitch,dist[,fx,fy,fz]` | Enquadramento fixo (foco relativo ao topo do morro); desliga a cinemática |
| `... -- --fov=38` | Campo de visão vertical da câmera (padrão 45); usado no shot de referência |
| `... -- --cine-t=29` | Congela a cinemática no segundo 29 do ciclo de 60 s (22 portão, 34 sol nas ameias, 40–46 horizonte, 44–60 anoitecer) |
| `... -- --bake-gi` | Recalcula e salva o VoxelGI (~20 s) |
| `G --headless --path . --import` (2×) | Importar assets novos antes de printar |
| `... -- --tris` / `-- --bench=6` | Triângulos por objeto / FPS e tempo de GPU (ver `docs/desempenho.md`) |

Para não abrir janela na frente do usuário, rode prints, `--bench` e `--tris` pelo `tools/validate.py` (ou por Python
com a função `hidden_window()` de lá), não direto pelo terminal.

Enquadramentos úteis: paredes `0.5,0.05,24,2,6,5`; janelas de perto `0.35,0.02,6,1,6.5,5`; portão `0.35,0.05,12,13,2,6`;
telhados `-0.3,0.25,32,-3,16,0`; bandeira `-0.3,0.15,14,-4,27,1`; floresta `-0.6,0.02,30,-20,-8,30`.
Valide sempre de longe **e** de perto. No modo print a entrada é ignorada (a câmera não se mexe).

## Web

- `python tools/validate.py <p> --export`; confirme nível < 4, cena inicial e artifacts.web no result.json atual antes de servir. Servidor: config `agentic-3d-web` de
  `.claude/launch.json` (http://localhost:8060). Recarregue com `?v=N` para furar o cache e veja o console.
- `export_presets.cfg`: `export_filter="all_resources"` (com "scenes", materiais carregados por nome não entram);
  `include_filter="assets/generated/*.bin"`; `exclude_filter` = cache de GI, `shared/presets/*`, texturas 1k
  substituídas pelas 2k e mapas de altura não usados. Tamanho atual ~62 MB.
- Ao editar `export_presets.cfg` pelo PowerShell 5.1, **não** use `Set-Content -Encoding utf8` (grava BOM e o Godot
  passa a dizer "Invalid export preset name"). Use `[IO.File]::WriteAllText` ou ferramentas sem BOM.
- Verifique os modelos web compatíveis em `%APPDATA%\Godot\export_templates\4.7.2.stable`.

## Abrir a versão desktop

Feche a janela "Agentic 3D (DEBUG)" anterior e rode `..._win64.exe --path "<projeto>"` (sem console).
Abertura ~8 s (relevo, vegetação e ondulação do castelo são gerados ao abrir; GI vem do cache).

## Vídeo MP4

`powershell -ExecutionPolicy Bypass -File tools/gravar_video.ps1 [-Cena ...] [-Segundos 60] [-Fps 24] [-Largura 1920]
[-Altura 1080] [-Saida build/video/castelo.mp4] [-ManterAvi] [-Show]`

- A janela do Godot fica oculta (`Start-Process -WindowStyle Hidden`; continua renderizando); `-Show` mostra.
  No fim o script confere com `ffprobe` a duração (±1 s) e a faixa de áudio e avisa se algo faltar.
- Movie Maker do Godot (`--write-movie x.avi --fixed-fps 24 --quit-after N`): tempo fixo por quadro, então o vídeo sai
  liso mesmo a ~11% do tempo real (60 s de castelo no Forward+ ≈ 9 min). Grava o áudio da cena (a trilha) junto.
- `--resolution` é ignorado pelo Movie Maker (grava o viewport do projeto, 1280×720): o script cria um `override.cfg`
  temporário com `viewport_width/height` e `stretch/mode="viewport"` e o apaga no fim.
- Qualidade do MJPEG intermediário: `editor/movie_writer/mjpeg_quality=0.95` no `project.godot`.
- ffmpeg em `C:\ffmpeg` (no PATH do usuário): H.264 CRF 18 `-preset slow` + AAC 192k, `+faststart`.

## Nível 4, modo `match` (igual à referência)
Com `"realism_mode": "match"` no `validate.json`, o shot com `"ref"` e `"match": "projetos/<p>/modelos/<peca>.regions.json"`
é aceito por número (regra em `.claude/rules/realismo-nivel-4.md`, "Dois modos"). O arquivo de regiões é desenhado uma
vez sobre a referência (pixels dela; uma grade ajuda a ler as coordenadas):

| Chave | O que mede |
|---|---|
| `figures: {"nome": [x0, y0, x1, y1]}` | Caixa onde a figura fica contra o céu: silhueta = pixels que não são céu (b* ≥ −8), IoU render × referência (meta `iou_min`, padrão 0,8) |
| `regions: {"nome": [[x0, y0, x1, y1], ...]}` | Cor média CIELAB em cada região, ΔE76 entre render e referência (meta `de_max`, padrão 10) |
| (automático) | Estrutura: SSIM do L* em 256 px de largura. **Só relatório**; vira meta apenas se `targets` trouxer `ssim_min` (prancha de modelo em clay). No quadro inteiro não é alvo: textura aleatória e referência pintada têm teto baixo |
| (automático) | Linhas: F1 do mapa Canny render × referência, imagem inteira (`tools/canny_lines.py`; meta opcional `lines_f1_min`) |
| `items: {"nome": [x0, y0, x1, y1]}` | Uma caixa por peça, para trabalhar **um item por vez**: F1 de linhas, cobertura, precisão, melhor deslocamento, SSIM e razão de detalhe (só relatório) |
| `items_by_shot: {"<shot>": {"nome": [x0, y0, x1, y1]}}` | Caixas que mudam de lugar entre as vistas de uma prancha giratória (braço erguido, pilar dorsal): somam-se a `items` (ou trocam a de mesmo nome) só naquele shot |

Com `"ref"` no shot, além do `<shot>_<r>_vs_ref.png` (referência | render | blend 50%), sai `<shot>_<r>_dual.png`: cinza da referência no vermelho e do render no verde+azul, cada um em contraste total; **ciano = só na referência, vermelho = só no render**. É nele que se confere membro por membro em `--clay` (no blend o render claro some no fundo claro). Quando um item cai depois de uma peça ficar mais parecida, compare as corridas da máscara por faixa de altura (referência × render antes × depois): a queda pode ser o erro de uma peça vizinha que a peça antiga escondia (Hórus: a peruca reta fazia papel de ombro alto).

**Ordem de trabalho** (`.claude/rules/staged-match.md`, skill `item-match`): blockout (`tools/plan_blockout.py`, antes
de modelar) → forma primária e secundária em clay (`--args="--clay" --tag=clay`: `MaterialLibrary.clay` zera o detalhe
de textura de toda superfície) → entalhe (`tools/relief_panel.py`) → material e cor → luz. Um item por vez; o número
da etapa decide. Com `items`, o `validate.py` grava `<shot>_pairs/<item>_pair.png` (referência | render | linhas, grade
A1–C3): é o que o `visual-reviewer` recebe no modo `comparador`, um por chamada.

F1 de linhas em clay: com o limiar global do Canny, o contorno da figura contra fundo claro domina e a forma interna
pouco sombreada não vira linha no render (coluna do render só com contorno = número cego para a etapa 2). Em prancha
de vistas (fundo liso) use `"lines": "inner"` no match spec (`python tools/canny_lines.py compare ... --inner`):
contorno fora, limiar por caixa de item só com bordas dentro da figura; itens que não mudaram ficam com o número
idêntico entre rodadas. Com `"silhouette": "background"` a tabela Items ganha `silhouette IoU` por item (massa),
separado do F1 (vinco e borda). F1 medido sem `--clay` numa peça com a cor da prancha projetada (`--paint`) mede o
alinhamento da projeção, não a forma: não compare com rodadas em clay. `tools/sheet_views.py` repassa `items` e `lines` do `<peca>.sheet.json` para o match spec.

Hook de rodada: `.claude/settings.json` (PostToolUse em Bash) devolve, a cada `tools/validate.py`, o lembrete de
registrar a rodada na nota de sessão e consolidar o aprendizado antes da próxima mudança.

Saída: tabela "Match (reference)" no `report.md` e `<shot>_match.png` (vermelho = só na referência, verde = só no
render, amarelo = os dois; caixas de cor em azul). No modo `photo` a tabela sai só como informação.

**Linhas (Canny) por item:** o SSIM não enxerga entalhe (textura aleatória pesa tanto quanto um ankh esculpido).
`tools/canny_lines.py` faz o mapa de linhas do Canny (o mesmo esqueleto que o ControlNet-Canny usa, aqui só para
medir) na referência e no render, com limiar automático por imagem (densidade fixa de bordas fortes, então o render
com menos contraste ainda é comparável) e tolerância de 3 px:
- **cobertura** = linhas da referência que o render tem (baixa = falta entalhe, junta, degrau);
- **precisão** = linhas do render que a referência tem (baixa = sobra, como riscos da textura);
- **melhor deslocamento** `(dx, dy) -> F1`: quanto mover o conteúdo do render na caixa (+x direita, +y baixo) e o F1
  que daria. Ganho grande com deslocamento pequeno = posicionar/escalar a peça primeiro; pouco ganho = faltam as
  linhas em si (entalhe). Só vale quando a forma já está certa: lida numa forma errada a sugestão troca de sinal entre
  rodadas (estela do `divine_triad`: −4 px → +11 px até acertar largura e giro; depois convergiu em 2 rodadas).
Saídas: `<shot>_lines/lines_full.png` (sobreposição: vermelho = só na referência, verde = só no render, amarelo = os
dois), `<shot>_lines/lines_items.png` (por item: linhas da referência | do render | sobreposição) e
`<shot>_items.png` (recortes de foto lado a lado). Os itens são recortes do mapa da imagem inteira: com limiar
calculado no recorte, a borda forte da própria peça sobe o limiar e apaga o entalhe.

Uso avulso (qualquer imagem, inclusive para ver o Canny da referência antes de modelar):
```
python tools/canny_lines.py edges <imagem> [--out linhas.png] [--sigma 1.6] [--density 0.12]
python tools/canny_lines.py compare <ref> <render> --boxes <peca>.regions.json --out-dir <pasta>
```
`sigma` define a menor linha mantida (grão de textura abaixo dele some); `density` a fração de bordas fortes.

**Mapas clássicos de estrutura** (`tools/control_maps.py`, também dentro do `validate.py`, pasta `<shot>_maps/`): os
preprocessadores do ControlNet que não usam rede neural, para medir.
| Mapa | O que diz | Saída |
|---|---|---|
| Segmentos retos (tipo MLSD) | Arestas retas H/V/oblíquas: degraus, fiadas, quinas, juntas. F1 por item (mesma classe a ≤ 5 px) e contagem de segmentos | `segments_ref.png`, `segments_render.png`, `segments_overlay.png` |
| Linhas paralelas | Quantas linhas horizontais empilhadas (degraus, fiadas) e verticais lado a lado (pregas, colunas de glifos) por item, referência × render. Pedestal: 43 × 23 verticais = colunas de glifos faltando | tabela |
| Grade de cor | ΔE por célula de 48 px, com o eixo que mais erra (`L+8` = render mais claro, `b-13` = menos amarelo, `a+6` = mais vermelho); dispensa caixas de cor desenhadas à mão | `color_grid_de.png`, `color_grid.png` |
| SSIM por escala | 64/128/256/512 px: baixo só no fino = falta detalhe; baixo no grosso = massa, valor ou posição | tabela |
Contagem por picos e não por período: em perspectiva os degraus mudam de espaçamento e a autocorrelação não acha
período estável. Avulso: `python tools/control_maps.py mlsd|color <imagem>` e
`compare <ref> <render> --boxes <peca>.regions.json --out-dir <pasta>`. Estimadores neurais (pose, profundidade,
normal, segmentação) ficaram de fora por decisão do usuário (2026-12-11).

**Proporção da janela:** o render tem que sair na proporção da referência. Janela mais alta que a tela é cortada
(1448×1086 saía 1448×1061 numa tela de 1080 p): o campo vertical cobre menos pixels e tudo desliza na horizontal
(2,3%), e os ajustes de posição feitos assim ficam errados. Use uma resolução menor com a mesma proporção
(`"resolution": "1344x1008"`); o `validate.py` acusa erro quando a proporção difere.

### Prancha de modelo (turnaround, várias vistas)
**Padrão: uma imagem por vista, em alta resolução** (`projetos/divine_triad/360/<figura>/`, 2160×3840):
`python tools/views_to_refs.py projetos/<p>/modelos/<peca>.views.json` escreve `<peca>.<vista>.ref.png` (40 px/m,
validação) e `<peca>.<vista>.hi.png` (160 px/m, cor e entrada de IA; fora do git). Prancha única de baixa resolução
(abaixo) dá ~40 px/m e vistas que derivam entre si: use só quando não houver vistas separadas.

Uma imagem com frente/lado/costas da mesma peça (`projetos/divine_triad/360/`): `tools/sheet_views.py <peca>.sheet.json`
recorta cada vista (`views`: faixa x em px), retifica a escala x por par de vistas (`calib_rows`, `pairs`: a prancha de
IA deriva 5–10% entre vistas; mede-se a largura do pedestal) e escreve `<peca>.<vista>.ref.png` + `<peca>.match.json`
(`"silhouette": "background"`: figura = pixels a mais de `bg_tol` da cor da borda; `bands` em metros viram linhas de
cor; `ssim_width`; `lowpass_px`). O projeto ganha um `validate.<peca>.json` (`--config=`), cena com a peça girando
(`--turn=graus`, câmera fixa) e o preset `shared/studio_sheet.tscn`.
- **Forma antes de textura:** cena com `--clay` (só a cor média) e `lowpass_px` (σ em px da referência, igual nas
  duas imagens antes do SSIM; 1,5 px ≈ 4 cm a 40 px/m). Textura é fase posterior.
- **Câmera:** `--tele=<altura em m>[,fov]`, não `--ortho` (o ortográfico perde sombra e SSAO). Peça funda modelada em
  medidas ortogonais (prancha lida como vista reta): inclinação 0 em `--cam` e `--tele=<altura>,1` ou `,1.5`; confira se a base cai na linha z = 0 da referência. Com fov 5° e inclinação 0,06 a base do pedestal do Osíris (3 m à
  frente do eixo) caía 0,37 m: IoU de frente 0,94 → 0,97 e F1 da cornija 0,52 → 0,90 só com a câmera. Resolução na proporção do
  recorte e com altura ≤ tela (400×880 para recorte 300×660).
- **Antes de perseguir o SSIM:** medir o teto (referência × ela mesma com mediana 9 px: 0,83–0,86 no Hórus) e decompor
  (luminância, contraste, estrutura). Estrutura baixa em toda a altura = falta forma; luz mais dura não ajuda.
- Apoio: `tools/match_color.py <dir> <shots> <prefixo ref> --rows=y0:y1` (fator de tint por razão linear; amortecer
  com expoente 0,5 neste shader) e `tools/sheet_rows.py` (largura da silhueta por linha, em metros).

## Solução de problemas (já vistos)

| Sintoma | Causa / correção |
|---|---|
| Peça vinda do Blender sai branca na cena | glb exportado com `export_materials="PLACEHOLDER"` perde o nome do material e a `MaterialLibrary` não aplica; exportar com o padrão |
| Entalhe, cinto e relevo somem na vista de prancha; na perspectiva aparecem | Câmera ortográfica do Godot não desenha sombra projetada nem SSAO; usar `--tele=<altura>` (fov 5° a ~190 m, quase ortográfica) |
| Sombra de detalhe raso (< ~20 cm) não aparece | `shadow_normal_bias` alto (2) empurra a sombra para fora; em prancha usar bias 0,03, normal bias 0,4, `directional_shadow_mode = 0` |
| SSIM baixo e parado com o modelo melhorando | Textura da referência (poros) pesando: render `--clay` + `lowpass_px` igual nas duas; se continuar, medir o teto (referência × ela mesma com mediana) antes de mexer em luz |
| Objeto transparente (partículas, vidro alfa) não aparece | O `FilmFinish` copia a tela **antes** da passada transparente e cobre a tela inteira. Dê `render_priority = 127` ao material (o FilmFinish usa 126). Alpha hash não serve: no Compatibility vira opaco |
| Altura ou máscara guardada no UV sai invertida (tapete 3 a 4× escuro) | O exportador glTF do Blender troca V por 1 − V em **todos** os UVs, inclusive o UV2: grave `1 - v` no gerador, não corrija de novo no shader |
| Malha gerada por numpy no Blender aparece virada do avesso | Ordem dos vértices da face: conferir a normal contra o centro da peça antes de exportar (`outward()` em `tools/blender_soft_goods.py`) |
| Franjas coloridas em textura de linhas finas (cotelê) | Aberração cromática do `FilmFinish`: `aberration` 0 na cena |
| Print/GI saem com o modelo antigo | Rode `--import` depois de recompilar o `.glb` (`--skip-import` do `validate.py` não reimporta) |
| Peça solta some ou sai "enterrada" na duna | Altura calculada pelo terreno, sem o monte de areia gerado por cima: somar a altura do monte (`rocks_gen.py`, `drift()`) |
| Manchas laranja tipo ferrugem na pedra das estátuas | Cavidades do relevo iluminadas pelo rebote laranja da areia (GI); recortar o print antes de mexer. Rachadura/lasca escurecem para tom neutro (`shade_neutral`) |
| Revisor muda o veredito com a cena igual | Um revisor oscila ~2 itens: portão com 3 em paralelo e maioria por item (`.claude/rules/realismo-nivel-4.md`) |
| `shader type fog not supported` na web | FogVolume num `.tscn`; criar por script fora do Compatibility |
| Anéis/moiré nas paredes na web | *Shadow acne*: `shadow_bias` 0,12, `shadow_normal_bias` 2 |
| Texturas cintilando de longe | Sem mipmaps: `[importer_defaults]` + reimportar |
| Avisos de UID antigos na web | Apagar `.godot/`, reimportar e reexportar |
| Aviso de TAA na web | `use_taa.web=false` |
| Cena "vira dia" | Faixa de exposição automática larga demais |
| Câmera mexe durante o print | `set_disable_input(true)` no autoload de print (já feito) |
| `Cannot infer the type of "x"` | `lerp`/`clamp` com `:=`; use `lerpf`/`clampf` |
| Hera/folhagem preta à noite | Textura escura: clarear cor por instância (desktop 2,6×, web 1×) |
| Linhas coloridas nas bordas da tela | Aberração amostrando fora da tela: limitar UV |
| Cena alaranjada/lavada contra o sol | `fog_sun_scatter` e anisotropia volumétrica altos |
| Janela com interior chapado | Cômodo fundo demais/escuro: cômodo raso (2,4 m) e `lamp_energy` alto |
| Abertura de 30 s | VoxelGI calculado toda vez: usar o cache |
| Web lenta com placa boa | O navegador usa a GPU integrada; perfil WEB (`docs/desempenho.md`) |
| `scaling_3d_scale` sem efeito na web | Não funciona no Compatibility: `content_scale_mode = VIEWPORT` + tamanho reduzido |
