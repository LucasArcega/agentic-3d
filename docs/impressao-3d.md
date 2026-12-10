# Impressão 3D (peças funcionais)

Ramo da pipeline que sai do Sculta direto para a impressora (sem Godot). Skill `print-part`; verificador
`tools/print_check.py`; perfis em `shared/print_profiles/`. Projeto padrão: `projetos/print_parts/`.

## Fluxo

1. Medidas do usuário (paquímetro) → `modelos/<peca>.spec.json` com tolerâncias.
2. `python tools/print_check.py <spec> --targets` → diâmetros a modelar; confirmar com o usuário.
3. `.sculta` em `units("mm")`, parâmetros no topo, orientação de impressão (z=0 = mesa).
4. `python tools/print_check.py <spec>` até 0 erros → `modelos/print/<peca>.3mf/.stl/.svg/.png/.report.md`.
5. Encaixe crítico ou perfil não calibrado: `--coupon`, imprimir, calibrar o perfil.

## Impressora: Bambu Lab A1

Volume 256 × 256 × 256 mm (margem de 3 mm na mesa), bico 0,4 mm (há 0,2/0,6/0,8), camada 0,2 mm.
Largura de linha ≈ 0,42 mm: parede mínima 2 linhas (0,84 mm), boa 3 linhas (1,26 mm).

## Folgas e compensação (`shared/print_profiles/bambu_a1.json`)

Folga **diametral** (furo − eixo), em mm. A `clearance()` do Sculta mede a folga **radial** (metade).

| Ajuste | PLA | PETG |
|---|---|---|
| `press` (prensado) | 0,10 | 0,15 |
| `snug` (justo, à mão) | 0,20 | 0,25 |
| `slide` (desliza) | 0,30 | 0,35 |
| `loose` (gira solto) | 0,45 | 0,50 |

Compensação de furo (furo impresso sai menor): PLA +0,15, PETG +0,20 no diâmetro; furo horizontal (eixo x/y)
+0,10/+0,15 a mais. Valores iniciais típicos, **não medidos nesta impressora** (`calibrated: false`) até o cupom.
O modelo já leva a compensação: no Bambu Studio, compensação X-Y de furo/contorno em 0.

Ferragens ISO (`hardware_iso.json`): furo passante, piloto para parafuso direto no plástico, porca (sextavado entre
faces, altura) e cabeça de parafuso Allen, de M2 a M8. Inserto de calor: sempre pela ficha do fabricante.

## O que o verificador mede

- Malha fechada e manifold, uma casca por parte, base em z=0, peças sem se sobrepor na mesa, cabe no volume.
- Cada linha da spec: `size` (caixa), `plane` (face plana na coordenada), `bore` (furo: diâmetro **inscrito** do
  polígono, contando as facetas na malha), `boss` (pino), `spacing` (entre centros), `wall_min`, `clearance`
  (folga radial na posição montada, com `b_rot`/`b_move`).
- Avisos: balanço acima de 45° (PETG 40°), teto plano com vão maior que 25 mm, faces fora do múltiplo da camada,
  furo horizontal sem gota, facetas de menos (perda > 0,01 mm no diâmetro), peça alta em base pequena (brim).

## Armadilhas (Sculta em mm)

| Sintoma | Causa | Correção |
|---|---|---|
| Furo sai menor que o `cyl` pedido | `cyl(r, segs=n)` põe os **vértices** em `r`; o inscrito é `r·cos(π/n)` | `k = 1 / cos(pi / segs)` e raio `d / 2 * k`; `segs = 72` |
| Parede de 0,08 mm e balanço estranho na junção | `bevel(vertical, …)` depois de `add` chanfra a aresta de junção | Chanfre a placa antes do `add` |
| Peças em mm viram metros | Faltou `units("mm")` ou `--unit mm` | `units("mm")` no topo (o verificador exige) |
| `.stl` abre com escala errada | STL não guarda unidade | Entregue o `.3mf` (unidade em mm no arquivo) |
