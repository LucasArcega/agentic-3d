---
paths:
  - "shared/outdoor_*.tscn"
  - "shared/env_*.tres"
  - "shared/camera_*.tres"
  - "shared/materials/**"
  - "shared/*.gdshader"
  - "shared/*.gd"
  - "projetos/**/*.gd"
  - "projetos/**/*.sculta"
  - "projetos/**/validate.json"
---
# Regras: realismo nível 4 (ultra-realista, look Octane) — só desktop

Vale para projeto com `"realism_level": 4` no `validate.json`. O nível 4 é **só desktop (Forward+)**: sem prints,
orçamento de triângulos nem exportação da web (o `validate.py` já pula). Recursos só do Forward+ (SDFGI, VoxelGI,
névoa volumétrica, SSIL, SSR, TAA, `light_size`) podem ser usados à vontade; a checagem de renderizador só continua
necessária em peça de `shared/` usada também por projeto de nível < 4. Os 24 FPS do desktop continuam valendo.

## Dois modos (`"realism_mode"` no `validate.json`)
Projeto que nasce de imagem segue também `.claude/rules/staged-match.md`: etapas em ordem fixa com portão, peça-herói
primeiro, um item por vez, métricas congeladas (o SSIM do quadro inteiro é só relatório), revisor como comparador.
O nível 4 tem dois alvos que não se misturam; o projeto escolhe um. Cobrar os dois ao mesmo tempo trava: com
referência estilizada (arte conceitual dourada), "pedra neutra" e "igual à referência" puxam a cor para lados opostos
e o revisor vira pêndulo (`divine_triad`, 2026-12-10: 9 rodadas entre 6 e 8/10).
- **`"photo"` (padrão): fotorrealismo.** Tem que parecer foto, mesmo que fuja da referência. Vale o portão de 10
  itens abaixo; a referência só fixa câmera e composição. Cor e superfície se julgam pela física (pedra quase neutra,
  dominante medida em foto real do lugar), sem mostrar a referência ao revisor nesses itens.
- **`"match"`: igual à referência.** Tem que parecer a imagem, inclusive a estilização (gradação dourada, saturação,
  entalhe exagerado). Aceite **por número**, não por revisor: silhueta por figura (IoU da máscara render × referência,
  meta ≥ 0,8), cor por região (ΔE médio em CIELAB de céu, pedra e chão, meta ≤ 10) e linhas por item (F1 e cobertura
  Canny). O SSIM sai no relatório e só vira meta se o `regions.json` trouxer `ssim_min` (prancha de modelo em clay). `cast_max`/`chroma_mid_max` vêm da própria referência. O `visual-reviewer` entra só no modo `referência`,
  para dizer onde corrigir; as regras de cor neutra abaixo não se aplicam. No `validate.py`: o shot com `"ref"`
  ganha `"match": "<peca>.regions.json"` (caixas desenhadas uma vez sobre a referência, em pixels dela: `figures` onde
  a figura está contra o céu, `regions` de cor, `targets`). Relatório: tabela "Match (reference)" e
  `<shot>_match.png` (vermelho = só na referência, verde = só no render, amarelo = os dois). Em `"photo"` a tabela sai
  só como informação; em `"match"` cada meta não cumprida é erro (código de saída 1).
- O overlay de silhueta mostra **deslocamento**, não só forma: no `divine_triad` a Ísis estava ~60 px à direita da
  referência (IoU 0,45) e o Hórus à esquerda; corrigir posição vem antes de esculpir. Centróide e largura por faixa
  de 80 px (render × referência) dão o quanto mover/escalar; aplicar na cena como transformação do grupo inteiro
  (corpo + acessórios) em torno do pé (`FIT` em `temple.gd`: pivô, escala, deslocamento, inclinação opcional).
  Ísis 0,45 → 0,8, Osíris 0,79 → 0,8+ (braços do MPFB mais junto ao tronco), Hórus 0,64 → 0,8+ em 4 rodadas.
- **Cor por razão linear:** média sRGB→linear da região na referência ÷ no render = fator por canal do `tint`;
  aplicar com amortecimento (expoente 0,6–0,8) converge em 2–3 rodadas (pedra ΔE 29 → 3). Quando mexer no tint não
  move a medida, a cor não vem do albedo: confira com tint preto/verde de teste (no `divine_triad` era a areia do pé
  cobrindo a pedra inteira e o reflexo do céu).
- **Um item por vez, por linhas (Canny):** `items` no `regions.json` (uma caixa por peça) e `tools/canny_lines.py`
  (dentro do `validate.py`): F1 de linhas, cobertura, precisão e melhor deslocamento por peça. Ordem por peça:
  posição/escala/giro até o deslocamento sugerido ficar ≤ 3 px, depois entalhe (cobertura). Estelas do
  `divine_triad`: 0,40/0,53 → 0,62/0,73 em 6 rodadas (areia do pé que pintava 1,5 m, painel maior, fundo
  `sandstone_recess`, giro de 12° para a avenida, posição). Deslocamento lido numa forma errada é ruído.
- **Mapas clássicos por item** (`tools/control_maps.py`, no `validate.py`): linhas paralelas ref × render dizem o que
  falta contar (colunas de glifos, degraus, pregas); a grade de ΔE diz para que lado a cor erra em cada célula, sem
  caixa desenhada (areia do `divine_triad`: `b−10…−20` = menos amarela; terraço `L+10…+18` = névoa clareando).
- **Render na proporção da referência:** janela maior que a tela sai cortada e desloca tudo 2–3% na horizontal; os
  ajustes `FIT` feitos assim ficam errados (o `validate.py` acusa).
- **Teto do SSIM:** textura aleatória (ripples de areia, poros de rocha) não correlaciona pixel a pixel com a
  referência; com ~1/3 do quadro em areia o SSIM a 256 px ficou em 0,39–0,40 em 8 rodadas, mesmo com estelas,
  rochas e figuras ajustadas (contraste local do render ~60% do da referência; subir contraste global não ajudou).
  A meta 0,5 exige casar estrutura fina (entalhes, cristas de duna, rochas no lugar), não parâmetro.
- **Prancha de modelo (várias vistas):** forma antes de textura: render `--clay` + `lowpass_px` igual nas duas
  imagens; câmera `--tele`, nunca `--ortho` (o ortográfico do Godot perde sombra e SSAO e apaga entalhe). Medir o teto
  do SSIM (referência × ela mesma sem textura) e decompô-lo antes de mexer em luz (`docs/validacao-e-exportacao.md`).

Origem: auditorias de realismo do castelo e do `divine_triad` (2026-12-10). Cada regra é algo que um traçador de caminhos (Octane, Cycles)
faz sozinho e que o Godot precisa imitar.

## Luz
- **A luz sempre rebate:** SDFGI + VoxelGI (cache `--bake-gi`) + SSIL ligados; luz ambiente vinda do céu. Primeiro
  plano preto é falha, não "clima noturno": no orçamento, `black_pct` ≤ 5% (pixels com L* < 3).
- **Toda luz tem tamanho:** luz pequena (lampião, vela, janela) com `light_size` > 0 (sombra suave, PCSS) ou sem
  sombra. Sombra de contorno poligonal duro é falha.
- **Emissivo ilumina o entorno:** toda fonte emissiva visível tem uma luz real perto (poça de luz no chão/parede) e
  brilho (`glow`) que pegue nela. Retângulo emissivo sem halo denuncia CG.
- **Sol que esculpe:** luz do dia com sol a 30–35° de elevação e lateral à câmera; a 45° de frente os corpos ficam
  chapados (sombra curta, sem modelado). `light_angular_distance` ≤ 0,4 para sombra nítida ao meio-dia.
- **Contato:** onde uma peça encosta em outra ou no chão há oclusão (`AOVolume`, SSAO) e transição (sujeira, musgo,
  detrito). Nada "colado" sobre o terreno.

## Câmera e cor
- **Câmera física:** exposição fixa por enquadramento, tonemap AgX, sem estouro (`clip_pct` ≤ 1%).
- **Balanço de branco:** superfície neutra (reboco, pedra clara, nuvem) sai quase neutra; o clima vem do contraste
  entre luz fria do céu e luz quente das fontes, não de pintar a cena inteira de uma cor. Orçamento: `cast` ≤ 15 e
  `chroma_mid` ≤ 30 (CIELAB, meios-tons). Gradação de cor deliberada pode subir `cast_max` no `image_budget`, com o
  porquê na nota de sessão.
- **Cast medido ≠ problema de cor:** em cena de cor dominante real (deserto, pôr do sol) meça a própria referência
  (`image_metrics`) e suba `cast_max`/`chroma_mid_max` até ela, com o porquê. O defeito real costuma ser **pedra, chão
  e pavimento com o mesmo matiz e valor**: separe-os (pedra mais pálida e menos saturada que a areia). Enquadramento
  de perto só de chão colorido estoura o cast por definição: inclua céu ou pedra no quadro.
- **Lente:** brilho em fontes fortes, profundidade de campo leve em plano próximo, `FilmFinish` (grão, vinheta)
  discreto.

## Atmosfera
- Névoa em camadas que dá profundidade sem engolir forma: silhuetas a 300 m+ ainda legíveis. Névoa densa que esconde
  falta de detalhe é falha.
- Céu é a fonte de luz ambiente: a cor do céu e a das sombras precisam concordar.

- Poeira/névoa rasante no chão (FogVolume baixo e largo, maior que o alcance da câmera, senão a borda aparece como
  faixa no horizonte) + poeira soprada local onde a referência mostra.
- Mesas e montanhas distantes: perfis variados (nunca o mesmo trapézio repetido).

## Superfície (complementa o que o `plan-verifier` cobra do plano no nível 4)
- Chanfro/raio em toda aresta visível (a aresta pega brilho).
- Material nunca uniforme: variação de cor e rugosidade dentro do mesmo material; cor base dentro da faixa PBR (nada
  de vermelho/laranja saturado chapado em telha ou reboco).
- Imperfeição localizada: escorrido de chuva sob peitoris e beirais, sujeira na base, musgo no lado úmido, lascas em
  quinas. Remendo de outro material com borda irregular, nunca retângulo colado.
- **Textura de foto com manchas fortes lê como camuflagem** em peça grande: `albedo_contrast` < 1 no material e a
  variação vindo de escala grande (`strata_amount`, bandas horizontais em arenito/rocha sedimentar).
- **Face para cima acumula pó** (`dust_amount`): dobras, ressaltos e topos clareiam para a cor da areia.
- **Areia tem ripples** (`ripple_amount`, normal procedural que some com a distância) e dunas com cristas; areia lisa
  lê como plano.
- **Erro de modelo lê pior que falta de detalhe:** peça anexa a grupo movido (aba, cabelo) que fica para trás, furo
  redondo onde devia haver perda de bloco angulosa, relevo fino que vira risco. Conferir o modelo em vista de 3/4
  frente **e** 3/4 trás antes de aceitar.
- Rocha natural: angulosa, em estratos desiguais, em clusters que enquadram a cena; nunca blocos arredondados
  isolados nem "cubinhos" espalhados (fragmento < 0,2 m some, metade dos fragmentos meio enterrada).
- **Contato vem de transição, não de mais objetos:** areia subindo na peça (`foot_sand_*`), gradiente de sujeira,
  oclusão. Fragmento solto < ~0,5 m (cubo ou lasca) lê como "dado repetido" e piora a variação (`divine_triad`
  final23/24). Peça solta sobre duna fica na altura do **monte**, não do terreno, senão some enterrada.
- **Ripple de areia natural:** perfil assimétrico (rampa longa a barlavento, face curta a sotavento), amplitude em
  manchas e direção que gira com ruído largo; seno constante lê como "onda impressa".
- **Mancha que parece ferrugem:** recorte o print antes de mexer no shader. No `divine_triad` eram cavidades do relevo
  iluminadas pelo rebote laranja da areia (GI), não as rachaduras; escurecer rachadura/lasca para tom neutro
  (`shade_neutral`) evita o laranja saturado de multiplicar a cor.
- **Figura: o limite é a forma.** Corpo do MPFB é humano naturalista; colosso estilizado (ombros de bloco, pregas
  fundas, desgaste) não sai de alargar ou alongar (45–60% de semelhança em 4 tentativas): precisa de escultura.
- Pavimento antigo: lajes de tamanhos variados, desnível ±4 cm, quinas lascadas, rachadura em zigue-zague, lajes
  faltando e areia nas juntas.
- **Figura humana não sai do Sculta** (tubos sem fusão): corpo base do MPFB posado por `tools/blender_figure.py`
  (articulações = as do plano, acessórios no Sculta, roupa abraçando as seções medidas do corpo).
- Cabeça de animal e forma orgânica fora do corpo humano: metaballs por `tools/blender_sculpt.py` (não Sculta).
- **Figura viva vem do detalhe, não do volume** (lição do Davi): músculo natural (macro ~0,6–0,8, nunca tudo no
  máximo); contrapposto (peso numa perna, quadril e ombros inclinados em sentidos opostos, coluna em S); torção leve
  entre tronco e cabeça; olhar com direção; um lado em esforço e o outro em repouso; cabeça e mãos um pouco maiores
  quando a figura é vista de baixo; pele que deixa a luz ler a anatomia (estrato e ruído fracos no corpo). Tendões e veias (`reliefs` do
  `blender_figure.py`) só onde há esforço; em colosso de pedra lê mais músculo definido e desgaste do que veia.
- Detalhe que se vê de perto vem de geometria ou normal/parallax da biblioteca. Entalhe único de uma superfície
  (glifos, friso, painel): `tools/relief_panel.py` (`staged-match.md`, regra 6). Se nenhum chega, é candidato à etapa
  Blender (skill `realism-audit`).

## Variação
- Nada idêntico lado a lado: instâncias (árvores, lucarnas, ameias, pedras) com escala, rotação e, quando couber,
  espécie/forma sorteadas com semente fixa.

## Como conferir
- **Revisor no Opus** (`model: opus` no `visual-reviewer`). No mesmo `final28`, 3 Sonnet deram 7/10 com o item de
  cor oscilando entre rodadas; 3 Opus concordaram entre si item a item (7/10) e acharam defeitos finos que o Sonnet
  não via (haste vertical na face do pedestal, risco horizontal nas mesas, reflexo azul no topo da plataforma).
- **Revisor por recorte nas etapas de construção:** modo `comparador` com um `<shot>_pairs/<item>_pair.png` por
  chamada, sem nota (`staged-match.md`, regra 8). O portão abaixo só fecha o quadro inteiro.
- **Três revisores, maioria por item.** Um `visual-reviewer` sozinho oscila uns 2 itens entre rodadas iguais
  (final19 8/10 × final20 6/10 sem mudança que justifique). Rode 3 em paralelo com o mesmo pedido e decida cada item
  por maioria; o que os três dizem é sinal, o que um diz é ruído.
- **Pêndulo e platô:** queixa que troca de lado entre rodadas (pedra "pálida demais" → "dourada demais") quer dizer
  que o valor já está perto; pare de mexer nele. Duas rodadas seguidas sem subir o placar = trocar de alavanca
  (geometria, escultura) ou parar e perguntar, não uma terceira variação de parâmetro.
- **FPS só no fecho:** `--full` a cada rodada não informa nada quando o desempenho sobra; meça no fim.
- **`--skip-import` não reimporta `.glb` mudado:** depois de regenerar modelo, `--import` 2× antes do print.
- `python tools/validate.py <p>`: tabela "Image (desktop)" no `report.md`; acima do orçamento = código de saída 1.
- Skill `realism-audit`: o `visual-reviewer` passa o portão do nível 4 (cada seção acima: passa/falha por print).
