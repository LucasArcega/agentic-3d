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
  Antes de pintar, conferir em clay no blend 50% de cada vista que braços, mãos e cabeça coincidem; onde não
  coincide, não projetar. Membro ou feição duplicada em 3/4 = registro errado, não defeito de textura.
- **Ler a forma nas vistas antes de modelar.** Antes de mexer no gerador, descreva a peça a partir dos
  `<item>_pair.png` de todas as vistas (quantas massas, para onde inclina, o que fica na frente de quê) e só então
  escreva geometria. A coroa do Hórus foi refeita a partir da leitura da vista frontal (bulbo + lâmina fina) e não
  subiu (0,31 → 0,29): de perfil ela é duas pétalas largas inclinadas para trás sobre uma faixa fina a ~20°.

## 5. Platô
Duas rodadas seguidas sem subir a métrica **da etapa** no item = trocar de alavanca, não tentar a terceira variação
do mesmo parâmetro. Terceira rodada sem ganho = parar e perguntar. Antes de contar uma rodada como "sem ganho", confira
se o instrumento enxerga a mudança (regra 4, limite do F1 em clay). Alavancas por etapa:
- forma primária: caixas do plano e juntas (`*.body.json`), não escala global na cena;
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
- Relevo abaixo de ~0,1 m some sob sol frontal em escala colossal: `depth` ≥ 0,2 m ou fundo em `sandstone_recess`.
- Superfície curva (musculatura, mechas, penas, pregas) com prancha de várias vistas: `<peca>.project.json` →
  `tools/project_relief.py` → `gerado/<parte>_relief.glb` (altura de cada vista projetada na malha e deslocada pela
  normal, no Blender sem janela). **Só depois da etapa 2**: no Hórus isolado com as formas da r15 o F1 de linhas não
  saiu de 0,39–0,40, e com `depth` 0,12 m a superfície ficou "derretida" (linha da referência cai em forma errada:
  saiote em bloco, coroa em laje). Confira a parcela "inside the reference figure" por vista (≥ 0,85) e a resolução
  da referência: a 40 px/m um sulco tem 1–2 px, o mapa sai fragmentado; prancha com menos de ~100 px/m só dá relevo
  grosso.
- Figura: `reliefs` do `blender_figure.py` (caminhos na pele) e `blender_sculpt.py` (cabeça, mechas).

## 7. Figura: proporção medida, não humana
Antes de modelar uma figura, `python tools/figure_rows.py <ref> --box ...` dá cabeça+coroa, pescoço e ombros como
fração da altura; esses números entram no sub-plano e nas `joints`/`pose_scale` do `<figura>.body.json`. Depois de
cada rodada, a mesma ferramenta com o render: corrigir de cima para baixo (altura → grupo da cabeça → ombros →
cintura/quadril). Macro de músculo e escala global não mudam proporção (4 tentativas, 45–60%).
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
