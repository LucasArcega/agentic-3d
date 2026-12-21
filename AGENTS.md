# Agentic 3D — Codex

Para trabalho neste repositório leia as restrições e a organização em CLAUDE.md e as regras aplicáveis de .claude/rules/ conforme os caminhos editados. Ao retomar um projeto consulte o LEIAME e a sessão mais recente. Respeite instruções do usuário e as permissões do ambiente.

## Skills compartilhadas

Os pontos de entrada de .agents/skills são gerados por python tools/check_skills.py --sync. Leia o procedimento canônico indicado em .claude/skills/<nome>/SKILL.md, resolvendo recursos relativos nessa pasta. Se a descoberta ainda não atualizou, consulte diretamente essa pasta. As quatro entradas de integração são blender-director, anatomy-match, asset-build e skill-audit. Consulte docs/workflows.md.

## Equivalências de execução

- Opus, Sonnet, Haiku, nomes de agentes Claude e campos model são específicos do Claude. No Codex use as capacidades disponíveis. Só delegue se autorizado. Sem delegação, use os critérios de .claude/agents/<papel>.md localmente. Identifique a revisão como própria. Se faltar uma votação independente, declare o portão pendente.
- Read, Glob, Grep e Bash correspondem a leitura, busca e terminal locais. Use PowerShell ou Python para comandos escritos em Bash. Para run_in_background acompanhe a mesma sessão de execução até o fim. SendUserFile corresponde a um link local para o artefato.
- Para web use o servidor local de .claude/launch.json ou python -m http.server 8060 --bind 127.0.0.1 --directory build/web. Use o navegador disponível para console, capturas e métricas. Se faltar acesso, informe a medição pendente.
- Não dependa dos hooks Claude. Leia result.json desta execução e use tools/session_report.py para registrar as rodadas. Não trate uma revisão própria como independente nem um render Compatibility como teste de navegador.
