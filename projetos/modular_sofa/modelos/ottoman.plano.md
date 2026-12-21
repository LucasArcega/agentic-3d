# Sub-plano: `ottoman`

Gerado por `tools/plan_check.py --model-plans` a partir de `modular_sofa.plano.json` (não editar à mão).
Plano geral: `modular_sofa.plano.md` (materiais, aparência, ordem de construção).

Técnica `blender_soft_goods` · `modelos/modular_sofa.soft.json` → `gerado/ottoman.glb`
- references — front
- validation — silhouette, clay_review

Coordenadas do plano geral (Sculta, m, Z-up,
frente = −y); se o modelo for instanciado em outro lugar, subtraia a origem do grupo.

## Partes

| ID | Elemento | Forma | Caixa x × y × z (m) | Centro (x, y) · z0 | Apoio | Qtd | Material | Chanfro/raio | Onde na imagem (px) | Notas |
|---|---|---|---|---|---|---|---|---|---|---|
| P4.1 | Pufe, colchão inferior | almofada | 0,96 × 0,675 × 0,2 | (0,431, -0,755) · 0,02 | P7 | 1 | corduroy | 0,035 | [928, 1603, 1895, 1800] |  |
| P4.2 | Pufe, colchão superior | almofada | 0,96 × 0,675 × 0,215 | (0,431, -0,755) · 0,215 | P4.1 | 1 | corduroy | 0,045 | [928, 1253, 1900, 1604] |  |

## Materiais

- `corduroy`: veludo cotelê carvão, canelado de 7 mm (novo)
