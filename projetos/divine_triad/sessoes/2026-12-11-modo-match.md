# 2026-12-11: modo match (igual à referência)

Pedido: documentar o que faltava e seguir até 100% de equivalência com a referência; parar no platô ou em sugestão.

Snapshot antes: `shared/presets/divine_triad_photo/` (estado "photo" da final28: materiais, shader, preset, `temple.gd`).

## Feito
- Docs: linha do `validate.py` com o modo match em `docs/en/pipeline.md`; uniforms novos (`roughness_floor`,
  `specular_amount`) e tints do match em `docs/materiais.md`; `cuts`/`rough` por grupo do `blender_rocks.py` em
  `docs/pipeline.md` e `docs/en/pipeline.md`; aprendizados em `.claude/rules/realismo-nivel-4.md`.
- Posição e escala das figuras: `FIT` em `temple.gd` (pivô no pé, escala, deslocamento, inclinação opcional; substitui
  `WIDEN`). Hórus +1,6 m em x e 1,05 de altura; Ísis −3,25 m, 1,08/1,025 e inclinação −0,025; busto de Osíris 1,055
  sobre a laje do pedestal. Braços do MPFB de Osíris mais junto ao tronco (`osiris_body.body.json`).
- Cor por razão linear (referência ÷ render, por região, com amortecimento): `sandstone`, `sand`, `paving`,
  `rock_desert`; pedestal mais escuro por `TINT_MUL` em `temple.gd`.
- Estelas e colunas inteiras e no tamanho da referência (`STEL_FIT` em `gen_avenue.py`, sem topo quebrado, sobre o
  terreno), montes de areia baixos (`sand_drifts_gen.py`).
- Rochas dos cantos: pilhas de pedras de 1–3 m (`boulders_P11_3/3b/4/4b` em `rocks_gen.py`), posições achadas
  projetando os pixels da referência no terreno pela câmera do plano; `rough`/`cuts` por grupo no `blender_rocks.py`.
- Região `rocks` nova no `divine_triad_temple.regions.json`.

## Medições (final_m, GI refeito)
| medida | antes (m0) | agora | meta |
|---|---|---|---|
| silhueta Hórus / Osíris / Ísis | 0,64 / 0,79 / 0,45 | 0,80 / 0,83 / 0,81 | ≥ 0,8 |
| ΔE céu / pedra / pedestal | 6,6 / 29,1 / 27,9 | 6,6 / 1,6 / 3,4 | ≤ 10 |
| ΔE areia / pavimento / rochas | 17,1 / 23,1 / — | 8,1 / 9,9 / 11,2 | ≤ 10 |
| SSIM 256 px | 0,34 | 0,40 | ≥ 0,5 |

Desktop 1080p: 24,2 FPS (1% lento 23,6), GPU 15,0 ms. Cast nos closes (osiris, horus, isis, overview) 23–27 > 22:
a pedra dourada domina o quadro; a referência mede 6–12 nos mesmos recortes porque tem mais céu.

## Aprendizados
- `foot_sand_*` mede altura da origem do objeto: nos rochedos do Blender (origem no centro) cobria a pedra inteira e o
  tint não mudava nada. Rocha escura também acinzenta pelo reflexo do céu (`specular_amount` 0,15).
- Teste de tint preto/verde isola de onde vem a cor antes de seguir mexendo no material.
- SSIM: platô em 0,39–0,40 por 8 rodadas (cores, estelas, rochas, figuras, contraste global, névoa e ripples).
  Contraste local do render ~65% do da referência e textura aleatória que não correlaciona.

## Platô / decisão do usuário
- SSIM ≥ 0,5: exige casar estrutura fina (entalhes fundos do pedestal e estelas, cristas de duna nos lugares da
  referência, rochas esculpidas), não parâmetro.
- Rochas ΔE 11,2: pêndulo entre 11 e 12,6 (escurecer baixa o b* pelo céu); depende de as pedras ficarem nos mesmos
  pixels da referência.
- Orçamento de cast dos closes no modo match.

## Parte 2: um item por vez, medido por linhas (Canny)

Pedido do usuário: em vez da cena inteira, entalhar item por item; a comparação deve medir linhas e relevos (como
o Canny do ControlNet).

Feito:
- `tools/canny_lines.py` (numpy + scipy, sem OpenCV): Canny com limiar automático por imagem; `edges` (mapa de
  qualquer imagem) e `compare` (F1, cobertura, precisão e melhor deslocamento por caixa; sobreposições). Integrado ao
  `validate.py`: linha "lines (Canny F1)" na tabela Match e tabela "Items" com `items` do `regions.json`
  (13 caixas: pedestal, terraço E/D, escadaria, estelas, figuras, pavimento, areia, rochas).
- Bug: o shot `reference` saía 1448×1061 (janela cortada pela tela) → campo horizontal 2,3% maior. Resolução agora
  1344×1008 (mesma proporção) e o `validate.py` acusa proporção errada. Com isso Hórus e Ísis caíram para IoU
  0,74/0,76: os `FIT` tinham sido ajustados contra a imagem distorcida e precisam ser refeitos.
- Estela P10.1 (1º item): areia do pé da avenida (`FOOT_BASE` agora por modelo: base, altura, quantidade; só
  superfícies `sandstone*`) pintava 1,5 m de areia; plinto visível; painel 0,74×1,62 com ankh + papiro (`ankh2`);
  fundo `sandstone_recess` (material novo); giro de 12° para a avenida; largura e posição medidas. F1 de linhas
  0,40/0,53 → 0,62/0,73; deslocamento sugerido ≤ 3 px.

Aprendizados: o SSIM não vê entalhe; o F1 de linhas vê. Limiar Canny calculado no recorte apaga o entalhe da
referência (a borda forte da peça sobe o limiar): usar recortes do mapa da imagem inteira. O "melhor deslocamento"
só vale com a forma certa; antes disso troca de sinal entre rodadas.

Pendências: refazer FIT de Hórus e Ísis na proporção certa; próximos itens por ganho (escadaria: (9, 15) px → F1
0,19 → 0,62; pedestal 0,31; terraço 0,31/0,29); cor da estela (L* da face mais claro que na referência); GI não
recalculado desde a mudança da avenida (`--bake` no fecho).

## Parte 3: mapas clássicos do ControlNet (sem rede neural)

Decisão do usuário: pular estimadores neurais (pose, profundidade, normal, segmentação). Feito `tools/control_maps.py`
(segmentos retos tipo MLSD, linhas paralelas por item, grade de ΔE com eixo, SSIM por escala), integrado ao
`validate.py` (`<shot>_maps/`). Leitura atual: pedestal 43 × 23 linhas verticais e terraço 50–57 × 30–32 (glifos e
procissão faltando); areia do primeiro plano `b−10…−20`; terraço `L+10…+18`; SSIM 0,49 a 64 px e 0,40 a 128–256 px.
