# Ísis isolada: início do modelo, 22/12/2026

Pedido: começar o modelo da Ísis contra as quatro vistas 4K de `360/isis/`. Etapas 1 e 2 (forma em clay).

## O que existe
- Corpo MPFB `modelos/isis_statue_body.body.json`; `modelos/isis_statue_gen.py` (Blender) faz saia, faixa sob o busto, colar,
  braceletes, peruca, coroa e joias; pedestal em Sculta (`isis_statue_pedestal_gen.py`).
- Cena `isis_statue.tscn`, `validate.isis_statue.json` (clay, 4 vistas + 3/4), `validate.isis_statue_stone.json`,
  alvos `isis_statue` e `isis_statue_pedestal` no `build.json`.
- Decisão do usuário: busto nu, como na referência (escultura clássica); fica só a faixa fina sob o busto. O corpete das
  rodadas 1 a 5 saiu.
- Friso do pedestal: `modelos/isis_statue_frieze_gen.py` (4 faces, `tools/relief_panel.py`), alvo `isis_statue_frieze`.

## Rodadas (IoU da silhueta: frente / esquerda / costas / direita)
Prévias no Blender, sem pedestal: c3 0,897 / 0,815 / 0,788 / 0,838; c5 0,897 / 0,836 / 0,798 / 0,848; c6 0,896 / 0,838 / 0,799 / 0,852.

`validate.py` em clay:

| Rodada | Mudança | IoU | F1 frente: coroa / peruca / tronco / saia / braço erguido |
|---|---|---|---|
| 1 | primeira no Godot | 0,89 / 0,86 / 0,82 / 0,86 | 0,36 / 0,48 / 0,36 / 0,38 / 0,13 |
| 2 | sem LOD automático, forro da saia, cotovelo | 0,91 / 0,86 / 0,81 / 0,86 | 0,31 / 0,50 / 0,33 / 0,42 / 0,46 |
| 3 | braceletes na posição nova do braço | 0,91 / 0,86 / 0,81 / 0,86 | braço 0,38 |
| 4 | `mesh_normal`, dedos juntos, joelho, cós | 0,91 / 0,87 / 0,81 / 0,87 | 0,44 / 0,61 / 0,49 / 0,49 / 0,22 |
| 5 | joelho mais suave | 0,91 / 0,87 / 0,81 / 0,87 | 0,43 / 0,60 / 0,49 / 0,49 / 0,21 |
| 6 | sem corpete; lombar, cintura, glúteo, busto, sulco da coluna, cós em V | 0,91 / 0,87 / 0,81 / 0,87 | 0,43 / 0,58 / 0,51 / 0,55 / 0,29 |
| 7 | tranças torcidas, ranhuras do colar, coroa e braceletes, cós no corpo | 0,91 / 0,86 / 0,81 / 0,87 | 0,44 / 0,58 / 0,55 / 0,54 / 0,21 |
| 8 | orelhas, palmas, pregas da canela; friso sem cobrir os cartuchos | 0,90 / 0,86 / 0,81 / 0,87 | peruca 0,61, saia 0,53, braço 0,22 |
| 9 | mão pendente de lado, dedos em concha, cabeça nivelada | 0,91 / 0,86 / 0,81 / 0,86 | peruca 0,62, saia 0,50, braço 0,20 |
| 10 | palma erguida virada para a frente, chifres lisos | 0,91 / 0,87 / 0,81 / 0,86 | coroa 0,49, braço 0,23 |
| 11 | rosto 0,14 mais alto e 0,08 à frente, olhos maiores com pálpebra, íris e pupila, sobrancelhas, orelhas abertas; coroa 0,13 mais baixa, faixa canelada, naja nova, raízes das tranças dentro da coroa | 0,91 / 0,87 / 0,81 / 0,86 | coroa 0,62, peruca 0,66 |

Rodada 11: de frente a coroa foi de 0,49 para 0,62 e a peruca de 0,62 para 0,66; de costas caíram (coroa 0,41 para 0,28,
peruca 0,43 para 0,34), porque a coroa segue agora a altura das vistas de frente e perfil.

Teto das referências: a frente contra as costas espelhadas dá IoU 0,80 (0,854 com o melhor deslocamento); um perfil
contra o outro, 0,80 (0,875). As costas em 0,81 estão nesse limite. Na rodada 4 a mão ficou mais parecida a olho e o
F1 do braço caiu (0,38 para 0,22); a saia no perfil esquerdo caiu de 0,38 para 0,32.

Rodada 12 (luz, etapa 5): preset novo `shared/studio_sheet_soft.tscn` (chave 1,42, preenchimento 0,7, ambiente 0,80, SSAO
2,6), `TINT_MUL` (0,79, 0,69, 1,12), poeira mais pálida, `edge_wear` 0,4. Antes e depois: brilho estourado de frente 12,2%
para 0,1%, retrato 21,4% para 0,8%; SSIM 0,36 para 0,40; dE passa. 24,2 FPS (trava em 24), 1% lento 23,6, GPU 11,8 ms. Só o
SSIM reprova. `cast_max` e `chroma_mid_max` foram de 48 para 60: o 48 tinha vindo do Hórus, e as quatro vistas da Ísis
medem 53,5 a 59,4.

Rodada 13 (pedestal): quinas e arestas lascadas por `tools/blender_chip_edges.py` (`modelos/isis_statue_pedestal.chips.json`,
alvo `isis_statue_pedestal_worn`), rodapé entre plinto e friso. A cena carrega só `gerado/isis_statue_pedestal_worn.glb`
(346 mil triângulos). Pedestal em clay, frente / esquerda / costas / direita: silhueta 0,97 / 0,99 / 0,94 / 0,95, linhas
0,50 / 0,52 / 0,47 / 0,55 (sem medida anterior registrada). Estátua igual. 24,2 FPS, 1% lento 23,2, GPU 5,9 ms.

Rodada 14 (braço erguido e saia). Clay, frente / esquerda / costas / direita, antes -> depois:

| medida | frente | esquerda | costas | direita |
|---|---|---|---|---|
| silhueta da estátua | 0,91 -> 0,91 | 0,87 -> 0,87 | 0,81 -> 0,82 | 0,86 -> 0,86 |
| braço erguido, silhueta | 0,68 -> 0,73 | 0,77 -> 0,83 | 0,38 -> 0,51 | 0,51 -> 0,52 |
| braço erguido, linhas F1 | 0,23 -> 0,45 | 0,00 -> 0,12 | 0,00 -> 0,13 | 0,21 -> 0,14 |
| saia, linhas F1 | 0,51 -> 0,54 | 0,32 -> 0,29 | 0,38 -> 0,41 | 0,41 -> 0,43 |

Mão com dedos juntos e polegar deitado sobre a palma (`aim` novo no `blender_figure.py`), cotovelo e punho mais para fora,
antebraço mais grosso (`thicken`). Pregas da saia viraram curvas sobre o tecido (`FOLDS`, `on_cloth`) e ganharam pregas finas
entre as principais. Pedra: brilho e cor passam nas 6 vistas, SSIM 0,40 (igual); 24,2 FPS, 1% lento 23,4, GPU 13,5 ms.

Rodada 15 (coroa e peruca). Linhas F1 em clay, antes -> depois; "alinhado" é o F1 no melhor deslocamento do recorte:

| medida | frente | esquerda | costas | direita |
|---|---|---|---|---|
| coroa, no lugar | 0,62 -> 0,64 | 0,60 -> 0,56 | 0,28 -> 0,28 | 0,10 -> 0,08 |
| coroa, alinhada | 0,83 -> 0,86 | 0,64 -> 0,69 | 0,69 -> 0,78 | 0,60 -> 0,58 |
| peruca, no lugar | 0,64 -> 0,65 | 0,36 -> 0,36 | 0,34 -> 0,40 | 0,37 -> 0,38 |

Tranças em espinha de peixe com borla e pontas em arco, camada curta no alto, massa pendente mais estreita; pétalas de lótus na
faixa da coroa, anéis entalhados e curva para trás nos chifres, pino atrás do disco; o colar termina sob a peruca nas costas.
Silhueta da estátua igual (0,91 / 0,87 / 0,82 / 0,86). Pedra: brilho e cor passam nas 6 vistas, SSIM 0,40; 24,2 FPS, 1% lento
23,5, GPU 12,6 ms. `headdress` reduzido para 480 mil triângulos (antes 311 mil).

Rodadas 16 a 20 (23/12: mão pendente, tranças de perfil, saia, pés, pedestal, palma erguida). Clay, frente / esquerda /
costas / direita, rodada 15 -> final:

| medida | frente | esquerda | costas | direita |
|---|---|---|---|---|
| silhueta da estátua | 0,91 -> 0,91 | 0,87 -> 0,87 | 0,82 -> 0,82 | 0,86 -> 0,86 |
| peruca, linhas F1 | 0,65 -> 0,63 | 0,36 -> 0,43 | 0,40 -> 0,35 | 0,38 -> 0,42 |
| saia, linhas F1 | 0,54 -> 0,57 | 0,29 -> 0,27 | 0,41 -> 0,42 | 0,43 -> 0,46 |
| braço pendente, silhueta | 0,84 -> 0,86 | - | 0,73 -> 0,76 | 0,89 -> 0,89 |
| braço pendente, linhas F1 | 0,62 -> 0,58 | - | 0,23 -> 0,29 | 0,34 -> 0,41 |
| braço erguido, silhueta | 0,74 -> 0,72 | 0,83 -> 0,83 | 0,51 -> 0,49 | 0,52 -> 0,52 |
| braço erguido, linhas F1 | 0,45 -> 0,43 | 0,12 -> 0,00 | 0,13 -> 0,12 | 0,15 -> 0,15 |
| pedestal, linhas F1 | 0,50 -> 0,48 | 0,53 -> 0,43 | 0,47 -> 0,50 | 0,57 -> 0,48 |

A olho ficaram mais perto da prancha a mão pendente, as tranças que saem da testa, as pregas, a barra em arco sobre os pés e o
friso (cães, lótus, cartuchos em arco, folhas, rachaduras). Os números não acompanham em tudo: o F1 do pedestal caiu em três
faces e o do braço erguido não subiu. Na palma, três poses tentadas; ficou a que lê melhor nas quatro vistas.

Rodadas 21 a 23 (câmera de comparação, pedestal e saia). Todos os limites passam, em clay e em pedra:

| medida | rodada 20 | final | alvo |
|---|---|---|---|
| silhueta frente / esquerda / costas / direita | 0,91 / 0,87 / 0,82 / 0,86 | 0,94 / 0,89 / 0,85 / 0,90 | 0,85 |
| SSIM em pedra | 0,40 | 0,53 | 0,50 |
| pedestal, linhas F1 | 0,48 / 0,43 / 0,50 / 0,48 | 0,56 / 0,67 / 0,49 / 0,61 | - |
| FPS / 1% lento / GPU | 6,5 (medição errada) | 24,2 / 23,6 / 15,0 ms | 23 |

- Câmera: olhava 0,06 rad de cima com fov 5, mas as alturas foram lidas na prancha como vista reta. A base caía 10 px abaixo da
  referência e a silhueta não acusava, porque a faixa medida corta a base. Agora inclinação 0 e `--tele=16.5,1.5`. Só isso levou o
  SSIM a 0,48 e a frente a 0,93. **As medidas das rodadas 1 a 20 usam a câmera antiga: não comparar direto.**
- Pedestal na largura média das vistas opostas (plinto 5,44 x 5,78 m; era 5,12 x 5,56); saia afinada abaixo do joelho, onde
  passava das duas vistas em até 12 cm.
- Rodadas 24 e 25: dobras em V do perfil esquerdo redesenhadas (pontudas, saindo do joelho), F1 da saia 0,19 -> 0,25 à esquerda e
  0,52 -> 0,50 de frente; antebraço pendente 8 cm mais longo. Limites iguais (0,94 / 0,89 / 0,85 / 0,90, SSIM 0,53, 24,2 FPS).
- Tronco por números, de frente (z 8,9 a 12,6): largura a até 0,10 m da prancha, fora a linha em que o braço erguido se junta. Nos
  perfis e nas costas o braço cruza o contorno e as vistas discordam; cintura de perfil 1,25 m, entre 1,07 e 1,46.
- FPS: era o vsync com a tela apagada, não a cena. O castelo e o Hórus também davam 6,5. Triângulos no quadro 2,87 -> 3,40 milhões.
- A estátua não foi deslocada: 7 cm para a direita dela dariam 0,85 nas costas, com a frente caindo de 0,94 para 0,89.

## Aprendizados
- O Stretch-To também não encurta braço: mover `joints` não muda o comprimento. `pose_scale` com `[x, y, z]` (y = comprimento).
- Trecho de prega que passa de uma vista para a outra: as duas alturas têm que coincidir na emenda, senão faz zigue-zague.
- Nota que não sobe rodada após rodada: conferir a câmera antes de chamar de platô. Alinhar por faixa de altura (melhor
  deslocamento de cada oitavo da imagem) mostrou que só o pedestal estava fora, 0,2 m para baixo.
- F1 de linhas por item é instável: o do braço foi de 0,22 para 0,58 mudando só a saia. Usar para achar onde olhar, não como alvo.
- Várias pregas nascendo no mesmo ponto somam e viram calombo na silhueta: espalhar os inícios.
- Conferir a base da peça na imagem (linha z = 0), não só a silhueta: faixa cortada esconde deslocamento vertical.
- FPS igual em toda cena é a máquina: medir uma que não mudou. Com a tela apagada o vsync segura em ~6,5 FPS; o `validate.py`
  mede com `--disable-vsync` (a trava de 24 continua).
  Tempo de GPU só se compara com clock igual: a mesma versão deu 9,8 a 36,4 ms.
- A prancha não é registrada entre vistas: o eixo da coroa fica em x = +0,21 na frente e -0,08 nas costas (modelo em 0,15), e
  os dois perfis discordam uns 0,2 m em y. Com linha fina, isso derruba o F1 no lugar mesmo com a forma certa: comparar o
  F1 do melhor deslocamento antes de mexer na forma, e não deslocar a peça para agradar uma vista.
- Prega desenhada em duas vistas e somada na quina vira nó, mesmo com pesos complementares por normal. Resolvido com uma curva
  só por prega: os trechos de cada vista são projetados no tecido e unidos em (ângulo, altura); a distância é medida em 3D.
  Na emenda, a altura tem que ser a do mesmo ponto nas duas vistas (x da frente e u do perfil da elipse da seção).
- Pontos da curva arredondados para a grade deixam a prega serrilhada: interpolar bilinear.
- Mão: ler nas vistas a direção de cada osso e usar `aim` em vez de tentar ângulos de Euler; o polegar saiu em 3 rodadas.
- Lasca que cruza várias peças: deslocar os vértices por um campo que só depende da posição no mundo (parabolóide na
  aresta); laje, folhas de relevo e quina continuam juntas sem booleana. Peça lisa precisa de voxel remesh antes.
- `loft` do Sculta corta um canto do retângulo (18 cm em +x, frente; estava no plinto e na laje desde a rodada 1):
  `add(box, sweep(..., scale_end))` mantém os quatro.
- Ruído proporcional à profundidade da lasca vira espinho nas quebras grandes: limitar em ~2 cm.
- O shader triplanar montava a normal nos eixos do mundo e facetava superfície curva: o disco parecia um cubo e o
  rosto perdia os planos. `mesh_normal = 1` corrige (padrão 0, os outros projetos não mudam).
- LOD automático do import facetava a estátua à distância da validação: `generate_lods=false` nos `.import` dela.
- `0deg` do `FIGURE_BONES` na mão posada é o polegar, não a palma. Rotação z nas `*_01` abre ou fecha os dedos.
- O Stretch-To não alonga panturrilha nem pescoço; pés e cabeça são corrigidos em `load_body`.
- Mudou `joints`, atualize `LIMBS` no gerador, senão os braceletes ficam no lugar antigo.
- Perfil com o braço na frente das costas não mede a lombar: a média dos dois perfis achatou a curva (0,28 m, contra
  0,58 m no `Perfil_Direito`).
- `spall_amount` do arenito vira mancha quadrada em rosto: 0 na estátua.
- Folhas de relevo que se encontram na quina: `skirt = -1,5 × depth`, senão a borda de uma cobre a face vizinha.
- Mão erguida: medir o eixo com `FIGURE_BONES` e corrigir duas vezes; uma só não chega ao alvo (suavização das juntas).
- `keep_eyes` traz junto as cartelas de cílios do MPFB (ilhas de menos de 300 vértices): viram um risco branco sob o
  olho. `carve_face` remove.
- Rosto a partir da referência: sobrepor grade em metros nas duas imagens (frente e perfil) e corrigir a altura dos olhos,
  nariz e boca antes de entalhar.
- Subdividir a malha para entalhe fino mantém as facetas antigas e aparece como ondulação na luz rasante: suavizar os
  vértices novos antes do entalhe (`refine`).
- Brilho estourado com a mediana certa é contraste demais, não exposição: comparar percentis (5/25/50/75/95) por canal da
  prancha e do render e mexer na razão chave/ambiente antes do tint.
- Luz suave esconde linha de entalhe: em clay o F1 da coroa caía de 0,62 para 0,43 sem mudar a forma. `isis_statue.gd` usa
  a prancha dura e o tint antigo (`TINT_MUL_CLAY`) com `--clay`; em pedra, a suave. O modo clay mantém o tint, e só
  mudar a cor já levava o F1 da coroa de 0,62 para 0,49.
- Pontilhado em sombra pequena era a penumbra da chave (`light_angular_distance` 2): 0 no preset suave.

## Pendências
1. Conferir o tronco a olho na cena (o agente não abre esse print: filtro de imagem).
2. Hórus (tarefa à parte): a câmera corrigida foi aplicada em `validate.horus_statue.json`, `_stone` e `_relief`; o modelo não mudou.
   Silhueta 0,91 / 0,88 / 0,89 / 0,83 -> 0,93 / 0,90 / 0,92 / 0,85 (alvo 0,90); cor de frente dE 13,0 -> 8,5 (passa). Ainda reprovam o
   perfil direito e o SSIM (0,30 a 0,45, alvo 0,50): falta forma. As notas antigas do Hórus usam a câmera antiga.
3. Sem ação prevista, as vistas da prancha discordam: braço erguido (cotovelo a 1,60 m do eixo na frente e 1,90 m nas costas) e
   coroa de costas e à direita.
