---
name: print-part
description: Use when the user wants an object to 3D print (a bracket, case, adapter, holder, replacement part, anything that must fit real hardware) - asks every functional measurement instead of guessing, writes projetos/<p>/modelos/<piece>.spec.json (dimensions, fits, tolerances, printer, PLA/PETG), models in millimetres in Sculta from the computed targets, and loops tools/print_check.py (inscribed hole diameters, walls, overhangs, layer heights, bed) until zero errors; exports .3mf/.stl for the Bambu Lab A1 and can print a fit-test coupon to calibrate the profile. No Godot.
---

# Peça para impressão 3D (medidas em primeiro lugar)

Regra de ouro: **nenhuma medida funcional é inventada nem aceita "a olho"**. Toda medida que encaixa em algo real
vem do usuário (paquímetro), vira linha no `<peca>.spec.json` com tolerância, e só é aceita quando
`tools/print_check.py` a mede na malha exportada. Conhecimento de fundo: `docs/impressao-3d.md`.

Arquivos (projeto `projetos/print_parts/` por padrão, ou o do tema):
```
modelos/<peca>.spec.json   fonte da verdade das medidas (formato no docstring de tools/print_check.py)
modelos/<peca>.sculta      units("mm"), parâmetros no topo, orientação de impressão, z=0 = mesa
modelos/print/             gerado: .3mf (mm), .stl, .svg (3 vistas), .png (4 vistas), .report.md, cupom
shared/print_profiles/     bambu_a1.json (folgas, compensação de furo por material), hardware_iso.json (M2-M8)
```

## 1. Entrada: perguntar, não supor
Numa mensagem só, em menu numerado, pergunte o que faltar:
- **Para que serve e no que encaixa** (parafuso, eixo, tubo, outra peça impressa, parede). Cada interface vira medida.
- **Medidas funcionais** medidas com paquímetro: diâmetros, distâncias entre centros, espessuras disponíveis. Foto com
  régua serve só para forma e proporção (skill `image-to-plan`); medida crítica tirada de foto, nunca.
- **Material:** PLA (padrão, rígido e preciso) ou PETG (mais resistente, aguenta ~75 °C, folgas maiores).
- **Tipo de ajuste** em cada encaixe: `press` (prensado) · `snug` (justo, entra com a mão) · `slide` (desliza) ·
  `loose` (gira solto). Parafusos: furo passante (`bolt_clearance_d`), rosca direto no plástico (`self_tap_pilot_d`)
  ou porca embutida (`nut_af`).
- **Carga/temperatura** se houver (define parede e preenchimento).

Medidas estéticas (arredondamentos, comprimento livre) você pode propor; diga quais propôs.

## 2. Spec e alvos, antes de modelar
1. Escreva `<peca>.spec.json`: `piece`, `sculta`, `printer: "bambu_a1"`, `material`, `purpose`, `orientation` e
   `dims` (`size`, `plane`, `bore`, `boss`, `spacing`, `wall_min`, `clearance`). Tolerâncias: ±0,05 em furos e
   encaixes, ±0,1 no resto, salvo pedido.
2. `python tools/print_check.py <spec> --targets`: tabela com o **diâmetro a modelar** de cada furo
   (nominal + folga do ajuste + compensação de furo do material; horizontal tem extra) e o `segs` mínimo.
3. **Mostre a tabela ao usuário e confirme** (medida nominal, ajuste, alvo) antes de modelar. É o ponto em que um
   erro de leitura custa uma impressão.

## 3. Modelar (Sculta, milímetros)
- Topo do arquivo: `units("mm")`, depois **todos** os parâmetros com comentário de origem (`# H3: 8 + slide 0.35 + comp 0.20`).
  Nada de número funcional solto no meio das operações.
- Furos: `segs = 72` e `k = 1 / cos(pi / segs)`; raio do `cyl` = `d / 2 * k` (o diâmetro **inscrito** do furo
  facetado fica igual ao alvo; é o que o parafuso precisa atravessar).
- Modele na **orientação de impressão**, base em `z0=0`. Várias peças: lado a lado na mesa, sem sobrepor em XY; a
  posição montada vai em `b_move`/`b_rot` do `clearance` na spec.
- Imprimibilidade: balanço ≤ 45° (PETG 40°) ou chanfro; furo horizontal com topo em gota/plano; alturas de face em
  múltiplos da camada (0,2 mm); parede ≥ 3 linhas (1,26 mm com bico 0,4); chanfro de 0,4 mm nas arestas de baixo
  que encaixam (pé de elefante); `bevel` antes de `add` (depois afina a junção).
- `mat("pla")`/`mat("petg")` só como rótulo: peça de impressão não vai ao Godot (fora da biblioteca de materiais).
- Muitos ciclos de compilar: agente `sculta-modeler` com o `.sculta`, os alvos da tabela e estas regras
  ("modo impressão: mm, sem Godot").

## 4. Conferir (até 5 loops)
`python tools/print_check.py <spec>`. Sai com código 1 se houver ERROR. Corrija o `.sculta` (nunca a spec para
"passar") e repita. Leia também os WARN: balanços, pontes, faces fora da camada, furo horizontal, poucas facetas,
peça alta em base pequena. Cada WARN é corrigido ou justificado ao usuário. Veja o `print/<peca>.png` (4 vistas)
antes de entregar.

## 5. Cupom de ajuste (encaixes críticos ou perfil não calibrado)
`python tools/print_check.py <spec> --coupon` → `print/<peca>.coupon.3mf`: placa de 3 mm com cada furo em
alvo −0,1 / alvo / +0,1 (furos verticais). O usuário imprime (5 min), testa o parafuso/eixo e diz qual coluna serviu.
Ajuste em `shared/print_profiles/bambu_a1.json` a `hole_comp_d` ou a folga do material, registre em `calibration`
(data, material, peça, resultado) e ponha `calibrated: true` quando PLA e PETG tiverem sido medidos.

## 6. Entrega
- `print/<peca>.3mf` (abre no Bambu Studio já em mm) e `.stl`; `print/<peca>.report.md` com a tabela medida × pedida e
  as configurações do fatiador (paredes, preenchimento, suporte; compensação X-Y do fatiador em 0, o modelo já tem).
- Atualize o `LEIAME.md` do projeto (tabela de peças com o comando de regeneração) e, no fim, skill `session-wrapup`.
