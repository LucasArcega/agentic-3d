# Sub-plano: `sofa_frame`

Gerado por `tools/plan_check.py --model-plans` a partir de `modular_sofa.plano.json` (não editar à mão).
Plano geral: `modular_sofa.plano.md` (materiais, aparência, ordem de construção).

Técnica `blender_soft_goods` · `modelos/modular_sofa.soft.json` → `gerado/sofa_frame.glb`
- references — front
- validation — silhouette, clay_review

Coordenadas do plano geral (Sculta, m, Z-up,
frente = −y); se o modelo for instanciado em outro lugar, subtraia a origem do grupo.

## Partes

| ID | Elemento | Forma | Caixa x × y × z (m) | Centro (x, y) · z0 | Apoio | Qtd | Material | Chanfro/raio | Onde na imagem (px) | Notas |
|---|---|---|---|---|---|---|---|---|---|---|
| P5 | Tubo da estrutura | caixa | 0,22 × 0,02 × 0,24 | (0,91 e espelho, -0,3) · 0,22 | P1.1 | 2 | painted_steel | — | — |  |

## Materiais

- `painted_steel`: aço pintado cinza claro (novo)

## Imperfeições (do plano geral)

| ID alvo | Tipo | Onde | Tamanho |
|---|---|---|---|
| P5.a | Tubo dobrado, sai da junta dos colchões e entra no braço | Ø 13 mm, curva 30 mm | px 155–170, 1225–1410 |
