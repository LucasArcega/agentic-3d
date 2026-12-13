# 2026-12-11 — Hórus isolado contra as vistas 4K, só offline (Sculta + MPFB + Blender)

Objetivo: `horus_statue.tscn` igual às quatro vistas de `360/horus/` (meta de silhueta 0,90 por vista), sem serviço
de IA nem malha baixada. Fluxo por etapas (`.claude/rules/staged-match.md`): forma em `--clay`, um item por vez, maior
erro primeiro; antes de qualquer cor ou relevo, conferência por membro no blend 50% de cada vista.

## Leitura da forma nas quatro vistas (antes de qualquer geometria)

Medida por faixa de altura nas vistas `hi` (160 px/m; script de corridas de máscara, fundo por distância de cor > 40).
Coordenadas Sculta: x = esquerda da figura, −y = frente, z = altura a partir da base do pedestal.
`left` (giro 90, `Perfil_Direito`) mostra o lado **direito** da figura (braço caído perto, braço erguido atrás);
`right` (giro 270) mostra o lado esquerdo (braço erguido perto). As quatro vistas são coerentes nisso.

Massas, de baixo para cima:
1. **Pedestal** quase quadrado: rodapé z 0–0,45 (meia-largura 2,53 × meia-profundidade 2,50), bloco z 0,5–1,6
   (2,38 × 2,30, afinando 0,05 para cima), cornija z 1,6–1,95 (2,37 × 2,27), topo z ≈ 2,1 com chanfro. Friso de
   procissão (duas figuras ajoelhadas, duas de pé, ankh no centro, quadros de glifo nas pontas) **igual nas quatro
   faces**. O modelo atual é ~0,3 m menor de cada lado e 0,25 m mais baixo (topo 1,85).
2. **Pilar dorsal** (não existe no modelo): laje atrás da figura, do topo do pedestal até encostar na peruca
   (z ≈ 10,5). Face de trás em y ≈ +1,69 (z 2,1) → +1,45 (z 9–10). Seção em trapézio: larga atrás das pernas
   (meia-largura ~1,5 vista de frente, aparece por fora das pernas de z 2,2 a 6) e estreita atrás (meia-largura 0,75
   em z 3 → 0,35 em z 7 na vista de costas, onde some sob o saiote). Na vista de costas o pilar fica **entre** as
   panturrilhas e acaba sob o saiote; nos perfis sobe até a peruca (desenho incoerente entre vistas; a silhueta manda
   nos perfis).
3. **Pernas** retas, pés paralelos para a frente; dedos ~1,3–1,6 m à frente do centro.
4. **Saiote** de penas em camadas, cinto em z ≈ 9,0–9,3 com disco no centro; barra lateral em z ≈ 5,6, avental
   frontal até z ≈ 4,7. De perfil o saiote cai reto e o avental sobressai na frente.
5. **Tronco** nu, ombros largos (±1,9 com deltoide em z 11), colar largo e ankh no peito.
6. **Braço direito (−x) caído**: de frente, x −1,3…−2,2 de z 10 a 6; mão aberta junto à coxa em z 7,3–5,9. De perfil
   (`left`) cai quase vertical, mão ~0,3 m atrás do centro, sobre a lateral do saiote.
7. **Braço esquerdo (+x) erguido**: braço sobe do ombro (x ≈ 1,6, z ≈ 11) para fora e para baixo até o cotovelo
   (x ≈ 2,15, z ≈ 9,5) e **à frente** do tronco (≈ 1,1 m); antebraço sobe para fora e para a frente até o punho
   (x ≈ 2,45, y ≈ −1,6, z ≈ 11,2); mão aberta, palma para cima, ponta dos dedos em x ≈ 3,1–3,4, y ≈ −2,3, z ≈ 12,5
   (altura do bico). As duas vistas de perfil discordam 0,7 m na frente da mão (1,98 × 2,66): média usada.
   Modelo atual: cotovelo em y +0,15 e punho em y −0,4, ou seja ~1,2 m atrás do desenho (o "braço fora do lugar").
8. **Cabeça de falcão** com bico curvo (ponta ~1,1 m à frente em z ≈ 12,8), olho grande, orelha humana; **peruca**
   nemes listrada horizontalmente, lapelas na frente até z ≈ 10,4, nas costas um bloco listrado até z ≈ 10,5.
9. **Coroa** (pschent): faixa em z 13,0–13,6, bulbo afunilado até z ≈ 15,2 com bola no topo (z ≈ 15,7), atrás;
   uraeus na frente que sobe numa haste em espiral até z ≈ 15,7, à frente da bola.

Deriva do desenho (limite do instrumento): nos dois perfis a figura e o pilar estão deslocados ±0,2 m em sentidos
opostos em relação ao pedestal (dedos 1,31 × 1,61 m; pilar atrás 1,91 × 1,48 m). Com a média, cada perfil fica
~8 px (40 px/m) fora numa faixa vertical inteira: o teto de IoU nos perfis deve ficar abaixo do de frente/costas.

## Caixas dos itens (`horus_statue.match.json`) contra os recortes novos
Conferidas desenhando as caixas sobre as quatro referências: o pedestal cortava a cornija (caixa começava em z 1,84;
o topo é 2,1), as pernas idem; a peruca cortava a nuca nos perfis (±1,6 → ±1,8 m); torso e saiote se sobrepunham no
cinto. Não havia caixa para o braço erguido (fora de todas nas quatro vistas) nem para o pilar. Novo:
`items_by_shot` no match spec (`tools/validate.py`): caixas que mudam de lugar entre vistas — `arm_l` (4 vistas),
`arm_r` (frente/costas; nos perfis fica dentro da figura), `pillar` (costas e perfis). Mudar caixas muda a base:
`v4k_r0` é o mesmo modelo do `std_0` medido com as caixas novas.

## Rodadas
| rodada | mudança | IoU f/e/c/d | itens (silhueta f/e/c/d) |
|---|---|---|---|
| std_0 | linha de base (peças da prancha antiga) | 0,83/0,72/0,84/0,73 | caixas antigas |
| v4k_r0 | mesmo modelo, caixas novas | 0,83/0,72/0,84/0,73 | arm_l 0,37/0,22/0,36/0,28; pillar –/0,57/0,99/0,69; torso 0,88/0,69/0,87/0,62; head_wig 0,87/0,67/0,87/0,70; pedestal 0,85/0,78/0,84/0,75 |
| v4k_r1 | pilar dorsal (loft em trapézio no `horus_statue_pedestal_gen.py`) | 0,85/0,81/0,84/0,77 | pillar –/0,93/0,99/0,88; torso –/0,85/–/0,74; kilt –/0,95/–/0,90; legs 0,96/0,90/0,93/0,81; resto igual |
| v4k_r2 | braço esquerdo: `elbow_l` (2,0, 0,15, 9,45) → (2,08, −1,0, 9,65), `wrist_l` (2,8, −0,4, 11,2) → (2,5, −1,45, 11,4), `hand_l` [−15,0,0] → [−40,20,5] (palma para cima, dedos para fora e à frente; escolhido pela caixa do corpo contra a ponta dos dedos medida) | 0,87/0,81/0,87/0,79 | arm_l 0,37/0,22/0,36/0,28 → 0,68/0,45/0,74/0,55; torso 0,91/0,83/0,90/0,84; head_wig –/0,71/–/0,75 |

Conferência por membro depois da r2 (sobreposição em duas cores, `dual.py`: ciano = só referência, vermelho = só
render; o blend 50% do `_vs_ref.png` não serve em clay, o render claro some sobre o fundo claro): de frente e de costas
braço erguido, mão, braço caído e cabeça coincidem; nos perfis a mão do render fica entre as duas mãos desenhadas
(a referência discorda 0,7 m entre perfis). A nuca da peruca nos perfis é o maior vão (ciano atrás da cabeça até
z ≈ 10,5), depois coroa e pedestal.
Efeito colateral: as seções do tronco (`horus_statue_body.sections.json`) ganharam até +0,18 m em +x entre z 9,75 e
11,25 (o ombro erguido entra na faixa); o gerador de acessórios não foi rodado de novo nesta rodada.

| rodada | mudança | IoU f/e/c/d | itens (silhueta f/e/c/d) |
|---|---|---|---|
| v4k_r3 | pedestal no tamanho medido (rodapé 0–0,45 a 2,53 × 2,50; bloco 2,38 × 2,30; laje até z 2,05; painéis z 0,62–1,48; falcão recentrado) | 0,88/0,84/0,87/0,82 | pedestal 0,86/0,78/0,85/0,75 → 0,91/0,90/0,92/0,90; legs 0,97/0,91/0,93/0,83 |
| v4k_r4 | nuca da peruca (`HOOD`): mesma frente, traseira na média dos perfis (+1,64 em z 10,6–11,2 → +1,25 sob a coroa), têmporas ±0,95 | 0,88/0,86/0,88/0,84 | head_wig 0,87/0,71/0,87/0,75 → 0,89/0,84/0,89/0,84; torso 0,91/0,88/0,90/0,88 (colar seguiu as seções novas); F1 da peruca de costas 0,29 → 0,16 (mechas verticais × faixas horizontais da referência: etapa 2) |
| v4k_r5 | cabeça e peruca pela leitura em grade métrica das vistas `hi`: nemes em sino cortado atrás da orelha (frente y +0,40 em z 13 → +0,20 em 12), laterais terminando em z 11,9, aba traseira ±0,75 até 10,75, duas abas da frente (x ±0,50–0,80, y −0,30, z 12,35 → 11,2); faixas horizontais no lugar das mechas verticais; orelhas e bico na altura medida (z 12,55–12,95, ponta y −1,1; antes descia a 12,16) no `horus_statue_head.sculpt.json`; **barba postiça** (z 12,4 → 11,3, r 0,13), que faltava | 0,88/0,86/0,87/0,83 | head_wig 0,89/0,84/0,89/0,84 → 0,86/0,84/0,87/0,81 (piorou); torso 0,91/0,86/0,90/0,85; F1 da peruca de costas 0,16 → 0,27 |
| v4k_r6 | traseira da peruca pelas corridas da máscara (média dos perfis, não a leitura a olho na grade, que dava ~0,12 m a mais em z 11–12 e a menos sob a coroa); aba descendo até o topo do pilar (z 10,45; havia vão de 10,5 a 10,75) | 0,88/0,86/0,87/0,84 | head_wig 0,86/0,85/0,87/0,86 (perfis acima da r4, frente/costas abaixo); torso 0,91/0,88/0,90/0,89; F1 da peruca de costas 0,31 |

Por que a frente e as costas caíram na r5/r6: nas corridas da máscara por faixa (`rows.py`), em z 11,5–11,9 a
referência tem os **ombros** a ±1,1–1,65, e o corpo MPFB só começa a alargar em z ≈ 11,3 (junta do ombro em z 11,0).
A peruca antiga (±0,95 descendo reta até 10,6) fazia papel de ombro. Com a peruca na forma da referência, o erro do
ombro aparece no item da cabeça (a caixa vai de z 10,44 a 13,2). Próximo item: torso, subir `shoulder_l/r` (e
pescoço) ~0,35 m.

| rodada | mudança | IoU f/e/c/d | itens (silhueta f/e/c/d) |
|---|---|---|---|
| v4k_r7 | torso: `shoulder_l/r` z 11,0 → 11,3, `neck` 11,35 → 11,6 | 0,88/0,87/0,88/0,84 | head_wig 0,91/0,85/0,92/0,86; torso 0,90/0,91/0,90/0,86; arm_l 0,68/0,47/0,74/0,54 → 0,60/0,50/0,64/0,51 (cotovelo subiu, mão girou para fora +0,15) |
| v4k_r8 | torso: ombros 11,45, pescoço 11,7 | 0,88/0,87/0,88/0,84 | head_wig 0,92/0,86/0,93/0,86; torso 0,89/0,92/0,90/0,85 (sem ganho: a junta da clavícula sobe, o topo do deltoide quase não alarga, ±1,57/1,68 contra ±1,73 em z 11,4); arm_l 0,56/0,51/0,60/0,51 |
| v4k_r9 | braço erguido: `elbow_l` z 9,65 → 9,45, `hand_l` [−35,30,−15] (caixa com `subdiv` 0: x 3,38, z 12,74) | 0,88/0,87/0,88/0,84 | arm_l 0,61/0,52/0,64/0,51; o vértice mais baixo do braço ficou em z 9,67 (na r6, 9,52) |
| v4k_r10 | `elbow_l` (2,2, −0,8, 9,0), `hand_l` [−20,40,0] (vértice mais baixo 9,51; mão por faixas 12,0/12,4/12,7) | 0,88/0,87/0,88/0,83 | arm_l 0,61/0,55/0,67/0,44 (sem ganho); torso 0,89/0,94/0,89/0,82; head_wig 0,92/0,87/0,93/0,85 |

Por que o braço não volta: com o ombro 0,45 m mais alto o cotovelo dobra mais (~114° → ~126°) e a pele do MPFB
(skinning linear) se fecha na dobra. Baixar a junta não baixa a pele na mesma medida: junta 9,65 → vértice 9,52 (r6);
junta 9,45 → 9,67; junta 9,0 → 9,51. Medido com um script de Blender que lê o `.glb` (vértice mais baixo e extremos
por faixa do braço), ~10 s por teste com `subdiv` 0. Duas rodadas no braço (r9 com ganho pequeno, r10 sem):
troca de alavanca no próximo passo.

Revisor (Opus, comparador, `head_wig_pair` dos dois perfis da r3), o que falta na peruca e na cabeça:
- o nemes é um **sino**: frente começa **atrás da orelha** (no render cobre orelha e bochecha, ~0,75 H à frente);
  borda de baixo em **arco sobre o ombro** (deltoide à mostra de perfil; no render a peruca desce reta até z ≈ 10,6
  e esconde o ombro); traseira inclina ~25° para fora ao descer;
- orelha ausente (coberta);
- bico ~2× mais alto que o desenhado (dorso ~0,3 H mais baixo, ponta ~0,2 H mais alta; a ponta na horizontal bate);
- olho ~0,3 H baixo no perfil esquerdo.
Prints: `build/validate/divine_triad/validate.horus_statue/v4k_r4/front_3q.png` e `dual4.png`.

## Aprendizados (levados para regra e docs)
- **Caixas dos itens se conferem desenhando-as sobre todas as vistas quando a referência muda.** Peça fora de todas
  as caixas (braço erguido) não aparece na tabela Items; o pior item da r0 (braço, 0,22–0,37) estava invisível.
  `items_by_shot` no match spec para o que muda de lugar entre vistas.
- **Medir a referência por faixa de altura (corridas da máscara a 0,1–0,5 m nas vistas `hi`) dá o número de cada
  junta e cada massa**: pilar dorsal +0,09 no perfil numa rodada; pedestal, peruca e braço uma rodada cada.
- **Em clay, o blend 50% não serve para conferir membros** (render claro sobre fundo claro some). O `validate.py`
  agora grava `<shot>_desktop_dual.png`: ciano = só referência, vermelho = só render.
- **Mão do MPFB por caixa**: `pose.hand_<l|r>` escolhido rodando o `blender_figure.py` com `subdiv` 0 (~15 s) e lendo
  a caixa do corpo contra a ponta dos dedos medida (x máx, y mín, z máx); 12 variações em 3 minutos.
- **Deriva entre perfis limita o IoU dos perfis**: a figura e o pilar estão ±0,2 m deslocados em sentidos opostos
  nos dois perfis e a mão erguida discorda 0,7 m. Com a média, perfil fica abaixo de frente/costas por construção.
- **Peça que esconde o erro da vizinha:** corrigir a forma de uma peça pode baixar o IoU do item até a vizinha ser
  corrigida (peruca reta do Hórus fazia papel de ombro alto). Antes de chamar a rodada de "sem ganho", comparar as
  corridas da máscara por faixa (referência × render antes × depois) e ver de quem é o vão.
- **Medida a olho na grade métrica mede mal o contorno** (~0,1 m de erro na nuca); a grade serve para ler o que é o
  quê (orelha, barba, abas), o número vem das corridas da máscara.
- **Junta da clavícula não faz ombro largo:** subir `shoulder_l/r` 0,45 m subiu o topo do ombro ~0,15 m e quase não
  alargou o deltoide; ombro alto e largo pede outra alavanca (alvo de músculo do ombro, escala do braço, ou forma).
- **Cotovelo muito dobrado no MPFB fecha a pele:** acima de ~120° de flexão, baixar a junta do cotovelo não baixa a
  malha. Meça a malha (vértice mais baixo, extremos por faixa) com `subdiv` 0 antes de rodar o `validate.py`.

## Ferramentas novas (depois da r10)
- Pesquisa (agente, GitHub/HN/blogs; Reddit bloqueado para as ferramentas): nenhuma skill ou MCP de Claude+Blender
  esculpe forma orgânica sem janela; o que serve são deformadores do Blender (Corrective Smooth, Preserve Volume) e um
  passo de ajuste da malha às silhuetas das vistas (NumPy, ou Mitsuba 3 / `largesteps`, BSD). Candidatos: naver/anny
  (corpo MPFB CC0 diferenciável), cabelo procedural nativo para mechas.
- Usuário autorizou o Blender 5.x: 5.3.1 portátil em `C:\Users\lucas\Apps\blender-5.3.1-windows-x64` (zip oficial,
  SHA-256 conferido, config em `portable/`) com o complemento MCP do Blender Lab. Conector `Blender` ligado (precisa
  `--online-mode`). Teste: `sculpt.brush_stroke` por script com janela moveu 314 vértices numa esfera (Draw, até
  0,65 m). Detalhes em `docs/pipeline.md`.

## Rodada a pincel (Blender 5.3 com janela)
| rodada | mudança | IoU f/e/c/d | itens (silhueta f/e/c/d) |
|---|---|---|---|
| v4k_r11 | Grab na vista frontal ortográfica, só o antebraço livre (máscara por segmento cotovelo→pulso, peso 1 até 60%, 0,4 no pulso, 0 a 0,35 m acima do cotovelo), +0,20 m em x, queda constante, raio 1,6 m; medido nas corridas da máscara (lado de fora 0,13–0,21 m para dentro em z 9,5–10,8) | 0,89/0,87/0,89/0,83 | arm_l 0,61/0,55/0,67/0,44 → 0,68/0,55/0,76/0,44; resto igual |

- Primeira tentativa da r11 deu 0,83/0,82/0,85/0,80 com todos os itens caindo: o Blender renomeou o material para
  `sandstone_fine.001` ao reimportar a malha, a `MaterialLibrary` não reconheceu e o corpo saiu branco (some no fundo
  claro). Corrigido o nome, a forma era a mesma.
- O `size` de cada ponto do traço é ignorado: o raio vem do pincel (`brush.size` e `unified_paint_settings.size` em
  px, convertido do raio em m na vista).
- O traço virou `horus_statue_body.brush.json` + `tools/blender_brush.py`; replay a partir do glb do
  `blender_figure.py` dá a mesma malha da sessão interativa (diferença 0 em 40.761 vértices) e não reaplica.
- Ainda falta: lado de dentro do cotovelo (z 9,6–9,8, render 1,45–1,60 contra 1,62–1,82) e os perfis do braço (o
  Grab frontal não mexe em y).
| v4k_r12 | mais 5 traços: lado de dentro do cotovelo (Grab mascarado só no lado de dentro do antebraço, `side` + `box`), dedos para cima e para fora, polegar para fora, borda do mindinho e uma ponta para dentro (máscaras de caixa) | 0,89/0,87/0,89/0,83 | arm_l 0,74/0,55/0,77/0,43; deixou um espeto fino na mão (ponta de dedo esticada por máscara de borda curta) |

- Sessão ao vivo × replay diferiram até 0,38 m: o meu traço ao vivo não fixava a rotação da vista e a janela estava
  inclinada. O replay (vista frontal exata) é o correto; a ferramenta sempre fixa a vista.

## Corpo com proporção ajustada (o gerador, não o pincel)
O usuário achou o corpo ruim. Diagnóstico medindo osso em repouso × distância entre alvos (escala 6,6):
- `neck` puxava a ponta do `spine_03` (meio do peito) de z 9,98 para 11,7: peito esticado 2,9× na vertical, de onde
  vinham o peito caído e o pescoço sumido.
- Ombro natural em z 10,67 contra 11,45: a clavícula girava para cima e o ombro ficava encolhido, não largo.
- Braço 1,80 contra 2,77; antebraço 1,97 contra 2,13 (média dos lados).

`tools/blender_figure.py` ganhou `fit` (pesos dos alvos de medida do MPFB achados por sondagem linear: tronco,
largura dos ombros, braço, antebraço, coxa, canela; simétrico) e `deform` (preservar volume + suavização corretiva
nas juntas dos braços). Com `fit`, `neck` não estica mais o `spine_03`.

| rodada | mudança | IoU f/e/c/d | itens (silhueta f/e/c/d) |
|---|---|---|---|
| v4k_r13 | `fit` + `deform`, sem os traços de pincel (medidos no corpo antigo) e sem escala 1,08 no braço | 0,89/0,88/0,89/0,84 | torso 0,94/0,93/0,93/0,84; head_wig 0,95/0,87/0,94/0,86; legs 0,97/0,93/0,93/0,85; arm_l 0,60/0,54/0,66/0,46; arm_r 0,71/-/0,75/- |
| v4k_r14 | escala 1,08 de volta no braço (espessura e tamanho da mão), antebraços mais grossos pelos alvos | 0,89/0,87/0,88/0,84 | torso 0,94/0,90/0,92/0,87; arm_l 0,62/0,48/0,65/0,48; arm_r 0,75/-/0,70/- |

- O MPFB para o alvo em peso 1 (1,5 e 2 dão a mesma malha): o braço chega a 2,26 de 2,77 e o resto é esticado pela pose.
- Os alvos por lado `arms/<l|r>-upperarm-scale-vert` não mudam o comprimento do osso (braço em A); o que muda é
  `arms/measure-upperarm-length` (os dois braços).
- Braço baixo da r14 bate com a referência em espessura em toda a altura (diferença ≤ 0,1 m de frente).
- Falta: mão erguida ~0,4 m baixa e cotovelo pendendo (pose), aba solta no toco do pescoço (coberta pela peruca),
  corpo liso sem a musculatura da referência (etapa de entalhe). Traços de pincel aposentados em
  `_retired_strokes` do `brush.json`.

### Corpo atlético (2026-12-12)

| rodada | mudança | IoU f/e/c/d | itens |
|---|---|---|---|
| v4k_r15 | macros músculo 0,8→1,0 e peso 0,6→0,4; peitoral 0,4→0,8, dorsal 0,5→0,7, `stomach-tone` 0,6→1,0, `legs/<l\|r>-upper/lowerleg-muscle-incr` 0,5 | 0,89/0,87/0,88/0,84 | silhuetas iguais à r14 (±0,02; arm_r 0,75→0,71 de frente); linhas F1 de frente: torso 0,25→0,33, head_wig 0,41→0,46 |

- Peso baixo + músculo alto dá a definição que a malha do MPFB permite (peito, sulco do abdômen, quadríceps,
  panturrilha) sem mudar a silhueta. Gomos do abdômen e sulcos finos o MakeHuman faz por mapa de relevo, que some no
  material de arenito: o resto é entalhe.
- Estado r14 guardado no scratchpad da sessão (`r14/`).

