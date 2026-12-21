---
paths:
  - "shared/materials/**"
  - "shared/*.gdshader"
  - "shared/env_*.tres"
  - "tools/**"
  - "assets/**"
---
# Regras: materiais, shaders e assets

- Texturas, HDRIs e modelos de cenário: Poly Haven (CC0) via `python tools/fetch_polyhaven.py <id> --res 1k` (2k só
  para superfícies grandes e próximas; HDRI 2k). Nada de vegetação do Poly Haven.
- Evite serviço em nuvem e pago; download gratuito é permitido e deve ser sugerido quando resolve, mesmo com licença
  não comercial (restrição 4 do `CLAUDE.md`); o que não pode ser redistribuído fica em `assets/external/` (no
  `.gitignore`), só o `ORIGEM.md` versionado. Pasta baixada com `.blend` ou imagens que o Godot não usa leva
  `.gdignore` (versionado): `.blend` sem ele trava o `--import` e os glb novos ficam sem `.import`. Malha base por IA: `python tools/ai_mesh.py`
  (Hunyuan3D multivista no Hugging Face, só forma) → `tools/blender_fit_mesh.py` (escala, posição, corte de
  triângulos, um material com nome da biblioteca). Sempre com `ORIGEM.md` na pasta (serviço, licença, entrada,
  parâmetros, comando). Enviar imagem a serviço de terceiros pede OK do usuário.
- Modelos do Poly Haven costumam ter 10–16 mil tris por peça: para instâncias repetidas, gere versão simplificada
  por script (`tools/gen_rock_lods.gd`) e confira com `-- --tris`.
- Texturas procedurais saem de scripts em `tools/` para `assets/generated/` (reprodutíveis com `--seed`).
  Cartões de vegetação: alfa binário, cor sangrada, cobertura ~35%.
- Material novo = arquivo `shared/materials/<nome>.tres` seguindo os existentes (relevo: copiar `pedra.tres`).
  Triplanar em mundo; sem depender de UV, exceto `janela` (UV de `ArchDetail`) e os tecidos
  `corduroy`, `curtain_fabric` e `rug_pile` (UV em metros de `tools/blender_soft_goods.py`).
- Shaders de superfície devem funcionar no Compatibility (sem recursos só do Forward+).
- Céu animado: `Sky.process_mode = 3` e `radiance_size = 2`.
- Contra o sol: `fog_sun_scatter` e `volumetric_fog_anisotropy` baixos (senão a cena fica laranja e lavada).
- Ao mudar o padrão de importação, reimporte (apague `.import`, rode `--import` 2×).
- Catálogo e parâmetros: `docs/materiais.md`.
