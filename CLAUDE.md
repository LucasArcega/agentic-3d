# Agentic 3D

Pipeline 3D guiado por agente: **Sculta** (modelagem por código, `npx -y sculta-3d`) → **Godot 4.7.2** (cena,
materiais, luz, física) → **desktop (Forward+) e web (Compatibility)**. O objetivo é evoluir *esta* pipeline com peças
reutilizáveis em `shared/` e `tools/`. Evite serviço em nuvem e pago; baixar o que for gratuito e resolver o problema é
permitido e deve ser sugerido, mesmo sem licença livre (uso não comercial; restrição 4).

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
- Cena aberta pela web e por padrão: `run/main_scene` em `project.godot`. Projetos hoje: `draculas_castle` (principal), `divine_triad` (templo egípcio no deserto a partir de imagem, nível 4),
  `modular_sofa` (sofá em estúdio a partir de foto, nível 4),
  `fractal_core` (capa de disco abstrata como espaço explorável, nível 4),
  `teste_flange` (física com o estúdio), `print_parts` (peças para impressão 3D, sem cena Godot).

## Restrições (não negociáveis)

1. **Dois renderizadores.** Toda mudança visual é validada por print no desktop **e** no modo web
   (`--rendering-method gl_compatibility`). O que só existe no Forward+ (FogVolume, VoxelGI, SDFGI, névoa volumétrica,
   TAA) é criado por script com checagem de renderizador, nunca colocado direto num `.tscn`. **Exceção: nível de
   realismo 4** (`"realism_level": 4` no `validate.json`) é **só desktop**: sem web, regras em
   `.claude/rules/realismo-nivel-4.md`, cor e exposição medidas pelo orçamento de imagem do `validate.py`.
2. **Luz e céu só por presets compartilhados.** Cenas não criam `WorldEnvironment`, `DirectionalLight3D` nem chão:
   instanciam `shared/studio.tscn` (objetos) ou `shared/outdoor_<clima>.tscn` (externas). Clima novo = preset novo.
3. **Superfície pela biblioteca.** No Sculta o material é nomeado pelo tipo de superfície (`mat("pedra")`); no Godot
   `ArchDetail.process(no)` e depois `MaterialLibrary.apply(no)`. Nada de material texturizado avulso dentro da cena.
4. **Assets: evite serviço em nuvem e pago; baixar é permitido quando resolve.** Evitar não é proibir: se baixar algo
   resolve (pacote de assets, textura, malha pronta, addon ou ferramenta que roda local), baixe ou sugira. Ordem de
   preferência: gerado por script em `tools/` → CC0 do Poly Haven via `tools/fetch_polyhaven.py` (registrado em
   `assets/polyhaven.json`) → outro download gratuito, de licença livre (CC0, CC-BY com crédito, domínio público) ou não (uso não
   comercial, uso pessoal, download grátis do Sketchfab/acervos): o projeto não é comercial. O repositório é
   **público**: arquivo cuja licença não deixa redistribuir fica em `assets/external/` (fora do git) e só o
   `ORIGEM.md` dele é versionado, com o link para baixar de novo. Serviço em nuvem (IA online, enviar imagem para fora) e pago (crédito, assinatura) ficam por último: só
   quando forem claramente a melhor saída, sugeridos ao usuário, que decide. Nada de vegetação do Poly Haven
   (milhões de polígonos). Corpo humano base do **MakeHuman/MPFB** (malha exportada é CC0; o código do plugin é AGPL e
   não entra no repositório) é gerado por script no Blender. Coisa baixada ou gerada por serviço entra em
   `projetos/<p>/modelos/`, `gerado/` ou `assets/` com um `ORIGEM.md` ao lado (fonte ou serviço, link, licença,
   entrada usada, data) e passa pela pipeline como qualquer peça (`MaterialLibrary`, orçamento de triângulos,
   validação). É a exceção à restrição 6: o arquivo baixado é a fonte, o `ORIGEM.md` diz como refazer.
5. **Coordenadas:** Sculta é Z-up; no Godot, Sculta `(x, y, z)` = Godot `(x, z, -y)`. Frente da construção = Sculta `-y`.
6. **Tudo regenerável por comando.** Texturas geradas, relevo e cache de GI saem de scripts/flags documentados;
   ao mudar modelo ou relevo, recalcule GI nas cenas compatíveis via validate.py --bake e reexporte a web somente para a cena inicial elegível.
7. **Desempenho:** quadros travados em **24 FPS** no desktop (`application/run/max_fps`; na web o limite fica desligado,
   `max_fps.web=0`, porque o limitador quebra em telas de 165 Hz). A web (projetos de nível < 4) tem que manter 24+ numa GPU
   **integrada** (o navegador usa a Intel mesmo em notebook com placa dedicada): perfil `WEB` na cena (ver
   `docs/desempenho.md`). Meça antes de aceitar algo pesado (`-- --tris`, `-- --bench`, `window.godotFps`).
   **Peça isolada não tem meta de FPS:** desempenho só conta na cena que reúne as peças.
8. **Não quebrar o que funciona:** antes de mudar o visual de forma grande, salve o estado em `shared/presets/<nome>/`
   (ex.: `estilizado/`).

9. **Idioma:** código, identificadores e comentários em **inglês**; docs em pt-BR em `docs/` e em inglês em `docs/en/`
   (`README.md` da raiz em inglês, `README.pt-BR.md` em pt-BR: mudou um, mude o outro). Renomear nomes ainda em português (pastas, materiais) só pela fase 2 de
   `docs/en/translation-plan.md`.

## Fluxo de trabalho padrão

1. Escolher a técnica por `blender-director`. Para Sculta, modelar/alterar no `.sculta` → `npx -y sculta-3d eval --scene --out <m>.glb <m>.sculta` (sem `ERR`).
2. Instanciar no Godot com `ArchDetail` + `MaterialLibrary`, preset de ambiente e câmera.
3. Validar: skill `validate` (`python tools/validate.py <projeto>`: prints por perfil com a janela oculta, folha de
   contato, erros; `--full` mede FPS e triângulos). Nunca rodar o Godot com janela pelo terminal.
4. Geometria, relevo ou textura gerada mudou: `asset-build` por manifesto via `regenerate` (import 2× → GI/AO aplicável → validar). Web só para cena elegível.
5. Cena a partir de imagem: etapas em ordem fixa com portão numérico (blockout → forma em `--clay` → entalhe →
   material → luz), peça-herói primeiro, um item por vez (`.claude/rules/staged-match.md`, skill `item-match`).
6. Revisão sem viés: agente `visual-reviewer` com os prints. Cada rodada de `validate.py` fecha com a linha na nota de
   sessão e o aprendizado em regra/skill/docs (hook em `.claude/settings.json` lembra). No fim: skill `session-wrapup` (nota de sessão e
   aprendizados em `docs/`, `.claude/rules/` e `docs/en/`).

Fluxos compartilhados em `docs/workflows.md`. Use `blender-director` para rotas, `anatomy-match` para figuras, `asset-build` para dependências e `skill-audit` para sincronizar os adaptadores de outros agentes. O conteúdo externo fica em UPSTREAM.md ao lado da skill.

Skills em `.claude/skills/`, agentes em `.claude/agents/`; eles apontam para `docs/` em vez de copiar o conhecimento.
Outras skills: `sculta-part`, `new-project`, `debug-render`, `web-check`, `add-material`, `polyhaven-asset`,
`new-climate-preset`, `snapshot` (antes de mudança grande), `realism-audit` (prints + crítica → cada lacuna de
realismo ligada à alavanca que a resolve, inclusive se precisa de etapa Blender), `record-video`, `translation-phase2`, `image-to-plan`
(imagem → câmera e régua → `modelos/<peca>.plano.md` + `.plano.json` conferido por `tools/plan_check.py`, portão de
blockout `tools/plan_blockout.py`, até 5 loops de verificação, sub-planos por modelo), `plan-to-model` (orquestrada no
Opus: plano → clima, materiais, técnica por sub-plano na forma primária, cena com a câmera do plano,
portão em `--clay`, peça-herói), `item-match` (um item contra a referência por etapas: forma → entalhe por
`tools/relief_panel.py` → material → luz, revisor no modo `comparador` por recorte, proporção de figura por
`tools/figure_rows.py`, para no platô), `print-part` (peça para impressão 3D na Bambu A1, PLA/PETG: medidas do usuário → `<peca>.spec.json` →
`.sculta` em mm → `tools/print_check.py` até 0 erros → `.3mf`; cupom de ajuste para calibrar). **Skills de terceiros
(MIT, figura e Blender, ver `docs/anatomia.md`):** `scenario-blender-sculpting` (pincéis por numpy sem janela: músculo
e planos como geometria), `blender-sculpting`/`blender-core` (`sculpt_ops`, marcos do corpo e do rosto),
`blender-character-rigging`, `blender-retopology-uv`, `blender-texture-baking`, `blender-asset-qa`,
`blender-interchange-qa`, `character-artist`/`sculpting` (checklist, Blender com janela). Agentes:
`sculta-modeler` (vaivém de compilar o `.sculta`), `performance-meter` (medir e cortar), `reference-scout`
(referência real → proporções e menu), `plan-verifier` (imagem × plano, aponta o que falta).

**Modelo por tarefa** (campo `model:` dos agentes; `model` na chamada para exceções): a sessão (Opus) planeja, decide
e escreve o que é criativo; **Sonnet** para pesquisa, vaivém do Sculta, medir e cortar desempenho e
loops focados do `plan-verifier`; **Opus** para revisão visual (`visual-reviewer`: o Sonnet oscilava de veredito e não via defeito fino), o 1º loop do `plan-verifier` e modelagem orgânica (estátua, rosto,
mãos, animal); **Haiku** só para trabalho sem visão fina: cadeia de comandos (`regenerate`), medição pura
(`performance-meter` sem propor corte), buscas no código (`Explore`). Nunca Haiku para ler imagens.

## Índice

| Assunto | Onde |
|---|---|
| Instalação das dependências (máquina nova; `python tools/check_setup.py`) | `docs/instalacao.md`, `docs/en/installation.md` |
| Visão geral, arquivos e ferramentas | `docs/pipeline.md` |
| Modelagem no Sculta: linguagem, armadilhas, princípios de modelagem a partir de vistas, receitas de arquitetura | `docs/sculta.md` |
| Biblioteca de materiais e shaders | `docs/materiais.md` |
| Presets de ambiente, céu, sol, névoa, GI, câmera | `docs/ambiente-e-luz.md` |
| Cenário externo: relevo, floresta, vegetação, detalhes de vida, cinemática | `docs/cenario-externo.md` |
| Prints, flags, exportação web, solução de problemas | `docs/validacao-e-exportacao.md` |
| Desempenho: 24 FPS, perfil web, medição, o que pesa | `docs/desempenho.md` |
| Impressão 3D: folgas, compensação, perfil da A1, verificador de medidas | `docs/impressao-3d.md` |
| Anatomia de figuras: cânone egípcio, marcos humanos, skills de escultura, fontes (livros, vídeos, escaneamentos) | `docs/anatomia.md`, `docs/en/anatomy.md` |
| Outros agentes (OpenCode, Codex, Gemini): entrada e como adaptar as skills | `AGENTS.md`, `docs/agentes.md`, `docs/en/agents.md` |
| Docs em inglês e plano de tradução (fase 2: renomeações) | `docs/en/`, `docs/en/translation-plan.md` |
| Histórico de cada projeto: decisões, aprendizados, pendências | `projetos/<nome>/sessoes/` |

Executável: `%LOCALAPPDATA%\Microsoft\WinGet\Packages\GodotEngine.GodotEngine_Microsoft.Winget.Source_8wekyb3d8bbwe\Godot_v4.7.2-stable_win64_console.exe`
(`..._win64.exe` sem console para abrir a janela). Cena principal (desktop e web): `projetos/draculas_castle/castelo.tscn`.
