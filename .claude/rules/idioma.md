---
paths:
  - "**/*.gd"
  - "**/*.gdshader"
  - "**/*.sculta"
  - "tools/**"
  - "docs/**"
  - "README.md"
  - "README.pt-BR.md"
---
# Regras: idioma

- Código, identificadores, comentários, docstrings, mensagens de log/print e textos de `--help` em **inglês**.
- Documentação: pt-BR em `docs/`, inglês em `docs/en/` (mesmo conteúdo; ao mudar um, atualize o outro ou marque como
  pendente em `docs/en/translation-plan.md`). `README.md` da raiz em inglês e `README.pt-BR.md` em pt-BR, com o mesmo conteúdo:
  mudou um, atualize o outro no mesmo commit.
- Nomes ainda em português (pastas `projetos/`, `gerado/`, `modelos/`, `sessoes/`; materiais `pedra`, `reboco`...;
  parâmetros de `gravar_video.ps1`) são contrato entre arquivos: só renomeie seguindo a fase 2 de
  `docs/en/translation-plan.md`, atualizando todos os que referenciam no mesmo commit.
- Snapshots em `shared/presets/` são congelados: não traduzir.
