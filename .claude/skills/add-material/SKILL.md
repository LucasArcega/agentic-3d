---
name: add-material
description: Create a missing reusable surface in the Godot material library and wire the Sculta material name.
---

# Material novo na biblioteca

Referência: `docs/materiais.md` (catálogo, shaders, "Material novo", importação). Regra: nada de material texturizado
avulso dentro da cena; tudo passa por `MaterialLibrary`.

## Passos
1. Já existe algo parecido? Ver a tabela "Materiais" de `docs/materiais.md` e `shared/materials/`. Variar `tint`/
   `tex_scale` de um existente costuma bastar.
2. Textura: skill `polyhaven-asset` (`--res 1k`; 2k só para superfície grande e próxima). O baixador traz o `_disp_`.
3. `.tres`: copiar `pedra.tres` (com relevo, `triplanar_relevo.gdshader`) ou `casca.tres` (simples); trocar caminhos,
   `tex_scale`, `tint`, relevo e envelhecimento. Superfície lisa (madeira, metal): `relief_depth` ≤ 0,01 e
   `moss_amount = 0`. Triplanar em mundo, sem UV (exceto `janela`). Tem que funcionar no Compatibility.
4. Nome do arquivo = nome do `mat("...")` no Sculta (minúsculas). Nomes novos em inglês só pela fase 2
   (`docs/en/translation-plan.md`); por ora siga o padrão existente.
5. Ligar o nome onde a pipeline lista materiais, se fizer sentido:
   - `shared/arch_detail.gd`: tabela de ondulação/arestas e `DRIP_MATS` (escorrimento sob janelas);
   - `shared/screenshot.gd`: lista da chave `--no=relief`;
   - `export_presets.cfg`: se a textura 1k for substituída por 2k, excluir a 1k (`exclude_filter`, sem BOM).
6. Import 2× (`G --headless --path . --import`), `python tools/validate.py <p>` (desktop e web, de perto).
7. Documentar: linha na tabela "Materiais" de `docs/materiais.md`, nome em "Nomes de materiais reconhecidos" de
   `docs/sculta.md`, e os pares em `docs/en/`.

Calibre a repetição em metros pela dimensão física da textura. Compare a mesma superfície de perto e de longe no estúdio neutro e sob luz rasante. Confira escala, emendas, normal, rugosidade e repetição. Guarde fonte, dimensões e parâmetros no registro do material. Para mapas de malha densa use `blender-texture-baking`.
