---
name: asset-build
description: Build selected project assets incrementally from build.json, resolve generated dependencies, import and validate the affected scenes.
---

# Build por dependências

Leia `projetos/<p>/build.json` antes de executar comandos do projeto. Confira geradores e saídas com `python tools/build.py <p> --dry-run`. Use `--target <nome>` repetível para uma parte e suas dependências ou `--changed` para todo o conjunto padrão. Primeira execução sem cache regenera os alvos escolhidos. Preserve edições diretas de artefatos antes de reconstruir. Para refazer deliberadamente tudo use `--full`.

Acrescente `--validate` para dois imports e validação por configuração em projetos Godot. Durante forma e entalhe acrescente `--clay`; o bake final do castelo fica para a luz. Impressão passa por `print_check.py` sem Godot. Para escolher Blender ou autorizar janela de pincéis consulte `blender-director`.

Não execute dois builds simultâneos. Pare na primeira falha e consulte `build/assets/<p>/history.jsonl`. Falta de fonte externa exige consultar o ORIGEM correspondente. Só publique web quando a cena inicial for a solicitada, usando `web-check`. Atualize o manifesto ao introduzir geradores, entradas, arquivos auxiliares ou dependências. Esquema em `docs/workflows.md`.

Exemplo de prévia com o vestido da Ísis — `python tools/build.py divine_triad --target isis_colossus --validate --clay --shots=reference,isis`. O alvo do corpo sozinho não inclui consumidores. No templo, figure_reliefs.py define reliefs e max_tris intermediários de Hórus e Ísis. Edite o gerador para alterar esses campos.
