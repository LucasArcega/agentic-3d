# Osíris isolado: modelo completo, 23/12/2026

Pedido: terminar o Osíris, começando pela branch do modelo (`feat/divine-triad-osiris-statue`). Mesmo fluxo da Ísis, contra as
quatro vistas 4K de `360/osiris/`.

## O que existe
- `modelos/osiris_statue_gen.py` (Blender 4.5, sem janela): corpo humano CC0 (`human_base_meshes`), rosto, colar, barba, coroa
  atef com plumas, naja, toucado, braços quebrados e entulho. Saídas `gerado/osiris_statue_body.glb` (942 mil triângulos) e
  `osiris_statue_regalia.glb` (620 mil).
- `modelos/osiris_statue_pedestal_gen.py`: escreve o `.sculta`, os 16 `osiris_statue_<painel>.trace.json` e o `.chips.json`, e roda
  `tools/relief_trace.py`. Resultado final em `gerado/osiris_statue_pedestal_worn.glb` (1,79 milhão).
- Cena `osiris_statue.tscn`; `validate.osiris_statue.json` (clay, 4 vistas e 3/4) e `validate.osiris_statue_stone.json` (10 closes).
- Compartilhado novo: `tools/statue_kit.py`, `tools/relief_trace.py`, `shared/studio_sheet_front.tscn`; `cracks`, `pits` e `half_top` no
  `blender_chip_edges.py`; `--tele=altura,fov` no `SceneBase`.
- Alvos no `build.json`: `osiris_statue`, `osiris_statue_pedestal`, `osiris_statue_pedestal_worn`.

## Rodadas (`validate.py`)

| Rodada | Mudança | Resultado |
|---|---|---|
| 1 | primeira no Godot, luz de prancha dura, inclinação 0,06, fov 5° | IoU frente / esquerda / costas / direita 0,94 / 0,91 / 0,93 / ~0,86 |
| 2 | câmera `--tele=16.5,1`, inclinação 0 | IoU 0,97 / 0,93 / 0,95 / 0,89; F1 da cornija 0,52 para 0,90 |
| 3 | luz frontal suave | rejeitada: ΔE 21 a 29, 47% estourado |
| 4 | luz frontal com o ambiente da prancha dura (`studio_sheet_front`) | aceita |
| 5 | nicho com `flush`, coroa, costas, furos, tint 1,18 | 13% estourado |
| 6 | braço separado das costelas (atributo `arm`), tint 1,03 | ΔE em pedra 4,8 / 2,5; 3 a 14% estourado |
| 7 | chave 1,42, tint 0,93 | retratos com 1,4% estourado |
| 8 | tint 0,915 | pedra: todos os portões passam |
| 9 | revisão: emenda da orelha, naja maciça, plumas abertas, barba, colar plano, abdômen, cotos; tint do clay 0,97 | pedra passa; IoU 0,96 / 0,93 / 0,95 / 0,89 |
| 10 | ladrilhos do colar pelo comprimento de cada fileira | igual à 9 nos números |
| 11 | regressão apontada pelo revisor: ponta da pluma cortada reta, naja em bloco de perfil, coto com aspecto de cera, espinhos ao lado da naja (testa atravessava a faixa) | corrigidos; pedra passa em todos os portões; IoU 0,97 / 0,93 / 0,95 / 0,89 |
| 12 | friso com leques mais rasos (0,060 para 0,034 m) e rodapé menos lascado | rejeitada e desfeita: friso de frente 0,45 para 0,43, esquerda 0,71 para 0,69, direita 0,68 para 0,63 |

F1 de linhas em clay, rodada 8 para rodada 11:

| Item | frente | esquerda | costas | direita |
|---|---|---|---|---|
| coroa | 0,53 -> 0,51 | 0,38 -> 0,40 | 0,25 -> 0,31 | 0,35 -> 0,37 |
| cabeça | 0,49 -> 0,40 | 0,36 -> 0,49 | 0,28 -> 0,32 | 0,25 -> 0,37 |
| colar | 0,49 -> 0,51 | 0,46 -> 0,44 | 0,76 -> 0,77 | 0,36 -> 0,32 |
| tronco | 0,44 -> 0,45 | 0,43 -> 0,42 | 0,54 -> 0,55 | 0,37 -> 0,32 |
| cornija | 0,65 -> 0,71 | 0,46 -> 0,45 | 0,33 -> 0,44 | 0,32 -> 0,28 |
| paredes | 0,66 -> 0,66 | 0,49 -> 0,47 | 0,61 -> 0,60 | 0,67 -> 0,66 |
| friso | 0,43 -> 0,45 | 0,71 -> 0,71 | 0,58 -> 0,59 | 0,60 -> 0,68 |

O portão de F1 ≥ 0,5 **não** passa em todos os itens: passa em 4 de 7 de frente, 1 na esquerda, 4 nas costas e 2 na direita. No melhor
deslocamento a cornija chega a 0,79 a 0,89 nas quatro vistas e a cabeça a 0,54 a 0,62. As vistas discordam: o rosto está ~0,25 m mais
alto na frente que nos perfis; o modelo segue os perfis. O SSIM (só relatório) fica em 0,38 a 0,43 nas três vistas que ficam abaixo de 0,5.
A cabeça de frente caiu 0,09 com orelhas e barba maiores, mudança pedida pelo revisor.

**Teto do F1:** cada vista de referência contra a oposta espelhada, no lugar (vale para o que é simétrico; frente e costas do
pedestal têm desenhos diferentes):

| Item | frente x costas | modelo de frente | perfil x perfil | modelo esquerda / direita |
|---|---|---|---|---|
| coroa | 0,53 | 0,51 | 0,46 | 0,40 / 0,37 |
| cabeça | 0,31 | 0,40 | 0,51 | 0,49 / 0,37 |
| colar | 0,65 | 0,51 | 0,26 | 0,44 / 0,32 |
| tronco | 0,52 | 0,45 | 0,35 | 0,42 / 0,32 |
| cornija | 0,07 | 0,71 | 0,22 | 0,45 / 0,28 |
| paredes | 0,55 | 0,66 | 0,62 | 0,47 / 0,66 |
| friso | 0,74 | 0,45 | 0,59 | 0,71 / 0,68 |

Os dois perfis põem a mesma cornija a 10-12 px (0,25-0,3 m) de altura um do outro, então nenhum modelo único alcança 0,5 nos dois.
Nos perfis, coroa, colar, tronco e cornija têm teto abaixo do portão. Há espaço real, mas pouco explorado, em friso e tronco de frente,
paredes à esquerda e cabeça à direita. Três rodadas (10 a 12) sem ganho no portão: platô, regra 5.

**Decisão do usuário (2026-12-27):** F1 de linhas aceito como está (11 de 28 medidas em 0,5 ou mais). Estátua concluída.

## Desempenho
**Decisão do usuário:** FPS não conta ao modelar peça isolada; `bench` e `fps_min` saíram dos nove `validate.<peca>.json` do projeto.
Medir quando a estátua entrar no templo. Registro do que foi medido antes disso:

O `--full` marcou **6,6 FPS e reprovou**, mas a Ísis, sem mudança e com 24,2 FPS ontem, marcou os mesmos 6,6 no mesmo momento. Causa:
sincronia vertical com a janela oculta, quadro de 154 ms com GPU em 34 ms e a placa quase parada (210 a 750 MHz). Repetido
mais tarde: 6,6 de novo nas duas cenas. Com
`--disable-vsync`: Osíris 24,2 FPS (trava em 24), 1% lento 23,7, GPU 13,4 ms (medido na rodada 10; a 11 tem a mesma contagem de triângulos); Ísis 24,2 / 23,7 / 14,9 ms.

## Aprendizados
- Relevo pelo sombreado (`relief_trace.py`) com variação total em vez de sulcos nas linhas Canny.
- Linhas do pedestal deslocadas cada vez mais para a base são perspectiva da câmera, não forma.
- Campo de deformação com corte seco (`y < -0.5`) vira linha vertical na pele: terminar sempre com `smooth`.
- Separar braço e costelas por atributo de vértice antes de dobrar a pele quebrada.
- Peça pequena feita de tubos lê como cano dobrado; um campo de altura dentro de um contorno lê como pedra entalhada.
- FPS baixo: medir uma cena conhecida no mesmo momento antes de cortar triângulos.

## Pendências
- Glifos das paredes ainda leem como barras em alguns trechos; caneluras da cornija rasas; leques do friso curtos.
- Placa traseira do toucado reta e dura; células do colar finas e inclinadas perto da barba.
- Medir FPS no templo quando esta estátua entrar nele (com janela oculta, a sincronia vertical pode dar leitura falsa de 6-7 FPS).
- Trocar o Osíris do templo por esta estátua, como previsto para as outras peças isoladas.

## Junção com a Ísis na main (2026-12-27)
- Pedestais da Ísis e do Osíris refeitos com o `blender_chip_edges.py` unificado: arquivos idênticos byte a byte.
- `--tele=<altura>,<fov>`: a sombra não esmaece mais no fim do alcance (`directional_shadow_fade_start` = 1), o que vale também para Ísis e Hórus.
  Ísis em pedra: IoU 0,94, SSIM 0,53 para 0,52, dE do pedestal 3,0 para 4,6; dentro dos limites. Osíris em pedra: igual, dentro dos limites.
- Ísis em clay reprova em SSIM (0,48 / 0,36 / 0,27 / 0,27) e em brancos estourados (8 a 12%). Já era assim com o `scene_base.gd` anterior
  (0,50 / 0,34 / 0,27 / 0,28 e 11 a 14%), não veio da junção. Hórus não foi revalidado.
