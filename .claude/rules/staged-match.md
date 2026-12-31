---
paths:
  - "projetos/**/*.plano.json"
  - "projetos/**/*.plano.md"
  - "projetos/**/*.regions.json"
  - "projetos/**/*.relief.json"
  - "projetos/**/*.body.json"
  - "projetos/**/*_gen.py"
  - "projetos/**/*.sculta"
  - "projetos/**/validate*.json"
  - "tools/plan_blockout.py"
  - "tools/relief_panel.py"
  - "tools/relief_trace.py"
  - "tools/item_pairs.py"
  - "tools/figure_rows.py"
---
# Regras: cena a partir de referência, por etapas

Vale para todo projeto que nasce de uma imagem (skills `image-to-plan` → `plan-to-model` → `item-match`). Origem:
`divine_triad` (2026-12-10/11): ~40 rodadas na cena inteira, com cor, luz, forma e posição mexidas juntas, pararam em
6–7/10 no portão e SSIM 0,40. O único trecho que convergiu foi um item isolado com métrica de linhas (estela, F1
0,40 → 0,62 numa sessão). As regras abaixo são o que teria evitado as outras rodadas.

## 1. Etapas em ordem fixa, cada uma com portão
Não se passa à etapa seguinte com o portão aberto, e **não se mexe em alavanca de etapa posterior** (cor antes da
forma é retrabalho: os `FIT` e tints do `divine_triad` foram ajustados contra silhuetas erradas e refeitos).

| Etapa | O que se trabalha | Render | Portão (número) | Ferramenta |
|---|---|---|---|---|
| 0. Blockout | escala, câmera, posição das massas | caixas do plano, sem Godot | IoU por modelo ≥ 0,85; topo contra o céu ≤ 4% da altura; sem aviso de caixa grossa; overlay olhado | `tools/plan_blockout.py` |
| 1. Forma primária | silhueta de cada item | `--clay` | figura: IoU ≥ 0,85 e razões do `figure_rows` entre 0,9 e 1,1; item: "best move" ≤ 3 px | `validate.py` (Match, Items), `tools/figure_rows.py` |
| 2. Forma secundária | massas internas: membros, pregas grandes, degraus, cornijas | `--clay` | F1 de linhas do item ≥ 0,5; contagem de linhas paralelas a ±20% | `canny_lines.py`, `control_maps.py` (no `validate.py`) |
| 3. Entalhe | glifos, frisos, relevos, mechas, lascas esculpidas | `--clay` | cobertura de linhas do item ≥ 0,6; `detail` entre 0,8 e 1,2 | `tools/relief_panel.py`, `blender_sculpt.py`, `reliefs` do `blender_figure.py` |
| 4. Material e cor | textura, tint, desgaste | texturizado | ΔE por região ≤ 10 (`match`) ou orçamento de imagem (`photo`) | `match_color.py`, grade de ΔE |
| 5. Luz e atmosfera | preset de clima, névoa, GI (`--bake`) | texturizado | ΔE do céu ≤ 10; nenhuma célula da grade acima de 2× a meta | preset `shared/outdoor_<clima>` |
| 6. Quadro inteiro | regressão, vida, desempenho | final | tabela de itens sem queda; portão do nível 4 com 3 revisores (só `photo`); `--full` uma vez | `validate.py --full` |

- Etapa posterior que revela erro de etapa anterior (ex.: na cor se percebe a figura estreita): **volte** à etapa do
  erro e refaça os portões para a frente. Não compense com parâmetro da etapa atual.
- Etapas 1–3 rodam em `--clay` (`MaterialLibrary.clay`, flag do `SceneBase`): textura aleatória não correlaciona com
  a referência e esconde a forma (Hórus isolado: SSIM 0,20–0,27 → 0,32–0,43 só de tirar a textura). Sem `--bake` de
  GI até a etapa 5.

## 2. Peça-herói antes da cena
Depois do blockout, **um** item atravessa as etapas 1–4 sozinho antes de qualquer outro ser detalhado: o que tem mais
entalhe e forma orgânica no quadro (no `divine_triad` seria o pedestal central com o busto). Os outros ficam no
blockout da etapa 1. Motivo: descobrir o teto da pipeline em uma peça custa uma sessão; descobri-lo em oito modelos
custou três dias.
- A peça-herói passa → só então o resto, um item por vez, por área no quadro × erro.
- A peça-herói entra em platô na etapa 2 ou 3 (regra 5) → **pare e leve ao usuário** com os recortes: falta alavanca
  na pipeline (ferramenta nova em `tools/`/`shared/`), e isso se decide antes de gastar na cena.

## 3. Um item por vez
Cada rodada muda **um** item e lê a linha dele na tabela "Items" e o `<shot>_pairs/<item>_pair.png` (e a do vizinho
cuja caixa a peça invade: a peruca do Hórus baixou o F1 do torso). Ordem dentro do
item: posição/escala/giro → forma → entalhe. "Best move" lido numa forma ainda errada é ruído.

## 4. Métricas congeladas
As métricas do projeto são as da tabela acima, escolhidas no início e anotadas no `LEIAME.md`. Durante o projeto não
se cria métrica nem se troca a meta: o `divine_triad` trocou de alvo quatro vezes (revisor → IoU/ΔE/SSIM → Canny →
mapas) e cada troca rendeu ferramenta, não modelo.
- **SSIM do quadro inteiro é só relatório**, nunca meta: referência pintada ou gerada por IA não é consistente em 3D
  (a prancha do Hórus deriva 5–10% entre vistas) e textura aleatória derruba o número. "100% igual" não existe; o
  aceite é a soma dos portões por item.
- Ferramenta de medição nova só quando uma etapa não tem como ser medida, com o OK do usuário.
- **F1 de linhas em clay sobre fundo liso usa o modo interno** (`"lines": "inner"` no match spec; aprovado pelo
  usuário em 2026-12-11): sem o contorno, limiar por caixa de item só com bordas dentro da figura. Com o limiar da
  imagem inteira o contorno contra o fundo claro leva tudo e o mapa do render fica sem linha interna (peruca do
  Hórus refeita duas vezes: mais próxima a olho, F1 0,27 → 0,20; no modo interno 0,24 → 0,31 → 0,38), e uma peça
  que ganha linha mexe ±0,05 no número das que não mudaram (no modo interno ficam idênticas). Trocar o modo muda a
  base: recalcule as rodadas anteriores a partir dos prints salvos antes de comparar. Cena externa (sem fundo
  liso) continua no limiar global; lá o sinal de número cego é a coluna do render no `<item>_pair.png` só com
  contorno: pare e leve ao usuário.
- **Silhueta por item e linha interna são números diferentes.** A tabela Items traz `silhouette IoU` por item
  (`"silhouette": "background"`). Medir vãos de silhueta por altura nas vistas acerta a massa em uma rodada (coroa
  do Hórus: IoU 0,79 → 0,85) sem mexer no F1 interno (0,29 → 0,26): o F1 só paga vinco e borda no lugar certo.
  "Best move" de 10+ px com F1 bem maior = a linha existe, está deslocada: corrija a posição, não acrescente forma.
- **Linha interna de pano, músculo e vinco vem do relevo projetado, não de primitiva.** Duas rodadas de forma sem
  ganho no F1 interno com a silhueta do item ≥ 0,85: passe para `tools/project_relief.py` (com OK do usuário, porque
  antecipa a etapa 3). No Hórus uma rodada de relevo deu torso 0,20 → 0,36, saiote 0,34 → 0,46, coroa 0,26 → 0,35;
  quatro rodadas de forma tinham dado zero. Detalhe modelado que compete com o relevo (nervuras) derruba a precisão:
  deixe a casca lisa. Peça com forma ainda errada (rosto) fica fora de `parts`: o relevo sobe o número e piora o olho.
- **Peça orgânica: comece pela malha base de IA, não por primitiva** (`tools/ai_mesh.py` + `blender_fit_mesh.py`,
  restrição 4 do `CLAUDE.md`). Ela dá a forma legível em uma chamada; no Hórus não ganhou no F1 interno (lisa, perfis
  fora da prancha), então a escolha da base passa pelo `visual-reviewer` em `comparador`, não só pelo número. Malha
  crua fica em pasta com `.gdignore`. Ajuste à prancha por faixa de altura (`tools/sheet_spans.py` +
  `blender_fit_mesh.py --conform`), nunca esticando a caixa inteira (`--size` engorda o corpo): no Hórus o perfil foi
  de 0,78 para 0,92. A malha de IA fecha a etapa 1; ela é lisa, e mais passos/resolução não trazem detalhe fino.
  O detalhe fino de peça vinda de prancha entra pela cor das vistas projetada por vértice (`"color": true` no
  `.project.json`, cena com `--paint`): no Hórus todos os itens foram de 0,23-0,54 para 0,58-0,72. Esse número é
  sem clay e mede alinhamento da projeção (etapa 4), não forma: registre separado das rodadas em clay.
  Mancha clara na cor projetada é o fundo da prancha em vãos que a malha fecha: `color_bg_dist` rejeita pela cor
  (erodir o contorno não resolve); confira contando vértices claros, o F1 não enxerga. `delight` tira a luz pintada.
  Vistas separadas em alta resolução (`tools/views_to_refs.py`) **não melhoram a forma** do Hunyuan3D-2mv (reduz a
  entrada); rendem só na cor, e aí por textura assada (`"texture": 4096`, ~250 px/m), não por vértice (~45 px/m).
  Textura nítida em malha em blocos convence de frente e falha em 3/4: quando o rosto deforma, o limite é a
  geometria (trocar de gerador), não mais uma rodada de cor.
  **IoU de silhueta alto não autoriza projetar cor:** membro que se sobrepõe ao tronco numa vista não aparece na
  silhueta (Hórus 4K: IoU 0,92 no perfil com o braço ~1 m à frente do da imagem → braço duplicado, "gêmeo siamês").
  Antes de pintar, conferir em clay, vista por vista, que braços, mãos e cabeça coincidem, no
  `<shot>_desktop_dual.png` (ciano = só referência, vermelho = só render; o blend 50% não se lê em clay claro sobre
  fundo claro); onde não coincide, não projetar. Membro ou feição duplicada em 3/4 = registro errado, não defeito de
  textura.
- **Referência nova = caixas conferidas desenhadas sobre todas as vistas.** Peça fora de todas as caixas não entra
  na tabela Items (Hórus 4K: o braço erguido, pior item com 0,22–0,37, estava invisível). Peça que muda de lugar entre
  as vistas de uma prancha giratória (braço erguido, pilar dorsal) vai em `items_by_shot`. Antes de modelar, meça a
  referência por faixa de altura (extremos da máscara a cada 0,1–0,5 m nas vistas em alta): cada junta e cada massa
  sai em metros, e uma massa ausente (pilar dorsal) aparece como faixa inteira fora (+0,09 de IoU no perfil numa
  rodada). Vistas que discordam entre si (perfis ±0,2 m em sentidos opostos) limitam o IoU daquelas vistas: use a
  média e registre o teto.
- **Ler a forma nas vistas antes de modelar.** Antes de mexer no gerador, descreva a peça a partir dos
  `<item>_pair.png` de todas as vistas (quantas massas, para onde inclina, o que fica na frente de quê) e só então
  escreva geometria. A coroa do Hórus foi refeita a partir da leitura da vista frontal (bulbo + lâmina fina) e não
  subiu (0,31 → 0,29): de perfil ela é duas pétalas largas inclinadas para trás sobre uma faixa fina a ~20°.

- **Peça simétrica coberta por coisas assimétricas** (lâminas, vidro, partículas): o mínimo entre a referência e o
  espelho dela isola a peça para ler contorno e tirar relevo. O mesmo recorte contra a referência dá o teto do F1:
  meça antes de culpar o instrumento (`fractal_core`: suposto baixo, medido 0,75–0,85).
- **Camadas translúcidas na referência** (vidro, véus, raios): folhas aditivas (`veil_glass.gdshader`) com a luz da referência
  dividida pelo número de folhas em cada pixel fecham a cor em uma rodada (`fractal_core`: ΔE 35 → 2) e ainda se
  separam ao mover a câmera. Confira sempre a vista lateral: o que é sólido tem que sair da imagem projetada.

## 5. Platô
Duas rodadas seguidas sem subir a métrica **da etapa** no item = trocar de alavanca, não tentar a terceira variação
do mesmo parâmetro. Terceira rodada sem ganho = parar e perguntar. Antes de contar uma rodada como "sem ganho", confira
se o instrumento enxerga a mudança (regra 4, limite do F1 em clay) e **de quem é o vão**: peça corrigida para a forma
da referência pode baixar o item porque escondia o erro da vizinha (peruca reta do Hórus fazia papel de ombro alto:
head_wig 0,89 → 0,86 de frente, vão nos ombros em z 11,5–11,9). Compare as corridas da máscara por faixa de altura
(referência × antes × depois); a grade métrica sobre a vista serve para ler o que é cada massa, não para medir
contorno (~0,1 m de erro a olho). Alavancas por etapa:
- forma primária: caixas do plano e juntas (`*.body.json`), não escala global na cena; onde a junta não move a pele
  (cotovelo dobrado, deltoide), traço de pincel gravado (`<peca>.brush.json` → `tools/blender_brush.py`, Blender 5.3
  com janela): Grab mascarado ao membro na vista ortográfica, delta medido nas corridas da máscara (Hórus: braço
  0,61 → 0,68 de frente numa rodada, depois de duas rodadas de junta sem ganho);
- forma secundária: geometria no gerador (`*_gen.py`) ou escultura (`blender_sculpt.py`);
- entalhe: `relief_panel.py` a partir do recorte da referência, antes de modelar glifo por glifo em CSG;
- cor: de onde vem a cor (teste de tint preto/verde) antes de mexer no tint.

## 6. Entalhe tem canal próprio
Detalhe único de uma superfície (colunas de glifos, friso de procissão, painel com ankh) **não** vai em peças CSG
(estouram o `union`, ficam grossas) nem em textura triplanar (repete). Vai em `<painel>.relief.json` →
`tools/relief_panel.py` → `gerado/<painel>_relief.glb`: folha deslocada na frente da parede, com o material da
biblioteca, instanciada sem `ArchDetail`.
- `source` (recorte retificado da referência → sulcos nas linhas Canny) põe o entalhe onde a referência tem linha,
  que é o que a etapa 3 mede; `shapes` (moldura, disco, ankh, barras) para o que precisa ficar limpo.
- Prancha ortogonal com ~150 px/m ou mais e luz única: prefira `tools/relief_trace.py` (forma pelo sombreado) ao
  `relief_panel.py`. No pedestal do Osíris (16 painéis: glifos, figuras, friso, cavetto) as paredes deram F1 0,49–0,67
  nas quatro vistas sem desenhar glifo por glifo; só nichos e figuras inteiras são contornados à mão. Integração linear
  simples deixa **riscos diagonais** ao longo da luz, invisíveis na prévia com a mesma luz: confira o relevo iluminado
  do **outro** lado; a variação total (`clean`) resolve.
- "Best move" vertical que cresce para a base é **câmera**, não forma: modelo medido em ortogonal pede
  `--tele=<altura>,1` e inclinação 0 (`docs/validacao-e-exportacao.md`). Luz do lado errado esconde o entalhe certo:
  compare o brilho por terços da figura com a prancha antes de medir linha e cor.
- Campo de deformação sobre a pele termina em `smooth`, nunca em corte seco (`y < -0.5` virou uma linha vertical na têmpora do
  Osíris). Adorno pequeno: campo de altura dentro de um contorno, não tubos (leem como cano dobrado).
- Relevo abaixo de ~0,1 m some sob sol frontal em escala colossal: `depth` ≥ 0,2 m ou fundo em `sandstone_recess`.
- Superfície curva (musculatura, mechas, penas, pregas) com prancha de várias vistas: `<peca>.project.json` →
  `tools/project_relief.py` → `gerado/<parte>_relief.glb` (altura de cada vista projetada na malha e deslocada pela
  normal, no Blender sem janela). **Só depois da etapa 2**: no Hórus isolado com as formas da r15 o F1 de linhas não
  saiu de 0,39–0,40, e com `depth` 0,12 m a superfície ficou "derretida" (linha da referência cai em forma errada:
  saiote em bloco, coroa em laje). Confira a parcela "inside the reference figure" por vista (≥ 0,85) e a resolução
  da referência: a 40 px/m um sulco tem 1–2 px, o mapa sai fragmentado; prancha com menos de ~100 px/m só dá relevo
  grosso.
- Figura: `reliefs` do `blender_figure.py` (caminhos na pele; `w` ≥ 0,07 m no colosso, mais fino serrilha) e
  `blender_sculpt.py` (cabeça, mechas). Corpo de MPFB fica **fora** do relevo projetado da foto (vira ruído grumoso
  em tronco, braços e pernas); músculo é sulco (`h` < 0) **mais** gomo em relevo positivo entre os sulcos (`h` +0,07,
  `w` 0,13): só sulco lê como painel afundado. O ângulo do caminho é em volta do osso, e a coluna fica atrás do
  ventre (Hórus: eixo do `spine_03` 1,3 m atrás da barriga), então meça grau → x na malha (`x ≈ 0,025 m/°` ali),
  nunca `r·sin`; e confira a altura no render (o t dos `BONE` saiu 0,1 m baixo).
- A cobertura de linhas premia **ruído** de relevo projetado: no Hórus, `depth` 0,06 → 0,09 levou coroa 0,58 → 0,69 e
  saiote 0,49 → 0,61, mas o revisor em regressão viu só degraus e serrilha, sem sulco novo. Rodada de entalhe só é
  aceita com o número subindo **e** o `visual-reviewer` (regressão antes × depois) concordando.
- Padrão regular (pregas, listras, anéis, penas): entalhe **dirigido** por `patterns` no `<peca>.project.json`
  (sulcos limpos em caixas, no lugar da foto), copiando o que a referência mostra na escala da validação, não no 4K
  (Hórus: penas do saiote = faixas em "^" a −40° + leque de raios, cobertura 0,39 → 0,66 no perfil). Rosto fica fora
  do relevo projetado. A cobertura oscila ~0,05 sem mudança: ganho menor que isso não conta. Penas que descem e
  convergem: família `curves` (tabela `g(v)`) + `hem` (Λ com degrau da aba de baixo) e `clip` para separar as abas;
  a cobertura caiu (0,52 → 0,42) e o revisor aceitou: entre padrões **diferentes** quem decide é o revisor. Barba
  fina rasa (≤ 0,025 m) perto da silhueta, senão o contorno vira espinho.
- **Entalhe se julga na escala da referência**: os shots de 53 px/m escondem cacos e mostram serrilha que não existe.
  Tenha closes a ~160 px/m no `validate.<peca>.json` (Hórus: `kilt_close`, `head_close`, `head_side_close`,
  `--tele=5.5` em 880 px) e monte referência | antes | depois para o revisor. Ali apareceu o que os prints escondiam:
  **célula maior que o sulco** (sulco de 0,035 m sobre `cell` 0,04) vira caco dobrado. Regra: célula ≤ largura do
  sulco ÷ 1,5, só nas caixas de entalhe (`fine` no `project.json`; o `refine` corta o triângulo inteiro, sem lascas) e
  `despike` para normal ruim em aresta fina. Recorte (`exclude`) com degrau de barra precisa de `fade`, senão rasga.
  A cobertura caiu (saiote 0,38 → 0,31) porque o serrilhado casava com o detector: limpar ruído não é regressão.
- Relevo da foto só fica onde ajuda: no Hórus virou ruído também na coroa, no colar e no avental (zonas de `patterns`
  com `families: []` zeram a foto; a do colar vem **primeiro**, para os padrões seguintes entalharem por cima).

## 7. Figura: anatomia humana, proporção medida
Estátua de figura é corpo humano estilizado: base, marcos ósseos e massas musculares vêm da anatomia humana (MPFB,
marcos em `docs/anatomia.md`, skills `blender-sculpting` e `character-artist`), inclusive rosto e mãos; o que muda é a
superfície (planos de pedra) e a proporção, medida na referência e no cânone egípcio, nunca a média humana.
Antes de modelar uma figura, `python tools/figure_rows.py <ref> --box ...` dá cabeça+coroa, pescoço e ombros como
fração da altura; esses números entram no sub-plano e nas `joints`/`pose_scale` do `<figura>.body.json`
(membro de colosso mais grosso que o alvo máximo do MPFB: `thicken`, escala radial por eixo do mundo; engrossar abaixa
a ponta do cotovelo, corrija o `joint` depois). Mão e
pé do MPFB se orientam pela caixa: rode o `blender_figure.py` com `subdiv` 0 (~15 s) variando `pose.hand_<l|r>` e
leia a caixa do corpo contra a ponta dos dedos medida (Hórus 4K: 12 variações em 3 min). Depois de
cada rodada, a mesma ferramenta com o render: corrigir de cima para baixo (altura → grupo da cabeça → ombros →
cintura/quadril). Macro de músculo e escala global não mudam proporção (4 tentativas, 45–60%).
Junta não é pele: subir `shoulder_<l|r>` 0,45 m subiu o topo do ombro ~0,15 m sem alargar o deltoide, e com o
cotovelo dobrado acima de ~120° a pele se fecha (junta 9,45 → vértice mais baixo 9,67). Leia a malha (vértice mais
baixo e extremos por faixa do membro, Blender sem janela lendo o `.glb`, `subdiv` 0) antes de gastar uma rodada.
Corpo MPFB: antes de posar, compare osso em repouso com a distância entre alvos (`fit` no `*.body.json` iguala
os comprimentos pelos alvos de medida do próprio MPFB; `deform` preserva volume nas juntas). Osso esticado
estica a pele presa a ele (Hórus: peito 2,9× e ombro encolhido); um alvo que puxa a ponta de um osso que não é a
junta (o `spine_03` termina no meio do peito) deforma sem aviso.
Definição muscular do MPFB: macro músculo 1,0 + peso ~0,4 e alvos `*-muscle-incr`/`stomach-tone-incr` marcam peito,
abdômen e pernas sem mudar a silhueta (Hórus r15, ±0,02); gomos e sulcos finos ele faz por mapa de relevo, que
não vai para o `.glb`: isso é entalhe.
Glb reexportado pelo Blender: confira o nome do material (`sandstone_fine.001` não casa com a `MaterialLibrary`,
o corpo sai branco e o IoU de todos os itens cai ~0,3 sem a forma ter mudado).
No plano, figura é **uma caixa por massa** (coroa, cabeça, tronco, cada braço, saia/pernas), nunca uma caixa só: o
blockout avisa quando mais de 30% da caixa é céu.

## 8. Consolidar a cada rodada
Toda rodada (um `validate.py`) fecha com: a linha na nota de sessão (mudança → número antes → depois, por item) e, se o
aprendizado serve a outro projeto, a alteração em regra, skill e `docs/` (pt + en) **antes** da próxima mudança de
modelo. O hook PostToolUse em `.claude/settings.json` lembra disso a cada `tools/validate.py`. Rodada que piora
também se registra: é o que evita repeti-la.

## 9. Revisor compara, não dá nota
Nas etapas 0–5 o `visual-reviewer` roda no modo `comparador`: um `<item>_pair.png` por chamada, a etapa atual no
pedido, e devolve diferenças localizadas (célula A1–C3) só daquela etapa. Quem decide se passou é o portão numérico.
Nota de 0 a 10 e % de semelhança ficam fora: no quadro inteiro de 1448 px o veredito oscilou 3↔8 e repetiu defeitos já
corrigidos. O portão de 10 itens com 3 revisores só entra na etapa 6 de projeto `photo`.
