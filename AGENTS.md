# Agentic 3D: entrada para qualquer agente

Vale para OpenCode, Codex, Gemini CLI e outros. O Claude Code usa `CLAUDE.md` diretamente.

1. Leia `CLAUDE.md`: organização, restrições, fluxo e índice. É a fonte única, para todos os agentes.
2. Antes de editar um arquivo, leia as regras da tabela abaixo cujos caminhos casam com ele. Só o Claude Code as carrega sozinho.
3. Ao retomar um projeto, leia `projetos/<nome>/LEIAME.md` e a nota mais recente em `projetos/<nome>/sessoes/`.
4. Siga as instruções do usuário e as permissões do seu ambiente. Commit e push só quando o usuário pedir.

Como adaptar skills e agentes a outra ferramenta: `docs/agentes.md` (inglês: `docs/en/agents.md`).

## Regras por caminho

Tabela gerada por `python tools/check_skills.py --sync`; edite as regras, não a tabela.

<!-- rules:begin -->
| Regra | Assunto | Ler antes de editar |
|---|---|---|
| `.claude/rules/exportacao.md` | exportação e projeto | `export_presets.cfg`, `project.godot` |
| `.claude/rules/godot-cenas.md` | cenas e scripts Godot | `**/*.gd`, `**/*.tscn` |
| `.claude/rules/idioma.md` | idioma | `**/*.gd`, `**/*.gdshader`, `**/*.sculta`, `tools/**`, `docs/**`, `README.md`, `README.pt-BR.md` |
| `.claude/rules/impressao-3d.md` | peças para impressão 3D | `**/*.spec.json`, `projetos/print_parts/**`, `shared/print_profiles/**`, `tools/print_check.py` |
| `.claude/rules/materiais-e-assets.md` | materiais, shaders e assets | `shared/materials/**`, `shared/*.gdshader`, `shared/env_*.tres`, `tools/**`, `assets/**` |
| `.claude/rules/realismo-nivel-4.md` | realismo nível 4 (ultra-realista, look Octane) — só desktop | `shared/outdoor_*.tscn`, `shared/env_*.tres`, `shared/camera_*.tres`, `shared/materials/**`, `shared/*.gdshader`, `shared/*.gd`, `projetos/**/*.gd`, `projetos/**/*.sculta`, `projetos/**/validate.json` |
| `.claude/rules/sculta.md` | modelos Sculta | `projetos/**/*.sculta` |
| `.claude/rules/staged-match.md` | cena a partir de referência, por etapas | `projetos/**/*.plano.json`, `projetos/**/*.plano.md`, `projetos/**/*.regions.json`, `projetos/**/*.relief.json`, `projetos/**/*.body.json`, `projetos/**/*_gen.py`, `projetos/**/*.sculta`, `projetos/**/validate*.json`, `tools/plan_blockout.py`, `tools/relief_panel.py`, `tools/item_pairs.py`, `tools/figure_rows.py` |
<!-- rules:end -->

## Skills

A fonte é `.claude/skills/<nome>/SKILL.md`. `.agents/skills` só tem ponteiros gerados para ela. Resolva os recursos relativos
na pasta da fonte. Se a sua ferramenta não descobre skills, leia o arquivo da fonte direto.
Entradas principais: `image-to-plan`, `plan-to-model`, `item-match`, `blender-director`, `asset-build`, `validate`.
Fluxos completos em `docs/workflows.md`.

## Equivalências

| No texto das skills | O que fazer |
|---|---|
| Read, Glob, Grep, Edit, Write, Bash | Leitura, busca, edição e terminal da sua ferramenta. Comandos em Bash: use Git Bash ou reescreva em PowerShell ou Python |
| Opus, Sonnet, Haiku, campo `model` | São modelos do Claude. Use o modelo que você tem. Etapa que lê imagem exige modelo com visão |
| Agente `<papel>` | Subagente com as instruções de `.claude/agents/<papel>.md` (prontos em `.opencode/agents`). Só delegue se autorizado |
| Sem subagentes | Aplique os critérios do papel você mesmo e identifique como revisão própria. Portão que pede revisor independente fica pendente |
| `run_in_background` | Acompanhe o processo até o fim. Nunca rode dois `validate.py` ou builds ao mesmo tempo |
| Menu numerado, AskUserQuestion | Pergunte no chat com opções numeradas |
| SendUserFile | Informe o caminho local do arquivo |
| `mcp__sculta__*` | Servidor MCP `sculta`, ou `npx -y sculta-3d eval` no terminal |
| `mcp__Claude_Browser__*`, `.claude/launch.json` | `python -m http.server 8060 --bind 127.0.0.1 --directory build/web` e o navegador disponível. Sem navegador, informe a medição pendente |
| Hook de `.claude/settings.json` | Não roda fora do Claude. Depois de cada `validate.py`, leia o `result.json`, registre a rodada na nota de sessão e leve o aprendizado reutilizável a regra, skill e docs |
| Memória do Claude | Não existe aqui. Decisão que precisa durar vai para `sessoes/` ou `docs/` |

Um render em modo Compatibility não substitui o teste no navegador.
