# 2026-12-11: fluxo por etapas (mudança de método)

Pedido: "o que você sugere que aperfeiçoemos para chegar ao resultado desejado?" e depois "implemente-as no nosso
workflow". Nenhum modelo ou cena do projeto mudou; snapshot não se aplica.

## Diagnóstico (das 5 notas anteriores)
- Alvo trocado quatro vezes (revisor → IoU/ΔE/SSIM → Canny → mapas); cada troca rendeu ferramenta, não modelo.
- Platô de SSIM 0,40 com luminância 0,99 e estrutura 0,43–0,54: falta forma e entalhe, não parâmetro.
- Sem canal para detalhe único de superfície (glifos, frisos): só CSG e textura triplanar que repete.
- Erros de base achados tarde (colossos pequenos, janela cortada, `FIT` contra imagem errada).
- Figuras em proporção humana do MPFB contra colossos estilizados.
- O único trecho que convergiu: um item isolado com métrica de linhas (estela).

## Feito
- Regra `.claude/rules/staged-match.md`: 7 etapas com portão numérico, peça-herói, um item por vez, métricas
  congeladas, platô, canal de entalhe, proporção de figura medida, revisor como comparador.
- Skill nova `item-match`; `image-to-plan` e `plan-to-model` com portão de blockout, forma primária em clay e
  peça-herói; `visual-reviewer` com modo `comparador`; `plan-verifier` olha o overlay do blockout.
- Ferramentas: `tools/plan_blockout.py`, `tools/relief_panel.py`, `tools/item_pairs.py`, `tools/figure_rows.py`.
- `MaterialLibrary.clay()` + flag `--clay` no `SceneBase` (antes só existia em `horus_statue.gd`).
- `validate.py`: `<shot>_pairs/` por item; SSIM do quadro só vira erro se o `regions.json` pedir `ssim_min`
  (retirado do `divine_triad_temple.regions.json`).

## Medições (estado atual, sem mudar a cena)
- Blockout do plano: FAIL. IoU chacais 0,66, avenida 0,87, pedestal 0,86, Hórus 0,77 (−50 px), Ísis 0,69 (+69 px),
  Osíris 0,77 (+37 px em y, topo 53 px baixo), terraço 0,73. Hórus e Ísis: 47% e 51% de céu dentro da caixa única.
- Render `--clay` do shot `reference` (tag `clay`): sem erro de script; Hórus 0,74, Ísis 0,76.
- Painel de teste do `relief_panel.py` a partir da face do pedestal na referência: olhos, ankh e colunas de glifos
  saem no mapa de altura; 57,7 mil triângulos; carrega no Godot com material `sandstone` e face para a frente.
  Não foi instanciado na cena nem medido em F1.
- FPS: não medido (nada mudou na cena).

## Pendências
- Corrigir o plano até `GATE: PASS` (caixas por massa nas figuras, posições de Hórus/Ísis, altura de Osíris).
- Peça-herói (pedestal central + Osíris) pela `item-match`; primeiro uso real do `relief_panel.py` na cena.
- `horus_statue.gd` ainda tem o seu `CLAY_OFF` próprio: trocar por `MaterialLibrary.clay` quando a peça voltar.
- `docs/en/`: não há tradução de `validacao-e-exportacao.md`; as ferramentas novas estão em `docs/en/pipeline.md`.

## Parte 2: relevo projetado em superfície curva

Pedido: "Gostaria que criasse a ferramenta necessária primeiro" (para o corpo do Hórus da prancha 360).

Feito: `tools/project_relief.py` + `tools/blender_project_relief.py` (mapa de altura por vista → projeção e
deslocamento pela normal no Blender, com oclusão por raio); `modelos/horus_statue.project.json` (corpo, acessórios e
cabeça; pedestal só como oclusor); `horus_statue.gd` carrega `gerado/<parte>_relief.glb` só com `--relief`.

Medições (clay, mesmas 4 vistas; r15 = sem relevo):
| rodada | depth / cell / tris | F1 de linhas frente / esquerda / costas / direita | observação |
|---|---|---|---|
| r15 | sem relevo | 0,39 / 0,35 / 0,32 / 0,33 | base |
| relief2 | 0,06 m / 4 cm / 250 mil | 0,40 / 0,35 / 0,32 / 0,32 | peitoral e abdômen aparecem; número parado |
| relief3 | 0,12 m / 3 cm / 400 mil | 0,39 / 0,35 / 0,32 / 0,32 | superfície "derretida"; SSIM das costas 0,44 → 0,40 |

Alinhamento da projeção: 83–100% dos vértices vistos caem dentro da figura da prancha (costas do corpo 0,83).

Aprendizados:
- A ferramenta funciona (alinha, desloca, mantém material), mas **não sobe o número com as formas da r15**: a linha da
  referência cai em forma errada (saiote em bloco, coroa em laje, peruca chata). Relevo é etapa 3; a estátua está
  na 2.
- A prancha tem 40 px/m: sulco de 1–2 px, mapa Canny fragmentado. Limite da referência, não do deslocamento.
- Segundo import do mesmo material no Blender vira `nome.001` e a `MaterialLibrary` não reconhece (peça branca):
  reaproveitar o material de nome base antes de exportar.
- `join()` do Blender libera os objetos juntados: guardar nomes, não referências.

Pendências: refazer coroa, peruca, cabeça e saiote (etapa 2) antes de voltar ao relevo; relevo fundo demais deforma
(manter ≤ 0,06 m); FPS não medido com as peças de 250 mil triângulos.

## Parte 3: etapa 2 no Hórus isolado, uma peça por rodada

Pedido: "Etapa 2 e aprendizados. Após toda rodada, consolide os aprendizados e faça as alterações necessárias nas
documentações, rules, hooks e etc".

Preparação: `items` por peça em `modelos/horus_statue.match.json` (crown, head_wig, torso, kilt, legs, pedestal; as
mesmas caixas nas 4 vistas), para cada peça ter a sua linha de F1 e o seu `<item>_pair.png`.

Rodadas (clay, F1 de linhas do item, média das 4 vistas; IoU da figura 0,91/0,89/0,90/0,84 parado nas três):
| rodada | mudança (só a peruca) | head_wig F1 do portão | head_wig F1 só com linhas internas (teste) |
|---|---|---|---|
| s2_0 | base r15: laje atrás + duas tiras na frente | 0,27 | 0,37 |
| s2_1 | sino largo com canal reto estreito para o rosto | 0,20 | 0,42 |
| s2_2 | capuz justo, abertura do rosto larga nos olhos e estreita no pescoço, mechas até a abertura | 0,20 | 0,47 |

Itens sem mudança, no portão: crown 0,49, torso 0,30 (0,28 na s2_2: a peruca entra na caixa do torso), kilt 0,42,
legs 0,33, pedestal 0,20.

Aprendizados:
- **O F1 de linhas do portão está cego para forma interna no clay.** O limiar do Canny é tirado da imagem inteira
  (`density` = fração das bordas mais fortes); no render em clay, com fundo quase branco, o contorno da figura é
  muito mais forte que qualquer sombra interna e leva o limiar: o mapa do render fica só com o contorno. A referência
  tem sulco escuro por dentro. Resultado: peruca visivelmente mais próxima (s2_2) e número pior. Teste fora da
  ferramenta (limiar só com bordas dentro da figura, contorno erodido 4 px): 0,37 → 0,42 → 0,47, na mesma ordem do
  olho. Mudar o instrumento é decisão do usuário (regra 4); ficou como pendência, não foi aplicado.
- No mesmo teste, itens que **não mudaram** variaram ±0,05 entre rodadas (kilt 0,28–0,33): limiar global faz uma peça
  roubar linha da outra. O limiar tem que ser por item, senão "um item por vez" não lê limpo.
- Antes de variar a forma pela segunda vez, olhar a coluna do render no `<item>_pair.png`: sem linha interna nenhuma, o
  problema é o instrumento ou a luz, não a forma. Foram duas rodadas para ver isso.
- Caixas de itens vizinhos se sobrepõem (peruca desce até o peito): ler também o vizinho ao mudar uma peça.
- Mechas em tubo de 4 cm de raio a 40 px/m (1,6 px) não geram linha no render nem com limiar interno: mecha é etapa 3
  e precisa de sulco, não de cordão.
- Hook novo (`.claude/settings.json`, PostToolUse/Bash): todo `tools/validate.py` devolve o lembrete de registrar a
  rodada e consolidar antes da próxima mudança.

Estado: a peruca da s2_2 ficou no gerador (mais próxima da prancha a olho e no teste interno). Coroa e saiote **não**
foram refeitos: sem instrumento que enxergue forma interna seriam rodadas às cegas.

Pendências: decidir o instrumento da etapa 2 (limiar por item só com bordas internas, em `canny_lines.py`/`validate.py`,
refazendo a base); depois coroa (bulbo branco + coroa vermelha com voluta) e saiote (pano enrolado com diagonal, pernas
visíveis), uma por rodada.

## Parte 4: instrumento trocado ("Sim, trocar") e rodada da coroa

Feito:
- `tools/canny_lines.py`: modo interno (`line_maps(..., inner=...)`, `figure_mask`, `thinned`, `hysteresis`; CLI
  `compare --inner`): contorno fora (máscara da figura erodida 4 px), limiar por caixa de item. `tools/validate.py` e
  `tools/item_pairs.py` usam quando o match spec tem `"lines": "inner"`; `tools/sheet_views.py` repassa `items` e
  `lines` do `.sheet.json` (antes, regenerar a prancha apagava os itens). O padrão (limiar global) não mudou.
- `horus_statue.match.json` e `horus_statue.sheet.json`: `"lines": "inner"` + `items`.

Base nova (F1 interno por item, média das 4 vistas, recalculada dos prints salvos):
| rodada | crown | head_wig | torso | kilt | legs | pedestal |
|---|---|---|---|---|---|---|
| s2_0 (r15) | 0,19 | 0,24 | 0,20 | 0,34 | 0,41 | 0,41 |
| s2_1 peruca em sino | 0,21 | 0,31 | 0,19 | 0,34 | 0,41 | 0,41 |
| s2_2 peruca justa | 0,31 | 0,38 | 0,20 | 0,34 | 0,41 | 0,41 |
| s2_3 coroa: bulbo liso, faixa a 5°, lâmina + voluta na frente-esquerda | 0,29 | 0,37 | 0,20 | 0,34 | 0,41 | 0,41 |

IoU da figura 0,91/0,89/0,89/0,83 (parado). Portão da etapa 2: 0,5 por item; nenhum passa.

Aprendizados:
- Com o modo interno, item que não mudou fica **idêntico** entre rodadas (kilt, legs, pedestal) e a peruca sobe na
  ordem do olho. A coroa da s2_2 subiu sem ter sido mexida porque a caixa dela pega o topo da peruca: caixas de
  itens não devem se sobrepor mais que uns pixels.
- Coroa s2_3 sem ganho (0,31 → 0,29), 1ª rodada sem ganho nesse item. Causa: modelei a partir da vista frontal. De
  perfil a referência é outra peça: duas pétalas largas (bulbo com a bola no topo de trás + folha da frente com a
  voluta) inclinadas para trás, sobre uma faixa fina (~0,35 m) a ~20°, mais larga que a faixa de 0,7 m que está no
  gerador. Próxima rodada da coroa: medir largura por linha nas 4 vistas (`figure_rows.py` na caixa da coroa) e
  refazer por perfis, não ajustar a atual.
- "Best move" da coroa de frente: (15, −1) px → F1 0,60. Deslocamento grande com ganho grande = massa no lugar errado
  (a folha/voluta), não linha faltando.
- Ambiente: no meio da rodada o Python 3.13 da máquina foi desinstalado por um instalador externo (apareceu o 3.15
  sem numpy/scipy/Pillow). `validate.py`, geradores e ferramentas de imagem dependem dessas três bibliotecas.

Pendências: reinstalar numpy, scipy e Pillow no Python novo; coroa por perfis medidos; saiote (pano enrolado com
diagonal, pernas visíveis); torso 0,20 é o item mais baixo (peitoral, colar e braços sem linha); FPS no fim.

## Parte 5: Python 3.15, coroa por perfis e saiote em camadas

Feito:
- numpy 2.5.5, scipy 1.18.1 e Pillow 13.0.0 instalados no Python 3.15 (`C:\Program Files\Python315\python.exe`, com
  OK do usuário). O `python` do Git Bash cai no atalho da loja: chamar pelo caminho ou `py -3.15`.
- `tools/validate.py`: coluna `silhouette IoU` por item na tabela Items quando o match spec tem
  `"silhouette": "background"` (silhueta dentro da caixa do item).
- `horus_statue_gen.py`: coroa por perfis medidos (bulbo em gota inclinado para a esquerda e para trás, bola r 0,26,
  pétala com voluta, faixa fina a 8°); saiote com duas camadas diagonais (`kilt_wrap_up`, `kilt_wrap_low`) e as
  nervuras em peça própria (`kilt_pleats`), só no pano de baixo.

| rodada | crown F1 / IoU | head_wig | torso | kilt | legs | pedestal |
|---|---|---|---|---|---|---|
| s2_3 | 0,29 / 0,79 | 0,37 | 0,20 | 0,34 | 0,41 | 0,41 |
| s2_4 coroa por perfis medidos | 0,26 / 0,85 | 0,36 | 0,20 | 0,34 | 0,41 | 0,41 |
| s2_5 saiote: 2 camadas diagonais | 0,26 | 0,36 | 0,19 | 0,25 | 0,39 | 0,42 |
| s2_6 saiote: bordas 0,35 m mais baixas | 0,26 | 0,36 | 0,19 | 0,28 | 0,37 | 0,42 |

Aprendizados:
- **Coroa: 2 rodadas sem ganho no F1 interno** (0,31 → 0,29 → 0,26) com a silhueta do item subindo (IoU 0,81 → 0,79
  → 0,85). O F1 interno da coroa mede ~4% de pixels de linha (o item mais ralo): o vinco entre bulbo e pétala e as
  bordas da faixa. Forma certa por fora não paga nesse número; falta o vinco no lugar certo.
- **Saiote: 2 rodadas abaixo da base** (0,34 → 0,25 → 0,28). As bordas diagonais existem na referência e agora no
  modelo, mas deslocadas 10 a 13 px (best move → 0,39 a 0,54). Um plano inclinado único não segue a borda curva do
  pano; e tirar as nervuras verticais do pano de cima apagou linhas que coincidiam por acaso.
- Medir vãos de silhueta por altura nas 4 vistas (frente/costas dão x, perfis dão y) acerta a massa (IoU) em uma
  rodada; não acerta linha interna.
- Nervura que começa no meio da superfície quebra a união com a casca (`non-manifold`): peça separada.
- Caixas de item vizinhas se contaminam: pernas mudaram 0,41 → 0,37 só com o saiote.

Regra 5 (platô) vale para os dois itens: parar e perguntar antes da 3ª rodada.

Pendências: decisão do usuário sobre a alavanca (ver fim da sessão); cabeça e torso não começados; FPS no fim.

## Parte 6: linhas internas pelo relevo projetado ("Sim, relevo projetado")

Feito:
- Saiote voltou ao estado da s2_4 (bloco canelado); a coroa por perfis ficou. As camadas diagonais saíram do gerador
  (histórico no comentário).
- `python tools/project_relief.py projetos/divine_triad/modelos/horus_statue.project.json` (Python 3.15, Blender 4.5):
  corpo 208 mil, acessórios 250 mil, cabeça 57 mil triângulos; fração dentro da figura 0,83 a 1,00 por vista.
- `projetos/divine_triad/validate.horus_statue_relief.json`: os mesmos planos com `--relief`.

F1 interno por item (média das 4 vistas), mesma geometria base:
| rodada | crown | head_wig | torso | kilt | legs | pedestal |
|---|---|---|---|---|---|---|
| s3_base (sem relevo) | 0,26 | 0,36 | 0,20 | 0,34 | 0,41 | 0,41 |
| s3_0 (`--relief`, depth 0,06) | 0,35 | 0,40 | 0,36 | 0,46 | 0,41 | 0,42 |

IoU da figura igual (0,91/0,90/0,89/0,84). Nenhum item passa 0,5 ainda; o pedestal é contexto e não recebe relevo.

Aprendizados:
- Uma rodada de relevo projetado rendeu mais que quatro de forma paramétrica (torso +0,16, saiote +0,12, coroa
  +0,09): linha interna de pano, músculo e vinco é assunto de entalhe, não de primitiva.
- Saiote: cobertura 0,52 a 0,64, precisão 0,35 a 0,43. Sobra linha: as nervuras verticais modeladas competem com as
  do relevo. Próxima alavanca: casca lisa no saiote e deixar o relevo desenhar as pregas.
- Coroa de frente/esquerda segue baixa (0,28/0,20) com best move de 14 px: o relevo cai sobre massa deslocada; forma
  antes de entalhe continua valendo por item.
- A olho o relevo é ruidoso e come o rosto do falcão na vista frontal (cabeça: 0 vértices vistos de costas, 0,83 a
  0,85 dentro da figura de perfil). O número sobe, o rosto piora: cabeça fora do relevo até a forma dela fechar.

Pendências: saiote liso + relevo; tirar a cabeça de `parts` do `.project.json` ou limitar por `z_range`; `depth` e
`soft` para reduzir ruído; revisor no modo `comparador` nos recortes; FPS no fim (515 mil triângulos com relevo).

## Parte 7: malha base por IA (permitida desde hoje, sem custo)

Decisões do usuário: trazer sugestões mesmo contra as preferências (memória); malha gerada por IA e malha pronta
permitidas **sem custo** (`CLAUDE.md` restrição 4, READMEs, `docs/pipeline.md` pt/en, regra `materiais-e-assets`).

Feito:
- `tools/ai_mesh.py`: envia as vistas ao Space `tencent/Hunyuan3D-2mv` (gradio_client, anônimo) e salva `.glb` +
  `.origem.json`. Hórus: 4 vistas, 30 passos, octree 384, seed 1234 → 487 mil faces em ~10 s.
- `tools/blender_fit_mesh.py`: escala/posição no quadro do Sculta, corte de triângulos, material com nome da biblioteca.
- `horus_statue.gd --ai` carrega `gerado/horus_statue_ai_fit.glb` (200 mil tris); configs
  `validate.horus_statue_ai.json` e `validate.horus_statue_ai_relief.json`; `modelos/horus_statue_ai.project.json`.
- `gerado/ORIGEM.md`; a malha crua fica em `gerado/ai_src/` com `.gdignore`.

F1 interno por item (média das 4 vistas) e silhueta da figura (frente/esq/costas/dir):
| variante | crown | head_wig | torso | kilt | legs | pedestal | IoU figura |
|---|---|---|---|---|---|---|---|
| modelado (s3_base) | 0,26 | 0,36 | 0,20 | 0,34 | 0,41 | 0,41 | 0,91/0,90/0,89/0,84 |
| modelado + relevo (s3_0) | 0,35 | 0,40 | 0,36 | 0,46 | 0,41 | 0,42 | igual |
| IA (ai_0) | 0,18 | 0,30 | 0,21 | 0,20 | 0,38 | 0,56 | 0,90/0,83/0,91/0,81 |
| IA + relevo (ai_1) | 0,27 | 0,35 | 0,32 | 0,39 | 0,39 | 0,54 | 0,90/0,83/0,90/0,82 |

Aprendizados:
- A malha de IA acerta a **forma lida a olho** (coroa com voluta, bico, pano enrolado com borda diagonal, mão) em 10 s,
  o que quatro rodadas paramétricas não deram. No portão ela **não** ganha: é lisa (pouca linha interna) e os perfis
  não batem com a prancha (IoU 0,83/0,81; dentro da figura 0,79/0,83 no relevo), porque a prancha é inconsistente
  entre vistas e o modelo concilia do jeito dele.
- O F1 interno premia linha no lugar, não forma bonita: modelado + relevo tem número maior e aparência pior (rosto
  comido, nervuras). Número e olho divergem aqui; precisa do revisor comparador antes de escolher a base.
- Relevo projetado em cima da malha de IA deixa a superfície encaroçada (depth 0,06 é demais para malha já orgânica).
- Malha crua de IA (487 mil faces, não indexada) trava o `--import` do Godot por 10+ min: guardar em pasta com
  `.gdignore` e importar só a versão ajustada/decimada.
- Ajuste por altura única deixa peças internas 7 a 16 px baixas (best move): falta ajuste por vista (escala x/y
  separada) ou por marcos (cinto, ombro).

Pendências: gerar de novo com mais detalhe (octree 512, 50 passos, ou Space do Hunyuan3D 2.1); ajuste não uniforme
em `blender_fit_mesh.py`; relevo mais raso (`depth` 0,02) só em pano e peruca; revisor comparador para escolher a
base; FPS no fim.

## Parte 8: base de IA escolhida ("Sim, base de IA"), mais detalhe e ajuste por faixa de altura

Feito:
- Nova geração: 50 passos, octree 512 → 874 mil faces (`gerado/ai_src/horus_statue_ai_hd.glb`), cortada para 300 mil.
- `tools/blender_fit_mesh.py`: `--size=x,y` (estica a caixa) e `--conform=<spans.json>` (por faixa de altura, casa a
  extensão da malha em x e y com a da prancha; suavizado em 0,4 m, escala limitada a 1/1,3..1,3).
- `tools/sheet_spans.py`: tira esses vãos das vistas frente e esquerda de um `.project.json`.
- Relevo raso (`depth` 0,03, `soft` 1,2) em `horus_statue_ai.project.json`.

| rodada | IoU figura (f/e/c/d) | crown | head_wig | torso | kilt | legs | pedestal |
|---|---|---|---|---|---|---|---|
| ai_0 (384, escala única) | 0,90/0,83/0,91/0,81 | 0,18 | 0,30 | 0,21 | 0,20 | 0,38 | 0,56 |
| ai_2 (512, `--size`) | 0,89/0,78/0,90/0,81 | 0,20 | 0,29 | 0,28 | 0,24 | 0,35 | 0,52 |
| ai_3 (512, `--conform`) | 0,92/0,92/0,89/0,85 | 0,19 | 0,24 | 0,26 | 0,26 | 0,36 | 0,57 |
| ai_4 (ai_3 + relevo 0,03) | 0,92/0,92/0,89/0,85 | 0,23 | 0,25 | 0,27 | 0,27 | 0,37 | 0,54 |

Aprendizados:
- `--size` (caixa inteira) piora o perfil: a caixa é do pedestal e do braço, o corpo engorda. `--conform` por faixa de
  altura deu a melhor silhueta do projeto (perfil esquerdo 0,78 → 0,92) em uma chamada.
- Octree 512 e 50 passos não trouxeram detalhe fino: a malha continua lisa (sem mechas, pregas, músculo). O limite é
  do modelo de forma, não do parâmetro.
- Relevo raso quase não muda o F1 (+0,01 a +0,04): com `cell` 0,04 a malha é refeita em 178 mil triângulos e o
  entalhe de 3 cm some na iluminação do clay.
- Etapa 1 (forma primária) fecha com a base de IA + conform; o detalhe fino (etapas 2-3) não vem de geometria da IA.

Pendências: detalhe fino por textura/normal (gerar a versão texturizada do Hunyuan, `/generation_all`, ou assar
normal a partir das vistas) em vez de deslocar vértice; revisor comparador; FPS no fim.

## Parte 9: detalhe fino por cor projetada das vistas

O MCP do Blender (conectado hoje) só executa `bpy`, lê a cena e tira prints: nada de gerador ou acervo. A geração
texturizada do Space (`/generation_all`) falha no servidor (`Unknown format for load: ply`); `tools/ai_mesh.py
--texture` ficou pronto para quando voltar.

Feito:
- `tools/blender_project_relief.py`: com `"color": true` no `.project.json`, além do relevo, mistura a cor das vistas
  (linear, peso `facing^4`, só dentro da figura e sem oclusão) num atributo de cor por vértice (`COLOR_0` do `.glb`).
- `horus_statue.gd --paint`: material com `vertex_color_use_as_albedo` na malha com relevo (exceção à restrição 3,
  só para a base de IA).
- `validate.horus_statue_ai_paint.json`: `--ai --relief --paint`, sem `--clay`. `horus_statue_ai.project.json`:
  `color` true, `cell` 0,03, `max_tris` 600 mil → 537 mil triângulos, cor em 82% dos vértices.

| rodada | IoU figura | crown | head_wig | torso | kilt | legs | pedestal |
|---|---|---|---|---|---|---|---|
| ai_4 (clay, relevo 0,03) | 0,92/0,92/0,89/0,85 | 0,23 | 0,25 | 0,27 | 0,27 | 0,37 | 0,54 |
| ai_5 (cor projetada, sem clay) | 0,92/0,92/0,89/0,85 | 0,58 | 0,71 | 0,67 | 0,71 | 0,61 | 0,72 |

Todos os itens passam 0,5. **Ressalva do instrumento:** ai_5 não é clay; as linhas vêm da cor da própria referência
projetada, então o número mede alinhamento da projeção (etapa 4, material), não forma entalhada (etapa 2). As
rodadas em clay continuam não passando.

Aprendizados:
- Para peça vinda de prancha, o caminho que fecha é: malha de IA (forma) → `--conform` (silhueta) → cor das vistas
  por vértice (detalhe). Três chamadas, sem rodada de modelagem.
- Vértice a 0,03 m já esgota a prancha (40 px/m): mais malha não traz mais detalhe, prancha maior sim.
- Defeitos visíveis: franja clara nas bordas (cor do fundo vazando perto do contorno), 18% dos vértices sem vista
  recebem a cor média, e a luz pintada da prancha fica assada (sombra não acompanha o sol da cena).
- 3/4 (ângulo fora da prancha) segura: emendas entre vistas aparecem no braço e na coroa.

Pendências: erodir a máscara de cor (franja); prancha em resolução maior; tirar a luz assada (dividir pela
luminância de baixa frequência) antes de usar no templo; cortar triângulos e medir FPS; revisor comparador.

## Parte 10: franja, vértices sem vista e luz pintada ("Sim, corrigir")

Feito em `tools/blender_project_relief.py` (chaves novas do `.project.json`, documentadas em `tools/project_relief.py`):
- `color_margin` (3 px): não pinta perto do contorno; `color_bg_dist` (0,22 linear): descarta pixel com cor próxima
  do fundo (mediana da borda da imagem).
- Vértice que nenhuma vista pinta recebe a cor dos vizinhos pelas arestas (até 60 passos), não a média da pedra.
- `delight` (0,7) e `delight_radius` (0,6 m): divide a cor pela luminância de baixa frequência dentro da figura.

| rodada | crown | head_wig | torso | kilt | legs | pedestal | vértices claros (cor do fundo) |
|---|---|---|---|---|---|---|---|
| ai_5 | 0,58 | 0,71 | 0,67 | 0,71 | 0,61 | 0,72 | (não medido) |
| ai_6 margem + vizinhos + delight | 0,58 | 0,71 | 0,69 | 0,70 | 0,61 | 0,72 | 14 974 |
| ai_7 + rejeição pela cor do fundo | 0,55 | 0,70 | 0,68 | 0,71 | 0,62 | 0,73 | 331 |

Silhueta igual (0,92/0,92/0,89/0,85). F1 parado dentro do ruído; o ganho é visual (mancha clara no braço e no furo
da voluta sumiu, luz mais uniforme).

Aprendizados:
- A franja não era o contorno: erodir a máscara (ai_6) não resolveu. Era o fundo aparecendo em vãos da prancha que a
  malha fecha (entre braço e tronco) e que a máscara por tolerância conta como figura. Rejeitar pela cor resolve.
- Defeito de cor se mede contando vértices com luminância acima do máximo da pedra, não pelo F1 (que nem se mexeu).
- Sobra: perfis com braço em posição diferente da prancha duplicam detalhe (mão direita no perfil); 23% dos vértices
  dependem do preenchimento por vizinhos.

Pendências: levar ao templo (cortar triângulos, luz do preset, medir FPS no fim); prancha em resolução maior;
revisor comparador.

## Parte 11: vistas 4K separadas e textura assada ("ta muito melhor, mas ta grotesco")

Diagnóstico do "grotesco": prancha a 40 px/m (rosto com ~40 px), cor pintada em feições da malha que não coincidem
com as da prancha, relevo raso encaroçando. O usuário mandou quatro vistas separadas de 2160×3840 (`Horus_4K.zip`,
228 px/m), guardadas em `360/horus_4k/` (com `.gdignore`). É um desenho novo (pilar dorsal, pedestal com outro friso).

Feito:
- `tools/views_to_refs.py`: vistas separadas → recortes na geometria da cena (base do pedestal no centro = x 0/y 0),
  em duas escalas: `modelos/horus_statue_4k.<vista>.ref.png` (40 px/m, validação) e
  `360/horus_4k/horus_statue_4k.<vista>.hi.png` (160 px/m, cor e entrada da IA).
- Malha nova no Hunyuan3D-2mv com as vistas `.hi` (`ai_src/horus_statue_4k_ai.glb`, 970 mil faces) → ajuste com
  `--conform` → `gerado/horus_statue_4k_fit.glb`.
- `tools/blender_project_texture.py` (chave `"texture": 4096` do `.project.json`): cor assada em textura por texel
  (posição e normal por Cycles, oclusão por buffer de profundidade, pull-push nos texels sem vista) →
  `gerado/horus_statue_4k_paint.glb`. Sem relevo (`depth` 0).
- `horus_statue.gd`: `--ai=<nome>` escolhe `gerado/<nome>_fit.glb`; com `--paint` carrega `<nome>_paint.glb`.

| rodada | IoU f/e/c/d | crown | head_wig | torso | kilt | legs | pedestal |
|---|---|---|---|---|---|---|---|
| k_0 malha 4K em clay | 0,91/0,92/0,87/0,82 | | | | | | |
| k_1 textura 4096 | 0,91/0,91/0,87/0,82 | 0,44 | 0,46 | 0,46 | 0,36 | 0,39 | 0,62 |

Aprendizados:
- **Resolução da entrada não melhora a forma do Hunyuan3D-2mv**: a malha das vistas 4K saiu tão em blocos quanto a
  da prancha (o modelo reduz a entrada). Vista 4K só rende na cor.
- **Cor por vértice tem teto de ~45 px/m** (600 mil triângulos num colosso de 16 m); textura 4096 dá ~250 px/m.
- Cota anônima do ZeroGPU: ~1 geração por dia nesta sessão; a segunda foi recusada (pede token do Hugging Face).
- Textura nítida sobre malha em blocos fica boa de frente e errada em 3/4 (rosto deformado, emendas entre vistas):
  o limite agora é a geometria, não a cor. F1 pintado mede alinhamento da projeção, não forma.
- `clip_pct` 7–8% nas vistas pintadas: luz do estúdio somada à luz que sobra na textura.

Pendências: gerador com geometria fiel (TRELLIS/Hunyuan3D 2.1+ com token gratuito do usuário, ou site com conta do
usuário); emendas entre vistas; estouro de luz; templo; FPS no fim.

## Parte 12: "gêmeo siamês" e descarte da rodada 4K

O usuário apontou no 3/4 pintado um segundo braço atrás do braço caído ("parece gêmeo siamês"). Conferido no perfil
em clay (`k_0/left_desktop_vs_ref.png`): na malha o braço caído fica à frente do corpo; na vista de perfil ele fica
no meio. A cor do perfil pintou o braço desenhado no tronco e no pilar atrás do braço da malha. O erro foi da
projeção, não só do gerador: `--conform` casa a silhueta externa por faixa de altura e não garante que braço, bico e
cinto estejam onde a imagem os mostra. Meu primeiro diagnóstico ("é o limite do gerador") estava incompleto.

Apagado a pedido: `gerado/horus_statue_4k_fit.glb`, `gerado/horus_statue_4k_paint.glb` + `_albedo.png`,
`gerado/ai_src/horus_statue_4k_ai.glb` (+ `.origem.json`). Ficam as imagens 4K (`360/horus_4k/`), os recortes
(`modelos/horus_statue_4k.*.ref.png`), o `.project.json`, os `validate.horus_statue_4k*.json` e as ferramentas.

Aprendizados:
- **IoU de silhueta alto não autoriza pintar.** 0,91/0,92 com o braço 1 m fora do lugar no perfil: membro que se
  sobrepõe ao tronco numa vista não aparece na silhueta. Antes de projetar cor, conferir em clay, vista por vista, que
  cada membro e a cabeça coincidem (blend 50% do `_vs_ref.png`); onde não coincide, não pintar (textura do próprio
  gerador ou material da biblioteca).
- Sintoma de registro errado: membro ou feição **duplicada** em 3/4 (um de geometria, um pintado logo atrás).
- Olhar o 3/4 pintado com atenção antes de relatar: eu descrevi "rosto deforma e emendas" e não vi o braço duplo.

Pendências: nova malha com geometria fiel (outro gerador; cota anônima do Hunyuan esgotada em 2026-12-11), seguindo
a ordem malha → conferência em clay por membro → cor.

## Parte 13: vistas 4K das três figuras como referência padrão

Pedido: importar `Horus_4K.zip`, `Osiris_4K.zip`, `Isis_4K.zip`, apagar referências corrompidas ou confusas e
torná-las padrão. O zip do Hórus é idêntico (md5) ao já importado.

- `360/horus/`, `360/osiris/`, `360/isis/`: quatro vistas de 2160×3840 cada (`.gdignore`).
- `modelos/<figura>_statue.views.json` + `tools/views_to_refs.py <json>`: recortes `ref` (40 px/m) e `hi` (160 px/m).
  Altura 15,79 m para as três (convenção da prancha, pedestal ao topo da coroa; Ísis e Osíris sem medida própria).
- Apagados: as três pranchas antigas de `360/` (+ `.import`), `horus_statue.sheet.json`, recortes da prancha antiga,
  os arquivos `horus_statue_4k.*` (viraram `horus_statue.*`), `validate.horus_statue_4k*.json` e
  `validate.horus_statue_ai_relief.json`. Tudo recuperável do commit `7884c32`.
- `horus_statue_ai.project.json` agora usa as vistas `hi` e textura assada; `validate.horus_statue_ai_paint.json` sem `--relief`.

Aprendizado: referência tem um nome só. Manter `horus_statue.*` e `horus_statue_4k.*` lado a lado deixou configs
apontando para desenhos diferentes da mesma peça; ao trocar a referência, sobrescrever o nome padrão e apagar a antiga.

Pendências: nova linha de base de `validate.horus_statue.json` contra as vistas novas; cenas e `match.json` de Ísis e
Osíris; malha de IA nova (as do disco são da prancha antiga).

Linha de base das peças modeladas contra as vistas novas (`std_0`, clay): IoU 0,83/0,72/0,84/0,73 (frente/esquerda/
costas/direita); contra a prancha antiga era 0,91/0,90/0,89/0,84. A queda é a troca de desenho, não regressão.

## Parte 14: limpeza e decisão de seguir offline

O usuário decidiu tentar só com o que roda offline, a partir das vistas novas. Apagados: `gerado/ai_src/` (malhas
cruas do Hunyuan3D e `.origem.json`), `gerado/horus_statue_ai_fit*.glb`, `validate.horus_statue_ai*.json`,
`modelos/horus_statue_ai.project.json` e os relevos projetados `gerado/horus_statue*_relief.glb` (derivados da prancha
antiga). `gerado/ORIGEM.md` ficou só com o histórico. Ferramentas de IA e de projeção continuam em `tools/`.

Próximo passo (outro agente): Hórus isolado contra as vistas 4K só com Sculta + MPFB + Blender, pelo fluxo por
etapas, com conferência por membro em clay antes de qualquer cor.
