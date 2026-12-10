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

- `G --headless --path . --export-release "Web" build/web/index.html`; servidor: config `agentic-3d-web` de
  `.claude/launch.json` (http://localhost:8060). Recarregue com `?v=N` para furar o cache e veja o console.
- `export_presets.cfg`: `export_filter="all_resources"` (com "scenes", materiais carregados por nome não entram);
  `include_filter="assets/generated/*.bin"`; `exclude_filter` = cache de GI, `shared/presets/*`, texturas 1k
  substituídas pelas 2k e mapas de altura não usados. Tamanho atual ~62 MB.
- Ao editar `export_presets.cfg` pelo PowerShell 5.1, **não** use `Set-Content -Encoding utf8` (grava BOM e o Godot
  passa a dizer "Invalid export preset name"). Use `[IO.File]::WriteAllText` ou ferramentas sem BOM.
- Modelos de exportação instalados em `%APPDATA%\Godot\export_templates\4.7.2.stable`.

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

## Solução de problemas (já vistos)

| Sintoma | Causa / correção |
|---|---|
| Objeto transparente (partículas, vidro alfa) não aparece | O `FilmFinish` copia a tela **antes** da passada transparente e cobre a tela inteira. Dê `render_priority = 127` ao material (o FilmFinish usa 126). Alpha hash não serve: no Compatibility vira opaco |
| Print/GI saem com o modelo antigo | Rode `--import` depois de recompilar o `.glb` |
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
