---
paths:
  - "export_presets.cfg"
  - "project.godot"
---
# Regras: exportação e projeto

- Renderizadores: `forward_plus` (desktop), `gl_compatibility` (web), `mobile`. TAA só no desktop (`use_taa.web=false`).
- `export_filter="all_resources"` (materiais carregados por nome não são dependência). Arquivos não-recurso
  (`*.bin`) no `include_filter`; caches de GI, presets de snapshot e texturas substituídas no `exclude_filter`.
- Nunca salve `export_presets.cfg` com BOM (PowerShell 5.1 `Set-Content -Encoding utf8` grava BOM e quebra o preset).
- Texturas: `[importer_defaults]` com mipmaps + VRAM. `run/main_scene` é a cena da web.
- Depois de exportar: abrir http://localhost:8060/?v=N e conferir o console sem erros.
- Detalhes: `docs/validacao-e-exportacao.md`.
