# Sub-plano: `sofa_base`

Gerado por `tools/plan_check.py --model-plans` a partir de `modular_sofa.plano.json` (não editar à mão).
Plano geral: `modular_sofa.plano.md` (materiais, aparência, ordem de construção).

Técnica `blender_soft_goods` · `modelos/modular_sofa.soft.json` → `gerado/sofa_base.glb`
- references — front
- validation — silhouette, clay_review

Coordenadas do plano geral (Sculta, m, Z-up,
frente = −y); se o modelo for instanciado em outro lugar, subtraia a origem do grupo.

## Partes

| ID | Elemento | Forma | Caixa x × y × z (m) | Centro (x, y) · z0 | Apoio | Qtd | Material | Chanfro/raio | Onde na imagem (px) | Notas |
|---|---|---|---|---|---|---|---|---|---|---|
| P1.1 | Colchão inferior | almofada | 2,0 × 0,76 × 0,2 | (0, -0,03) · 0,02 | P7 | 1 | corduroy | 0,035 | [172, 1412, 1787, 1567] |  |
| P1.2 | Colchão do assento | almofada | 2,0 × 0,76 × 0,215 | (0, -0,03) · 0,215 | P1.1 | 1 | corduroy | 0,045 | [172, 1172, 1787, 1410] |  |

## Materiais

- `corduroy`: veludo cotelê carvão, canelado de 7 mm (novo)

## Imperfeições (do plano geral)

| ID alvo | Tipo | Onde | Tamanho |
|---|---|---|---|
| P1.2.a | Etiqueta azul dobrada na junta dos colchões | 60 × 34 mm | px 252–302, 1398–1425 |
