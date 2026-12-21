# Sub-plano: `sofa_arms`

Gerado por `tools/plan_check.py --model-plans` a partir de `modular_sofa.plano.json` (não editar à mão).
Plano geral: `modular_sofa.plano.md` (materiais, aparência, ordem de construção).

Técnica `blender_soft_goods` · `modelos/modular_sofa.soft.json` → `gerado/sofa_arms.glb`
- references — front
- validation — silhouette, clay_review

Coordenadas do plano geral (Sculta, m, Z-up,
frente = −y); se o modelo for instanciado em outro lugar, subtraia a origem do grupo.

## Partes

| ID | Elemento | Forma | Caixa x × y × z (m) | Centro (x, y) · z0 | Apoio | Qtd | Material | Chanfro/raio | Onde na imagem (px) | Notas |
|---|---|---|---|---|---|---|---|---|---|---|
| P2 | Braço | almofada com tampa frontal costurada | 0,35 × 0,74 × 0,305 | (0,86 e espelho, -0,02) · 0,425 | P1.2 | 2 | corduroy | 0,09 | [1445, 942, 1812, 1243] |  |

## Materiais

- `corduroy`: veludo cotelê carvão, canelado de 7 mm (novo)

## Imperfeições (do plano geral)

| ID alvo | Tipo | Onde | Tamanho |
|---|---|---|---|
| P2.a | Costura da tampa frontal com franzido nos cantos | franzido 2 mm, passo ~16 mm | contorno da face frontal |
