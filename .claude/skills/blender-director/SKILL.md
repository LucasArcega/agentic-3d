---
name: blender-director
description: Choose a local generation method for a 3D plan, organic model or Blender job in Agentic 3D. Route by shape, editable source and deliverable.
---

# Direção técnica por peça

Comece por `production` no plano, pelo gerador atual e pelo LEIAME. Para um projeto novo escolha a fonte editável antes do primeiro render. Separe corpo, roupa e acessórios quando usam técnicas diferentes.

| Forma | Fonte e técnica |
|---|---|
| Arquitetura, encaixes, ornamentos repetidos | `sculta-part` ou gerador Python determinístico de Sculta. Para fabricação use `print-part`, em mm. |
| Anatomia humana e mãos | `character-artist`, MPFB e `tools/blender_figure.py` com `.body.json`. Meça ossos antes de posar. |
| Retrato | Base anatômica de procedência registrada, `blender_face.py`, `.face.json`, depois `scenario-blender-sculpting` se necessário. |
| Animal ou fusão orgânica | `blender_sculpt.py`, `.sculpt.json`, ou malha de referência licenciada. |
| Estofado, cortina, tapete | `tools/blender_soft_goods.py` com `.soft.json` (backend `blender_soft_goods`). |
| Manto e roupa | Seções ou superfície do corpo já posado, seguidas de drape ou gerador de vestimenta. |
| Frisos planos ou curvos | `relief_trace.py` (vista ortogonal nítida), `relief_panel.py` ou `project_relief.py` em peças adequadas. Não projetar ruído da foto sobre pele MPFB. |
| Rocha ou natureza | `blender_rocks.py`, geradores de vegetação ou fonte autorizada pela restrição 4. |
| Microdetalhe caro | `blender-retopology-uv` e `blender-texture-baking` para normal, AO ou displacement. |

Use `python .claude/skills/blender-core/scripts/run_in_blender.py --list` antes de escolher operadores. Os guias externos são referências condicionais. Se faltar ferramenta, use o gerador local ou bpy equivalente e informe a limitação. Não instale complementos nem envie assets por conta de uma receita externa.

Use `tools/build.py` para resolver Blender 4.5 (`BLENDER_45`) nos geradores locais. MPFB exige a extensão habilitada, sem `--factory-startup`. Para a cabeça planar use configuração de fábrica e `--disable-autoexec`. Pincéis interativos com traços ativos exigem Blender 5.3 (`BLENDER_53`), janela autorizada e corpo recém-gerado. Sem autorização prefira escultura procedural equivalente ou indique a etapa pendente. Para ferramentas externas 5.x configure `BLENDER_EXE` e confira `env_report`.

Confira AABB, triângulos, `anatomy-match` para figuras, `blender-asset-qa` e `blender-interchange-qa` antes de entregar uma malha relevante. Valide novamente no Godot quando esse for o destino.
