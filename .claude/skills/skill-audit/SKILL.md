---
name: skill-audit
description: Audit local skills and the adapters for Codex, OpenCode and Gemini for discovery, invalid YAML, broken paths, unavailable tools, conflicting instructions and adapter drift.
---

# Auditoria das skills

Execute `python tools/check_skills.py`. Acrescente --runtime para conferir executáveis e assets locais fora do git. Corrija a fonte canônica de cada erro em `.claude/skills`. Preserve LICENSE, ORIGEM e UPSTREAM. Confira scripts e comandos citados, condições de nível 4, dependências, efeitos externos e os caminhos impressos por `validate.py`.

Ao modificar as skills execute `python tools/check_skills.py --sync` e repita a auditoria sem opções. A sincronização atualiza só arquivos gerenciados: `.agents/skills`, `.opencode/agents` e a tabela de regras do `AGENTS.md`. Ferramenta nova: `docs/agentes.md`. Para mudanças de comportamento execute `python -m unittest discover -s tests` e confira um pedido representativo. A checagem estática não substitui renders nem garante seleção automática pelo cliente.
