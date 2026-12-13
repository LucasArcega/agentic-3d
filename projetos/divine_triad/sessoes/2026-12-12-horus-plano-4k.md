# 2026-12-12 · Plano do Hórus refeito a partir das vistas 4K

## O que foi feito
- Princípios de modelagem 1–33 (seis vídeos de referência) registrados em `docs/sculta.md` / `docs/en/sculta.md`, e
  os de luz externa em `docs/ambiente-e-luz.md` (commit `e60972b`).
- `modelos/horus_statue.plano.json` + `.plano.md` refeitos do zero a partir das quatro vistas `.hi` (160 px/m):
  24 partes em 4 modelos (`horus_statue_pedestal`, `_body`, `_head`, `horus_statue`), câmera quase ortográfica,
  `plan_check` 0 erros (13 avisos: peças da figura presas por contato), IoU médio 0,99, `plan_blockout` GATE: PASS.
- Ordem de construção (§8) aplicando os princípios: pose cedo, `fit` em vez de esticar juntas, ordem do pincel,
  relevo em 3 bandas, erosão geométrica (lacuna), teste de reflexo, decimar com grupos de vértices.
- Sub-planos: `horus_statue_pedestal.plano.md`, `horus_statue_body.plano.md`, `horus_statue_head.plano.md`,
  `horus_statue.model.plano.md` (acessórios).

## Loops de verificação
| Loop | Modo | Veredito | Altas / médias / baixas | Principais correções |
|---|---|---|---|---|
| 1 | completo (Opus) | INCOMPLETO | 0 / 15 / 8 | cabeça e coroa subidas ~0,25 m (conferido na régua), avental 0,43 m, pilar atrás 0,74 → 0,52, cinto e coroa inclinados, barra do saiote, 3 zonas de penas |
| 2 | focado (Sonnet) | INCOMPLETO | 0 / 5 / 5 | mão caída z 6,0–7,28, fissuras 10–25 mm e pits 15–40 mm, uraeus em fita 0,26 × 0,16, fundo do nemes z 10,8, P7.2 dividido em antebraço + mão (P7.3) |
| 3 | focado (Sonnet) | **COMPLETO** | 0 / 0 / 4 | coroa toda em `sandstone`, IOR 1,5 sem SSS, unhas e pregas da palma |

## Aprendizados
- **`plan_check --model-plans` sobrescrevia o plano geral** quando um modelo tem o nome da peça (`horus_statue`).
  Corrigido em `tools/plan_check.py`: esse sub-plano sai como `<model>.model.plano.md`; anotado na skill `image-to-plan`.
- Fissuras medidas na vista a 160 px/m têm 2–4 px (10–25 mm), não 1–3 mm: medir a escala da imperfeição na régua,
  não estimar.
- Altura de cabeça e coroa estimada pela nota antiga estava ~0,25 m baixa: toda posição que o verificador contesta é
  conferida na régua antes de entrar.

## Pendências
- Modelar a partir do plano (skill `plan-to-model`), peça-herói = figura; primeiro subir cabeça e coroa e refazer o
  braço erguido (pior item).
- Nada desta etapa foi commitado além de `e60972b`.

## Modelagem pelo plano (plan-to-model, forma primária)

Despacho: pedestal `sculta-modeler` (Sonnet, 1 volta), acessórios `sculta-modeler` (Opus, 1 volta); corpo e cabeça
na sessão (Blender sem janela, medindo a malha com `subdiv` 0 antes do `validate.py`).

- **Pedestal:** pilar dorsal até z 10,82, costas afinando ±0,74 → ±0,52; todas as partes na tolerância.
- **Acessórios:** saiote começa em z 5,55 (o painel traseiro antigo descia até z 1,9), avental 0,80 × 0,43 em
  z 4,95–6,40, cinto 8,97–9,35, colar em casca seguindo o peito (lê a frente do corpo direto do `.glb`), ankh com asas,
  coroa com faixa inclinada, bola separada e uraeus em fita com voluta à frente do bulbo; khabet lateral removido.
  Aceitos fora da tolerância (conflito do plano): abas do nemes deitam sobre o colar até y −0,79 (o peito do MPFB já
  está em −0,62 em z 11,2); base do bulbo afunda no topo inclinado da faixa (13,52 atrás, 13,75 visível na frente).
- **Corpo:** cotovelo e pulso esquerdos nos pontos do plano ((2,1, −0,9, 9,45) → (2,55, −1,6, 11,5)), mão 1,2×,
  `hand_l` [20, 150, 10] (palma para cima, dedos para fora e para a frente, escolhida por prévia frontal do
  `blender_figure.py --preview` entre 15 variações), antebraço e braço esquerdos nos alvos máximos de músculo/escala.
- **Cabeça:** ponta do bico em z 12,71 (origem 12,65 → 12,70; +0,2 levava o bico a 12,86, acima do plano).

| rodada | mudança | IoU f/e/c/d | arm_l f/e/c/d |
|---|---|---|---|
| r15 | estado anterior | 0,89/0,87/0,88/0,84 | 0,62/0,48/0,65/0,48 |
| plan_r0 | modelos no plano novo | 0,89/0,86/0,88/0,86 | 0,59/0,34/0,63/0,63 |
| plan_r1 | mão girada (palma para cima), braço esquerdo mais grosso | 0,90/0,85/0,88/0,85 | 0,64/0,28/0,63/0,60 |

Portão da forma: figura ≥ 0,85 nas 4 vistas (passa); itens ≥ 0,85 menos os braços. Braço erguido nos perfis limitado
pela referência (mão 0,7 m diferente entre os perfis; plano usa a média): no `left` o desenho quer a mão mais atrás,
no `right` mais à frente. Braços finos contra a referência: os alvos do MPFB estão no máximo, a próxima alavanca é
Inflate/Grab pelo `blender_brush.py`.

Aprendizados:
- `pose_scale` no `lowerarm` escala a mão junto (cadeia inteira): não serve para engrossar só o antebraço.
- Prévia frontal do `blender_figure.py` (`--preview`, `preview_cam` com lente 200) decide a rotação da mão muito
  melhor que a caixa: caixas parecidas escondem palma de frente × palma para cima.
- Agentes: `loft` com seções em trapézio sai ~0,08 m assimétrico em x; faixa inclinada + peça de cima = caixa do plano
  ambígua (fundo nivelado, topo cortado por plano inclinado, peça de cima afundada nele).

## Braços engrossados e entalhe (item-match, etapas 2–3)

Alavanca nova no `tools/blender_figure.py`: `thicken` (pele de um segmento escalada a partir do eixo do osso, por eixo
do mundo, peso pelos grupos de vértice do osso). Determinístico e sem janela; substitui o Inflate do
`blender_brush.py`, que precisa do Blender com janela e não tem medida. Também `FIGURE_BONES=a,b` (debug: cabeça,
cauda e eixos 0°/90° dos ossos posados) para escrever `reliefs` no tronco.

Medidas em recortes comparativos (as larguras absolutas saíram 4/3 maiores: o recorte assumia 40 px/m, mas referência
e render têm 53 px/m após a escala comum; as razões valem): antebraço direito ~1,5× mais largo de frente e ~2,4× mais
fundo no perfil na referência; cotovelo erguido ~0,25 m baixo e ~0,15 m para fora.

| rodada | mudança | IoU f/e/c/d | arm_l f | arm_r f |
|---|---|---|---|---|
| plan_r1 | antes | 0,90/0,85/0,88/0,85 | 0,64 | 0,68 |
| arms_r1 | `thicken` antebraço d [1,5; 2,1], braço d [1; 1,25], esquerdo [1,45; 1,6]; cotovelo z 9,45 → 9,75 | 0,90/0,85/0,88/0,85 | 0,67 | 0,75 |
| arms_r2 | antebraço esquerdo [1,2; 1,6], cotovelo z 9,95 | 0,90/0,84/0,88/0,85 | 0,67 | 0,75 |
| arms_r3 | cotovelo x 2,1 → 1,9 | 0,90/0,84/0,89/0,85 | 0,68 | 0,75 |
| arms_r4 | braço esquerdo [1,35; 1,3] | 0,90/0,84/0,88/0,85 | 0,68 | 0,75 (platô) |

Desvio do plano: cotovelo esquerdo (1,9, −0,9, 9,95) em vez de (2,1, −0,9, 9,45): a frente e o perfil direito
mostram a ponta do cotovelo em z ≈ 10,0. Perfil esquerdo 0,84 (−0,01 do portão): o antebraço direito grosso ficou
0,15 m à frente do desenho naquela vista (a mesma deriva entre perfis).

Entalhe (cobertura de linhas, meta ≥ 0,6; frente):

| rodada | mudança | coroa | cabeça | torso | saiote | pernas |
|---|---|---|---|---|---|---|
| arms_r4 | clay sem relevo | 0,43 | 0,29 | 0,17 | 0,26 | 0,30 |
| relief_r1 | relevo projetado (`project_relief.py`, depth 0,06) | 0,58 | 0,53 | 0,36 | 0,49 | 0,32 |
| relief_r2 | `reliefs` do abdômen no `spine_03` (linha alba, 2 sulcos, semilunares, borda do peitoral, umbigo), h −0,04 w 0,035 | 0,58 | 0,55 | 0,37 | 0,49 | 0,32 |
| relief_r3 | sulcos h −0,07 w 0,07 (os finos serrilhavam na malha) | — | — | 0,38 | — | — |
| relief_r4 | depth do relevo projetado 0,09 | 0,69 | 0,59 | 0,38 | 0,61 | 0,36 |

Aprendizados:
- `pose_scale` não engrossa um segmento; alvos do MPFB param em peso 1. Colosso de antebraço 2× mais grosso no perfil
  pede escala radial anisotrópica (`thicken`), e engrossar abaixa a ponta do cotovelo: corrija o `joint` depois.
- Relevo de pele (`reliefs`) com `w` menor que ~2 arestas da malha serrilha; no colosso use `w` ≥ 0,07 m.
- O umbigo do MPFB fica em z 8,5, debaixo do cinto: o abdômen visível do Hórus é só z 9,35–10,4; os sulcos da
  referência caem em `spine_03` t 0,3–1,15.

Revisor (`visual-reviewer`, regressão r3 × r4): **reverter**. A 0,09 m a cobertura sobe, mas o relevo projetado não
segue as linhas da referência (pregas diagonais do saiote, listras do nemes, bico): aprofundar só aumenta ruído em
degraus e serrilha a silhueta. Voltou a 0,06 (estado relief_r3). Platô do entalhe da figura com as alavancas atuais:
número sobe com ruído, não com sulco. O que falta na pipeline é entalhe **dirigido** por item (pregas do saiote e
listras do nemes como geometria no gerador ou `reliefs`/faixas paramétricas; rosto sem relevo projetado), não mais
profundidade.
- Aprendizado: cobertura de linhas do `validate.py` premia ruído de relevo projetado; aceitar uma rodada de entalhe só
  com o revisor em regressão concordando.

### Entalhe dirigido (padrões de sulcos limpos)

Ferramenta: `patterns` no `tools/blender_project_relief.py` (spec do `project_relief.py`): dentro de caixas, troca o
relevo da foto por famílias de sulcos limpos na superfície desenrolada em volta de um eixo vertical (`lines` com
ângulo, espaçamento, largura, profundidade, espelhadas em "^"; `rays` = leque a partir de um centro). Cabeça de falcão
fora do relevo projetado (o bico e os olhos viravam ruído). Sulcos do abdômen recolocados pela escala certa
(`spine_03` t 0,27–0,95: umbigo 9,43, fileiras 9,66 e 9,92, borda do peitoral 10,22).

| rodada | mudança | saiote f/d | cabeça+nemes f | coroa f |
|---|---|---|---|---|
| relief_r3 | estado anterior (foto a 0,06) | 0,49/0,39 | 0,55 | 0,58 |
| carve_r1 | saiote: penas a −59° e +31° (treliça); nemes e barba com faixas a 0,1 m; cabeça sem foto | 0,38/0,51 | 0,45 | 0,56 |
| carve_r2 | saiote: só faixas em "^" a −40°, 0,16 m (paralelas à barra em V) | 0,58/0,64 | 0,45 | 0,57 |
| carve_r3 | + leque de raios a partir do disco do cinto (4,5°, z 7,05–8,95); faixas só com \|u\| ≥ 0,5 | 0,55/0,66 (F1 0,43 → 0,52) | — | — |
| carve_r4 | faixas do nemes mais fundas (0,07) e capuz de \|x\| 0,5 | 0,49/0,65 | 0,44 | 0,56 |

O saiote de carve_r3 a carve_r4 não mudou e a cobertura variou 0,55 → 0,49: ruído da medida de ~0,05.
O item cabeça+nemes é dominado pelo rosto, que não tem olhos nem sobrancelha: é forma da cabeça (etapa 2 no
`horus_statue_head.sculpt.json`), não entalhe.

Aprendizados:
- O que a referência mostra **na escala da validação** é o que o padrão deve copiar: a 40–53 px/m o saiote de penas
  lê como faixas em "^" e um leque, não como a treliça fina que aparece a 160 px/m (treliça = ruído na medida).
- Recorte comparativo: referência e render cobrem 16,5 m de altura; meça em px/m = altura/16,5, não 40 fixo.
- Cobertura de linhas oscila ~0,05 sem mudança no item: só conte ganho acima disso.
| carve_r5 | raios só a ≥ 0,35 m do centro (`rays` ganhou `r`): some a mancha lisa sob o disco | 0,52/0,63 | — | — |

Revisor (regressão relief_r3 × carve_r4): **manter**. Melhor no saiote (ganho claro), abas do nemes, barba e bico;
igual no resto. Defeitos novos: barra do saiote serrilhada onde os sulcos cortam a borda (média), faixas em degrau
(baixa). Lacunas que sobram, por área: (1) ruído grumoso do relevo da foto no tronco, braços e pernas, sem planos
musculares limpos; (2) saiote com leque de raios retos onde a referência tem duas abas de penas curvas cruzando num V
invertido largo; (3) rosto sem olhos e sobrancelha (forma da cabeça); cinto sem frisos, avental sem figuras.

## Corpo sem ruído, rosto do falcão e abas do saiote (2026-12-13)

Ordem pedida: 1 → 3 → 2. Cadeia: `blender_figure` → `blender_sculpt` (cabeça) → gen + eval → `project_relief` →
import 2× → `validate.py --config=validate.horus_statue_relief.json`.

| rodada | mudança | tronco f | cabeça+nemes f/d | saiote f/d |
|---|---|---|---|---|
| carve_r5 | estado anterior | 0,38 (com ruído da foto) | 0,44 / 0,31 | 0,52 / 0,63 |
| body_r1 | corpo MPFB fora do relevo projetado (`_doc_body` no `project.json`) | 0,23 | — | — |
| body_r2 | abdômen refeito com grau → x medido na malha | 0,32 | — | — |
| body_r3 | t −0,08 (render mostrou 0,1 m alto), fileiras ±20° | 0,34 | — | — |
| body_r4 | gomos em relevo positivo (`h` +0,07, `w` 0,13) + massa do peitoral | 0,31 | — | — |
| face_r1 | bico em gancho pelo perfil 160 px/m; olhos x ±0,38; focinho estreito | — | 0,35 / 0,32 | — |
| face_r2 | bico mais alto na raiz (r 0,26) | — | 0,38 / 0,33 | — |
| kilt_r1 | `curves` (penas convergindo) + `hem` em Λ (ápice 7,3, inclinação 0,9) com degrau | — | — | 0,28 / 0,40 |
| kilt_r2 | penas de 0,24 m + barbas a −45° (0,09 m) | — | — | 0,41 / 0,44 |
| kilt_r3 | barra mais funda (0,1, degrau 0,08) | — | — | 0,42 / 0,39 |
| fix_r1 | olhos z +0,12 e x ±0,36; bico squash x 0,64; saiote em caixa x ±1,2 | — | 0,35 / 0,33 | 0,45 / 0,35 |
| fix_r2 | caixa do saiote de volta a ±1,6, barbas 0,025, degrau 0,05 | — | — | 0,42 / 0,38 |

Revisor: body_r3 **manter** (ruído sumiu; pediu gomo positivo e peitoral → body_r4); kilt_r3 e face_r2 **manter**
(penas leem como plumagem, bico de rapina, olhos visíveis; pediu contorno sem espinho, olhos mais altos, bico mais
estreito → fix_r1/r2). A cobertura do saiote caiu de 0,52/0,63 para 0,42/0,38 com o desenho mais fiel: as faixas em
"^" antigas casavam com o detector de linhas, não com a referência. Aceito pelo revisor, não pelo número.

Aprendizados:
- Relevo projetado da foto no corpo de MPFB é ruído: o corpo sai da lista `parts`, e o músculo vem dos `reliefs`.
- Ângulo dos `reliefs` gira em volta do osso, e a coluna fica 1,3 m atrás da barriga: ±28° caía em x ±0,65 em vez
  de ±0,4. Medir grau → x na malha exportada (script de seção em z) antes de escrever caminhos.
- Só sulco lê como painel afundado; gomo positivo entre sulcos dá a forma do abdômen.
- Entalhe no limite do item vira serrilha na silhueta (frente e perfil): barbas finas rasas (≤ 0,025) e famílias
  largas para o contorno.
- Cobertura de linhas pode cair com um desenho mais fiel; o revisor decide entre padrões diferentes.
| fix_r3 | olhos 0,05 mais baixos (revisor: encostavam na aba da coroa e viravam viseira) | — | 0,34 / 0,33 | — |

Revisor fix_r2: **manter**; parciais que sobram: dente de serra nas laterais do saiote vistas de frente (x ±1,0),
braço esquerdo do Λ mais fraco que o direito, bico ainda largo na base (z 12,9).

## Closes a 160 px/m e malha fina no entalhe (2026-12-13, fix_r4–r6)

Os prints de 53 px/m escondiam o defeito: foram criados três closes no `validate.horus_statue_relief.json`
(`kilt_close`, `head_close`, `head_side_close`, `--tele=5.5` em 880 px = escala da referência hi).

| Rodada | Mudança | coroa (frente) | saiote (frente / dir.) |
|---|---|---|---|
| fix_r4 | zona `crown_smooth` (foto zerada na coroa branca e bola); base do bico mais estreita (E4 x 0,17, squash 0,5, focinho 0,34) | 0,61 → 0,64 | 0,41 / 0,37 |
| fix_r5 | `apron_smooth`; `fade` também nos `exclude`; `despike` 0,07 | 0,62 | 0,38 / — |
| fix_r6 | `fine` (célula 0,022 no saiote, 0,028 no nemes), `refine` cortando o triângulo inteiro + `beautify_fill`, desfaz faces viradas; `collar_smooth` primeiro na lista | 0,60 | 0,31 / 0,43 |

Silhueta igual (0,90 / 0,84 / 0,89 / 0,85). `horus_statue_relief.glb` agora tem 1,2 M tris (antes 234 mil):
FPS não medido.

Revisor (comparador, referência | fix_r4 | fix_r6): **manter** saiote, avental, coroa e colar; cinto, rosto e
nemes iguais. Artefatos restantes: lascas no vértice do Λ e no topo do avental, barra esfarrapada nas pontas,
cacos no nemes atrás do bico, pontas do colar.

Aprendizados:
- Entalhe se julga a ~160 px/m. Sulco de 0,035 m sobre célula de 0,04 m vira caco dobrado; célula ≤ sulco ÷ 1,5 só
  nas caixas (`fine`).
- Cortar só a aresta longa deixa lascas que dobram ao deslocar: cortar as três arestas do triângulo.
- Cobertura caiu 0,38 → 0,31 no saiote porque o serrilhado casava com o detector.
- O nemes em degraus é da referência (costas e lados listrados); o defeito é a espessura e o desalinhamento das lâminas.

Lacunas que o revisor listou para as próximas rodadas (item a item):
1. Saiote: 4–5 camadas curvas sobrepostas com degrau (não colunas retas), abas do Λ de borda convexa com friso,
   barra com estrias, sem franja sob o cinto.
2. Avental: começa 0,8 m mais alto; moldura, olho de Hórus, figuras e glifos (painel de relevo).
3. Cinto mais alto com rebordos, friso de glifos e disco em roseta.
4. Ureu: serpente roliça em S com capelo aberto na frente; fita larga com espiral encostada na coroa.
5. Nemes: ~30 listras finas regulares (≈0,075 m) numa cúpula lisa; abas da frente em grade.
6. Colar em crescente de ombro a ombro com 6–8 faixas; peitoral com ankh e asas.
7. Rosto: cera do bico, linha da boca, lágrima de falcão; barba mais larga na frente do colar.
