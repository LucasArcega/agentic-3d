# Sub-plano: `rug`

Gerado por `tools/plan_check.py --model-plans` a partir de `modular_sofa.plano.json` (não editar à mão).
Plano geral: `modular_sofa.plano.md` (materiais, aparência, ordem de construção).

Técnica `blender_soft_goods` · `modelos/modular_sofa.soft.json` → `gerado/rug.glb`
- references — front
- validation — silhouette, clay_review

Coordenadas do plano geral (Sculta, m, Z-up,
frente = −y); se o modelo for instanciado em outro lugar, subtraia a origem do grupo.

## Partes

| ID | Elemento | Forma | Caixa x × y × z (m) | Centro (x, y) · z0 | Apoio | Qtd | Material | Chanfro/raio | Onde na imagem (px) | Notas |
|---|---|---|---|---|---|---|---|---|---|---|
| P7 | Tapete | placa com pelo | 2,85 × 2,6 × 0,03 | (0, -1,15) · 0 | ground | 1 | rug | — | — |  |

## Materiais

- `rug`: lã felpuda em retalhos (novo)

## Imperfeições (do plano geral)

| ID alvo | Tipo | Onde | Tamanho |
|---|---|---|---|
| P7.a | Retalhos do tapete em 3 tons | cantos lidos da foto | `rug_map()` em `make_spec.py` |
