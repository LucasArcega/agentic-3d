# 2026-12-10: plano → modelo (primeira cena completa)

Pedido: `/plan-to-model divine_triad`, ou seja, transformar o plano da imagem em modelos e cena.
Snapshot antes: nenhum (projeto sem cena).

## Feito
1. `plan_check`: 0 erros e 5 avisos (pontas do terraço rasas, cabeça e coroa de Osíris baixas, estela P10.3).
2. **Base:**
   - preset `shared/outdoor_desert_noon.tscn` + `env_desert_noon.tres` + `camera_desert.tres`;
   - materiais `sandstone` (worn_rock_natural_01), `paving` (sandstone_cracks), `rock_desert` (rock_06; cliff_side saiu vermelho-coral) e `sand` (sand_02), todos 2k;
   - `tools/gen_dunes.py`, que grava o mesmo `terrain.bin` do `TerrainData`;
   - cena `temple.tscn/.gd` e `validate.json` com o enquadramento da referência.
3. **Modelos e voltas de aceite** (caixas do JSON, tolerância de 5% e 0,1 m):

   | Modelo | IA | Voltas | Observação |
   |---|---|---|---|
   | terrace | Sonnet | 2 | relevos de figuras, hieróglifos e chanfros na 2ª volta |
   | central_pedestal | Sonnet | 1 | — |
   | avenue | Sonnet | 1 | — |
   | rocks | Sonnet | 2 | a 1ª volta só fez o maciço; a 2ª trouxe P11.3–P11.10 e as mesas |
   | anubis_jackal | Opus | 1 | — |
   | horus_colossus | Opus | 2 | cabeça de falcão, coroa, tronco, mão e pregas |
   | isis_colossus | Opus | 2 | silhueta feminina, bloco de 8 m, peruca e braços |
   | osiris_bust | Opus | 3 | lascas viravam "rosto" no peito; cabeça escondida atrás do peito na câmera baixa (foi 1 m para a frente) |

4. **Geradores:** cada `.sculta` tem gerador salvo ao lado (`<modelo>_gen.py`, `gen_avenue.py`), e todos reproduzem o arquivo. Os dois primeiros tinham ficado no scratchpad e foram trazidos para o projeto.
5. **Rodadas de correção com `visual-reviewer` (modo referência):**
   - areia recolorida, medida por amostra de pixel contra a referência;
   - dunas pequenas perto da avenida;
   - rocha trocada;
   - sol mais forte e ambiente mais fraco (modelado);
   - perspectiva aérea;
   - mesas distantes com textura grossa.
6. **Nível 4:** a regra nova `realismo-nivel-4.md`, criada em outra sessão no mesmo dia, mandou o projeto para "só desktop". Por isso:
   - o ajuste de cor da web, que já estava calibrado, saiu;
   - o `image_budget` foi aberto para o deserto (cast ≤ 22, chroma ≤ 42);
   - sol e ambiente ficaram mais neutros, e o cast do enquadramento de referência caiu para 15,4 (a referência mede 15,9).

## Aprendizados
- **`ArchDetail` em peça gigante e distante:** as mesas (faces de 100 m) com ondulação de `rock_desert` viraram 1,23 M de triângulos. A cena tira do `ArchDetail` o que está longe. A ondulação de `sandstone` saiu da tabela (1,5 cm não se via e multiplicava triângulos).
- **Textura triplanar a 8 m de repetição em face de 100 m vira grade:** use uma cópia do material da biblioteca com `tex_scale` ~0,012.
- **Busto visto de baixo:** o rosto precisa estar no plano do peito, ou o peito o esconde na câmera da referência. Conferir de perto não basta; o aceite tem que olhar a câmera do plano.
- **Cor da areia:** a textura Poly Haven com tint perto de 1 saiu marrom-escura (133,93,62 contra 209,134,59). Precisou de tint (1,8; 1,3; 0,62), medido por amostra.
- **Orçamento de imagem de nível 4 numa cena monocromática:** meça primeiro a própria referência com `image_metrics`. Se ela passa do orçamento, o `image_budget` sobe até os valores dela, e o porquê fica aqui.
- **Os agentes `sculta-modeler` deixam o gerador no scratchpad se ninguém pedir:** o pedido agora diz onde salvar.
- **Armadilhas de Sculta:** comentário `#`, `at=` com 3 valores, `rot` em torno da origem, `loft` decima, `sphere(segs=8)`, tubos que se tocam, `bevel` em estrato fino. Foram para `docs/sculta.md` e `docs/en/sculta.md`.

## Medições
- **Desktop 1080p** (câmera da referência): 24,2 FPS (1% lento 23,5), GPU 14,1 ms.
- **Imagem de nível 4:** reference cast 15,4 / chroma 35,2; osiris 21,4 / 34,0; overview 21,5 / 31,4. Preto e estouro em 0.
- **Triângulos:** os modelos somam ~260 mil, mais as dunas com 513² × 2.
- **Web:** não se aplica (nível 4). Antes da mudança, a contagem tinha caído de 1,87 M para 361 mil tris.

## Pendências
- **Avisos do `plan_check`:**
  - a cabeça de Osíris já subiu e foi para a frente: refazer o `plan_check` com as caixas novas (o JSON ainda tem y=10 para cabeça, coroa e plumas);
  - as pontas do terraço continuam rasas.
- **Fora do plano (por ora):**
  - poeira volumétrica soprada (FogVolume, Forward+);
  - ripples da areia;
  - anatomia simplificada dos colossos;
  - relevos rasos demais para ler a 85 m (pedestal e terraço);
  - escurecimento de umidade nas bases;
  - areia nas cavidades.
- Rodar a skill `realism-audit` para o próximo nível.

## Auditoria de realismo (skill `realism-audit`, mesma data)
- Prints novos: entraram `horus`, `isis` e `stela` (de perto) no `validate.json`.
- Portão do nível 4: **falha** em Câmera/cor, Atmosfera, Superfície e Variação em todos os prints. Luz passa só em parte (sem preto, mas modelado plano).
- Semelhança com a referência: composição 70%, colossos 35–40%, dunas 30%, rochas 25%, céu 70%.
- O cast medido (15–24) é compatível com a referência (15,9). O problema real é que pedra, areia e laje têm o mesmo valor e o mesmo matiz.
- Menu entregue ao usuário (itens 1–9). Blender só é candidato para a anatomia dos colossos, e só depois de uma tentativa de `subsurf` no Sculta.
- Escolha do usuário: itens 1 a 7, mais "adicionar os aprendizados às rules de realismo".

## Itens 1–7 da auditoria (feito)
1. **Erros de modelo** (pelo `sculta-modeler`):
   - Osíris (Opus): abas em coordenadas finais, sem a haste atrás da cabeça; pescoço contido; barba afunilada e curva.
   - Ísis (Opus): furo do quadril virou perda angulosa; prega larga em `sweep` enterrada; braços mais cheios e mãos +10%.
2. **Materiais.** O shader `triplanar_relevo` ganhou `albedo_contrast`, `albedo_saturation`, `strata_*`, `dust_*` e `ripple_*`.
   - `sandstone`: contraste 0,4, saturação 0,55, estratos 0,6.
   - `rock_desert`: saturação 0,35, pó 0,6.
   - `sand`: ripples 0,35.
   - `paving`: saturação 0,6.
3. **Clima:**
   - sol a 32° de elevação e mais lateral (rotação −0,56; 1,3), `angular_distance` 0,35;
   - céu do zênite mais fundo;
   - `fog_sky_affect` 0,25, que tira a faixa no horizonte.
4. **Dunas:** `gen_dunes` com altura 26, dunas próximas de 5 m e rampa de 80 m. A opção nova `--flat-level 0.17` põe areia nas juntas da avenida.
5. **Atmosfera:**
   - névoa rasante (FogVolume do preset de 1600 × 12 m; menor que isso, a borda aparece como faixa no horizonte);
   - poeira soprada (FogVolume elipsoide no pé de Hórus, só Forward+).
6. **Rochas** (Sonnet): clusters angulosos nos cantos, 36 fragmentos meio enterrados e 12 mesas variadas. 28 mil triângulos.
7. **Avenida** (Sonnet):
   - 148 lajes variadas com chanfro, lascas, rachaduras em zigue-zague, 12 quebradas e 5 faltando;
   - estelas lascadas e enterradas.
   23,8 mil triângulos.

**Resultado:**
- Revisão sem viés: semelhança ~42% (era ~30%). O portão do nível 4 ainda falha em Superfície, Variação e Modelo.
- Desempenho: desktop 24,2 FPS (1% em 23,6), GPU 14,7 ms.
- Orçamento de imagem: o shot `stela` dá cast 24,7 > 22. É o close de areia; a cor é a da referência, então ficou registrado e não foi mascarado.
- Os aprendizados foram para `.claude/rules/realismo-nivel-4.md`, para o portão do `visual-reviewer` (itens 5, 8 e 9), para `docs/materiais.md` e para `docs/sculta.md` com `docs/en/sculta.md`.

## Pendências (nível 4)
- ~~Anatomia de Hórus e Ísis~~ (feito: etapa Blender + MPFB, abaixo).
- Cabeça de falcão e barras do peito de Hórus.
- Painel do pedestal e esfinges.
- Mesas em trapézio.
- Cristas das dunas distantes serrilhadas.
- Preenchimento frio nas sombras.
- `stela` acima do cast: decidir se o close de areia ganha exceção.

## Etapa Blender: anatomia de Hórus e Ísis (feito)

Pedido: "Blender por script" (o Sculta não esculpe: loft/sweep/CSG, sem fusão suave), depois "autorizo" o MakeHuman.

- **Decisões do usuário:**
  - MakeHuman/MPFB liberado como fonte do corpo base (malha CC0; registrado no `CLAUDE.md`, restrição 4).
  - Evitar janela é a regra, mas não é proibido abrir.
  - Medir FPS só no fim da tarefa; prints e revisão visual à vontade.
- **Janela do Godot aparecendo nos testes:**
  - Causa: o `..._console.exe` é só um lançador, e o processo filho ignora o `SW_HIDE`.
  - Correção: `validate.py` (`gui_exe()`) e `gravar_video.ps1` chamam o `..._win64.exe` direto. Testado: a janela fica oculta e o print sai.
- **Ferramentas:** Blender 4.5 LTS instalado por winget, 3.4 removido, extensão MPFB instalada sem janela (`--command extension install --enable mpfb`).
- **`tools/blender_figure.py` + `modelos/<figura>_body.body.json` → `gerado/<figura>_body.glb`:**
  - humano do MPFB com macros;
  - escala única (define a espessura dos membros);
  - articulações-alvo em coordenadas do Sculta, as mesmas do gerador antigo, com Stretch To sem volume (comprimento sem afinar);
  - rotações de mão e dedos;
  - corte do que o saiote ou o vestido esconde;
  - braçadeiras e pulseiras feitas da própria pele do braço (Solidify);
  - seções do tronco para o Sculta vestir;
  - subdivisão e teto de triângulos;
  - prévia em workbench com o `.glb` do Sculta como contexto.
- **Mãos (rig `game_engine`):**
  - palma para a frente no braço erguido de Hórus: `lowerarm_l` Y −110°, `hand_l` X −15°, polegar para dentro como no gesto da referência;
  - Ísis espelhada (Y +110°);
  - dedos dobram no eixo X local (punho: 55/70/50°).
- **Sculta:**
  - os geradores de Hórus/Ísis têm `BLENDER_BODY = True`, que pula tronco, braços, mãos, faixas e, na Ísis, cabeça, rosto, seios e pescoço;
  - o vestido da Ísis abraça as seções medidas (`gerado/isis_body.sections.json`, folga de 0,12 m, média móvel de 3 linhas) e é cortado sob o busto;
  - brincos viraram peça própria.

**Aprendizados:**
- **Uma linha do Catmull-Rom com ruído vira degrau.** As seções medidas por faixa estreita são ruidosas; tire a média antes de virar loft.
- **Braçadeira feita de faces da pele precisa do critério certo.** Usar "centro da face dentro da faixa" funciona; "todos os vértices dentro" some em faixa estreita. Com `rmax` grande demais, perto do ombro a peça pega o peito.
- **Escala MPFB ~20–22 para estátua de ~36 m:** o tronco bate; ombros largos e braços longos vêm do Stretch To.
- **Perdi o `horus_colossus_gen.py`** (fora do git): um `open(p, "w", newline=...)` com argumento inválido truncou o arquivo antes do erro. Recuperei pelo backup do agente mais a reaplicação das 3 edições registradas; o `.sculta` saiu idêntico byte a byte. Regra: antes de editar gerador sem versão, copiar para a pasta temporária; nunca reescrever um arquivo na mesma expressão que pode falhar.

**Resultado:**
- Corpos com anatomia real: peitoral, abdômen, deltoides, mãos com dedos, rosto feminino com olhos.
- Desktop 24,2 FPS (1% em 23,3), GPU 14,1 ms; corpos com 45 mil e 50 mil triângulos.
- Orçamento de imagem igual ao anterior: só `stela` acima, cast 24,8.

**Pendências:**
- Hórus ainda mais estreito que a referência (tronco e braços maciços).
- Rachaduras e perdas de pedra nos corpos novos (hoje lisos).
- Cabeça de falcão.
- Bandas de estrato muito marcadas nas figuras.

## Corpos encorpados (feito)

Pedido: "Os dois tem que ser encorpadas. Veja, são corpos detalhados e musculosos."

- `blender_figure.py` ganhou `targets` (alvos de detalhe do MPFB carregados antes do rig) e `drapes` (fitas
  assentadas na pele por raio contra uma BVH do corpo nu).
- Hórus: macros muscle 1 / weight 0.7; músculo de braço, antebraço, ombro, peitoral e dorsal no máximo; tronco
  mais largo e menos fundo (`torso-scale-depth-decr`: o peito avançava sobre o colar), abdômen definido, pescoço
  grosso; `subdiv` 2, 90k tris. Colar largo e lappets saíram do Sculta e viraram `drapes`; peitoral e barba do
  Sculta leem `gerado/horus_body.sections.json` (`front(z)`) para ficarem sobre o peito.
- Ísis: muscle 0.75 / weight 0.55, braços e ombros moderados, tronco um pouco mais largo; 90k tris.
- Medido: 24,2 FPS (1% 23,4), GPU 14,1 ms, igual a antes.

**Aprendizados:**
- Solidify com `even_offset` em fita recortada de grade irregular gera espinhos de metros: casca montada à mão
  (externa na normal do raio, interna enterrada, borda nas arestas de contorno).
- Colar: raios de cima numa elipse em volta do pescoço (bordas regulares); raio de dentro do corpo pega o braço.
  `zmin` corta raios que passam do peitoral; `smooth` relaxa a grade onde a pele é íngreme.
- Camadas: todas as fitas sobre o corpo nu, a de cima com `pad` maior (lappets 0,42 sobre o colar ~0,26).

**Pendências:**
- Rachaduras e perdas de pedra nos corpos (lisos); cabeça de falcão; estratos fortes nas figuras.

## Figura viva: detalhe em vez de volume (feito)

Pedido: "não é o músculo no máximo que dá a diferença, mas os detalhes" (a lição do Davi de Michelangelo).

- Músculo de volta ao natural: Hórus muscle 0,8 / weight 0,6, Ísis 0,6 / 0,5; alvos de braço moderados e
  **assimétricos** (braço erguido firme, braço em repouso 70%).
- Contrapposto: ombro do gesto mais alto (Hórus +0,35 / -0,3 m; Ísis +0,3 / -0,2), coluna em S leve
  (`spine_01..03` com inclinação Z de 2–4° alternada) e torção de 4–5° para o lado do gesto.
- Olhar: Ísis `head` [-10, -11, 5] = olha para cima, para a mão erguida, com a cabeça inclinada para ela.
  Eixos do osso no rig `game_engine`: X+ abaixa o queixo, Y+ gira para a esquerda da figura, Z+ inclina para a
  esquerda dela. A peruca e a coroa do Sculta não giram junto: acima de ~12° a cara sai da peruca.
- Vista de baixo: mãos 0,95 (Hórus, antes 0,8) e 1,05 (Ísis), cabeça da Ísis 1,06.
- Pele: material novo `sandstone_fine` (estrato 0,12, relevo 2 cm, normal 0,55) nos corpos; o estrato forte
  cortava a anatomia.
- Colar: `sy_front` 0,8 encurta o alcance sobre o peito (borda regular, sem degrau do `zmin`).
- Regra nova em `.claude/rules/realismo-nivel-4.md` e item 10 ("figura viva") no portão do `visual-reviewer`.
- Medido: 24,2 FPS (1% 23,3), GPU 13,6 ms.

**Pendências:**
- Cabeça de falcão de Hórus não gira (Sculta); peruca e coroa da Ísis presas à cabeça só até ~12°.
- Tendões e veias (mãos, punhos, pescoço): MPFB não tem alvo; precisa de relevo pintado na malha.
- Rachaduras e perdas de pedra nos corpos.

## Tendões e veias (feito)

- `blender_figure.py` ganhou `reliefs`: caminho em coordenadas do osso posado (t ao longo, ângulo em volta) que
  levanta a pele num perfil gaussiano (`h`, `w`), com pontas suaves e `vary` (a veia afunda e volta).
  `frame: "palm"` mede o ângulo pela própria mão (0 palma, 180 dorso, +90 polegar), independente do giro do
  antebraço; nos outros ossos o caminho é escrito para o lado esquerdo e espelhado no `_r`.
- Caminhos anatômicos em `modelos/figure_reliefs.py` (reescreve `reliefs` nos dois `.body.json`): leque dos
  extensores no dorso da mão, arco venoso dorsal, cefálica/mediana/basílica no antebraço, cefálica e veia do bíceps
  no braço, esternocleidomastoide (Ísis: mais forte do lado que a cabeça estica). Hórus forte, Ísis bem suave.
- Ordem no bake: subdiv → refino local (subdivisão só em volta de cada caminho) → relevo → pulseiras → fitas →
  dizimação com o grupo `relief` protegido (fator 2). Teto 160k tris por figura.
- Medido: 24,2 FPS (1% 23,4), GPU 13,8 ms.

**Aprendizados:**
- No rig `game_engine` o osso `hand` cobre só o terço do punho: os nós dos dedos ficam em t ≈ 3,1 (mínimo 2,55).
- Malha após subdiv 2 tem ~15 cm entre vértices no braço: uma veia (meia largura 7–9 cm) precisa de refino local.
- `arctan2` devolve −180..180: caminhos acima de 180° só pegam vértices com o ângulo desdobrado por segmento.
- Proteger demais na dizimação (fator 10) faceta o resto do corpo; fator 2 com teto maior fica liso.
- Ver o relevo em Blender (workbench, cavidade) antes do Godot: no Godot, com sol lateral e grão da pedra, a veia de
  estátua colossal quase não aparece. As pranchas 360° (`projetos/divine_triad/360/`) confirmam: nessas estátuas o
  detalhe que lê é músculo definido e pedra gasta, não veia.

**Pendências (das pranchas 360°):** costas e laterais (dorsais, escápulas), saia shendyt com pregas diagonais e
cinto com disco alado, cabeça de falcão com penas, peruca da Ísis por trás, vestido justo com pregas em espiral,
rachaduras e poros na pedra dos corpos.

## Hórus 360° pelas pranchas (feito)

Pedido: usar as pranchas 360° do usuário (`projetos/divine_triad/360/`) para lados e costas de Hórus.
Regra adotada: a referência principal da cena manda no que ela mostra (pernas em bloco com relevos); a prancha
manda no que ela não mostra (costas, laterais, perfil da cabeça). Onde as duas concordam (saia em leque), segue-se.

- **Cabeça de falcão** nova por metaballs: `tools/blender_sculpt.py` (ferramenta nova, genérica para formas
  orgânicas com fusão suave: cabeças de animal, rochas) + `modelos/horus_head.sculpt.json` → `gerado/horus_head.glb`
  (40k tris, `sandstone_fine`). Crânio redondo, cera funda, bico curto, alto e curvo, sobrancelha saliente,
  olho com aro, marca de lágrima. A cabeça do Sculta saiu (SKIP "head").
- **Pilar das costas** removido (a prancha não tem); costas do corpo do MPFB à mostra.
- **Peruca** desce pelas costas até as escápulas com 17 mechas (tubos sobre o painel).
- **Saia**: corpo liso + pregas em relevo calculadas na superfície (`ksurf`): leque na frente a partir do cinto,
  diagonal de pano enrolado nas costas. Cada prega é uma peça separada (`pleat_NN`), sem união CSG.
- **Cinto** com disco alado.
- Medido: 24,2 FPS (1% 23,4), GPU 14,2 ms.

**Aprendizados:**
- Elipsoide de metaball isolado (raio 1, rigidez padrão) tem meia-medida = 0,572 × `size`: a ferramenta recebe
  meias-medidas e converte.
- glTF exportado com `export_materials="PLACEHOLDER"` perde o nome do material: a `MaterialLibrary` não reconhece
  e a peça sai branca. Exportar com o padrão.
- `loft` do Sculta reamostra seções densas: ondulação fina (`ripple`) some; detalhe repetido vira tubo ou sweep.
- União de muitos tubos que se cruzam ou quase se tocam quebra o CSG (não manifold, autointerseção): peças que
  só encostam não precisam de união; cada uma vira parte separada.

**Pendências (Hórus):** coroa vermelha reta (prancha: mais alargada), penas na cabeça, aba sobreposta da saia,
desgaste da pedra. **Ísis e Osíris:** aplicar as pranchas do mesmo jeito.
