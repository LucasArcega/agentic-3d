# Agentic 3D

Pipeline 3D guiado por agente: **Sculta** (modelagem por código, `npx -y sculta-3d`) → **Godot 4.7.2** (cena,
materiais, luz, física) → **desktop (Forward+) e web (Compatibility)**. O objetivo é evoluir *esta* pipeline com peças
reutilizáveis em `shared/` e `tools/`, não trocar por ferramentas externas (geração por IA, serviços pagos etc.).

Detalhes e receitas ficam em `docs/`; regras por tipo de arquivo em `.claude/rules/` (carregadas ao tocar nesses arquivos).

## Organização: projetos + peças compartilhadas

- Cada tema é um **projeto** em `projetos/<nome>/` (nome em minúsculas, sem espaço/apóstrofo, ex.:
  `draculas_castle` = "Dracula's Castle"). Lá ficam só as coisas daquele tema:
  ```
  projetos/<nome>/
    LEIAME.md        o que é, como rodar, comandos de regeneração, estado atual
    <cena>.tscn/.gd  cena e script principal
    modelos/         .sculta + .glb
    gerado/          dados gerados para este projeto (relevo, mapa de escoamento, cache de GI)
    sessoes/         histórico: decisões, aprendizados e pendências por sessão (ler a mais recente ao retomar)
  ```
- O que serve a mais de um projeto fica fora: `shared/` (presets, materiais, scripts como `PineBuilder`,
  `TerrainData`, `ArchDetail`), `tools/` (geradores), `assets/` (Poly Haven e `assets/generated/` genérico:
  texturas de vegetação, pedras simplificadas) e `docs/` (conhecimento da pipeline).
- Peça nascida dentro de um projeto que outro projeto precisar: mover para `shared/` em vez de copiar.
- Cena aberta pela web e por padrão: `run/main_scene` em `project.godot`. Projetos hoje: `draculas_castle` (principal), `divine_triad` (só plano por ora),
  `teste_flange` (física com o estúdio), `print_parts` (peças para impressão 3D, sem cena Godot).

## Restrições (não negociáveis)

1. **Dois renderizadores.** Toda mudança visual é validada por print no desktop **e** no modo web
   (`--rendering-method gl_compatibility`). O que só existe no Forward+ (FogVolume, VoxelGI, SDFGI, névoa volumétrica,
   TAA) é criado por script com checagem de renderizador, nunca colocado direto num `.tscn`.
2. **Luz e céu só por presets compartilhados.** Cenas não criam `WorldEnvironment`, `DirectionalLight3D` nem chão:
   instanciam `shared/studio.tscn` (objetos) ou `shared/outdoor_<clima>.tscn` (externas). Clima novo = preset novo.
3. **Superfície pela biblioteca.** No Sculta o material é nomeado pelo tipo de superfície (`mat("pedra")`); no Godot
   `ArchDetail.process(no)` e depois `MaterialLibrary.apply(no)`. Nada de material texturizado avulso dentro da cena.
4. **Assets só CC0 do Poly Haven** via `tools/fetch_polyhaven.py` (registrados em `assets/polyhaven.json`), ou gerados
   por script em `tools/` → `assets/generated/`. Nada de vegetação do Poly Haven (milhões de polígonos).
5. **Coordenadas:** Sculta é Z-up; no Godot, Sculta `(x, y, z)` = Godot `(x, z, -y)`. Frente da construção = Sculta `-y`.
6. **Tudo regenerável por comando.** Texturas geradas, relevo e cache de GI saem de scripts/flags documentados;
   ao mudar modelo ou relevo, recalcule o GI (`-- --bake-gi`) e reexporte a web.
7. **Desempenho:** quadros travados em **24 FPS** no desktop (`application/run/max_fps`; na web o limite fica desligado,
   `max_fps.web=0`, porque o limitador quebra em telas de 165 Hz). A web tem que manter 24+ numa GPU
   **integrada** (o navegador usa a Intel mesmo em notebook com placa dedicada): perfil `WEB` na cena (ver
   `docs/desempenho.md`). Meça antes de aceitar algo pesado (`-- --tris`, `-- --bench`, `window.godotFps`).
8. **Não quebrar o que funciona:** antes de mudar o visual de forma grande, salve o estado em `shared/presets/<nome>/`
   (ex.: `estilizado/`).

9. **Idioma:** código, identificadores e comentários em **inglês**; docs em pt-BR em `docs/` e em inglês em `docs/en/`
   (`README.md` da raiz em inglês, `README.pt-BR.md` em pt-BR: mudou um, mude o outro). Renomear nomes ainda em português (pastas, materiais) só pela fase 2 de
   `docs/en/translation-plan.md`.

## Fluxo de trabalho padrão

1. Modelar/alterar no `.sculta` → `npx -y sculta-3d eval --scene --out <m>.glb <m>.sculta` (sem `ERR`).
2. Instanciar no Godot com `ArchDetail` + `MaterialLibrary`, preset de ambiente e câmera.
3. Validar: skill `validate` (`python tools/validate.py <projeto>`: prints desktop+web com a janela oculta, folha de
   contato, erros; `--full` mede FPS e triângulos). Nunca rodar o Godot com janela pelo terminal.
4. Geometria, relevo ou textura gerada mudou: skill `regenerate` (eval → import 2× → GI/AO → validar → web).
5. Revisão sem viés: agente `visual-reviewer` com os prints. No fim: skill `session-wrapup` (nota de sessão e
   aprendizados em `docs/`, `.claude/rules/` e `docs/en/`).

Skills em `.claude/skills/`, agentes em `.claude/agents/`; eles apontam para `docs/` em vez de copiar o conhecimento.
Outras skills: `sculta-part`, `new-project`, `debug-render`, `web-check`, `add-material`, `polyhaven-asset`,
`new-climate-preset`, `snapshot` (antes de mudança grande), `record-video`, `translation-phase2`, `image-to-plan`
(imagem → câmera e régua → `modelos/<peca>.plano.md` + `.plano.json` conferido por `tools/plan_check.py`, até 5 loops
de verificação, sub-planos por modelo), `plan-to-model` (orquestrada no Opus: plano → clima, materiais, um
`sculta-modeler` por sub-plano com aceite pelas caixas do JSON, cena com a câmera do plano, validação contra a
referência), `print-part` (peça para impressão 3D na Bambu A1, PLA/PETG: medidas do usuário → `<peca>.spec.json` →
`.sculta` em mm → `tools/print_check.py` até 0 erros → `.3mf`; cupom de ajuste para calibrar). Agentes:
`sculta-modeler` (vaivém de compilar o `.sculta`), `performance-meter` (medir e cortar), `reference-scout`
(referência real → proporções e menu), `plan-verifier` (imagem × plano, aponta o que falta).

**Modelo por tarefa** (campo `model:` dos agentes; `model` na chamada para exceções): a sessão (Opus) planeja, decide
e escreve o que é criativo; **Sonnet** para revisão visual, pesquisa, vaivém do Sculta, medir e cortar desempenho e
loops focados do `plan-verifier`; **Opus** para o 1º loop do `plan-verifier` e modelagem orgânica (estátua, rosto,
mãos, animal); **Haiku** só para trabalho sem visão fina: cadeia de comandos (`regenerate`), medição pura
(`performance-meter` sem propor corte), buscas no código (`Explore`). Nunca Haiku para ler imagens.

## Índice

| Assunto | Onde |
|---|---|
| Instalação das dependências (máquina nova; `python tools/check_setup.py`) | `docs/instalacao.md`, `docs/en/installation.md` |
| Visão geral, arquivos e ferramentas | `docs/pipeline.md` |
| Modelagem no Sculta: linguagem, armadilhas, receitas de arquitetura | `docs/sculta.md` |
| Biblioteca de materiais e shaders | `docs/materiais.md` |
| Presets de ambiente, céu, sol, névoa, GI, câmera | `docs/ambiente-e-luz.md` |
| Cenário externo: relevo, floresta, vegetação, detalhes de vida, cinemática | `docs/cenario-externo.md` |
| Prints, flags, exportação web, solução de problemas | `docs/validacao-e-exportacao.md` |
| Desempenho: 24 FPS, perfil web, medição, o que pesa | `docs/desempenho.md` |
| Impressão 3D: folgas, compensação, perfil da A1, verificador de medidas | `docs/impressao-3d.md` |
| Docs em inglês e plano de tradução (fase 2: renomeações) | `docs/en/`, `docs/en/translation-plan.md` |
| Histórico de cada projeto: decisões, aprendizados, pendências | `projetos/<nome>/sessoes/` |

Executável: `%LOCALAPPDATA%\Microsoft\WinGet\Packages\GodotEngine.GodotEngine_Microsoft.Winget.Source_8wekyb3d8bbwe\Godot_v4.7.2-stable_win64_console.exe`
(`..._win64.exe` sem console para abrir a janela). Cena principal (desktop e web): `projetos/draculas_castle/castelo.tscn`.
