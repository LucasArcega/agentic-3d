---
paths:
  - "shared/materials/**"
  - "shared/*.gdshader"
  - "shared/env_*.tres"
  - "tools/**"
  - "assets/**"
---
# Regras: materiais, shaders e assets

- Assets externos só do Poly Haven (CC0) via `python tools/fetch_polyhaven.py <id> --res 1k` (2k só para superfícies
  grandes e próximas; HDRI 2k). Nada de vegetação do Poly Haven.
- Modelos do Poly Haven costumam ter 10–16 mil tris por peça: para instâncias repetidas, gere versão simplificada
  por script (`tools/gen_rock_lods.gd`) e confira com `-- --tris`.
- Texturas procedurais saem de scripts em `tools/` para `assets/generated/` (reprodutíveis com `--seed`).
  Cartões de vegetação: alfa binário, cor sangrada, cobertura ~35%.
- Material novo = arquivo `shared/materials/<nome>.tres` seguindo os existentes (relevo: copiar `pedra.tres`).
  Triplanar em mundo; sem depender de UV, exceto `janela` (UV de `ArchDetail`).
- Shaders de superfície devem funcionar no Compatibility (sem recursos só do Forward+).
- Céu animado: `Sky.process_mode = 3` e `radiance_size = 2`.
- Contra o sol: `fog_sun_scatter` e `volumetric_fog_anisotropy` baixos (senão a cena fica laranja e lavada).
- Ao mudar o padrão de importação, reimporte (apague `.import`, rode `--import` 2×).
- Catálogo e parâmetros: `docs/materiais.md`.
