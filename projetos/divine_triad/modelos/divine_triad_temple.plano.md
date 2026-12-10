# Plano de criação: divine_triad_temple (Tríade Divina no Templo do Deserto)

## 1. Ficha
| Campo | Valor |
|---|---|
| Projeto | `projetos/divine_triad/` |
| Referência | `modelos/divine_triad_temple.ref.png` (1448×1086, vista única) · recortes em `build/tiles/divine_triad_temple/` |
| Nível de realismo | 4 · ultra-realista, look Octane render |
| O que é | Templo egípcio em ruína no deserto: terraço com relevos, escadaria central, três colossos de arenito (Hórus à esquerda, busto de Osíris sobre pedestal no centro, Ísis-Hathor à direita), avenida processional ladeada por estelas, colunas e marcos, dunas, rochas e mesas ao fundo |
| Escala | Colossos laterais ~36 m acima do terraço; conjunto central (pedestal + busto) ~36 m acima do terraço (topo do botão da coroa em z≈40) · **estimativa** pela escadaria (18 degraus de 0,21 m ≈ 3,8 m = altura do terraço) |
| Vista da imagem | Câmera ajustada por `plan_check.py --fit-camera` às caixas da imagem: posição (0,4; −82,4; 5,6), alvo (−0,5; 2,3; 13,3), fov vertical 35° (IoU médio 0,60). Ou seja, ~82 m à frente do terraço, olho a ~5,6 m, teleobjetiva leve. Não aparecem: costas dos colossos e do pedestal, topo do terraço atrás da escada, laterais do terraço |
| Escopo | Alvo visual completo; orçamento de triângulos/FPS fica para a modelagem (`performance-meter`) |

## 2. Silhueta e proporções
- Origem (Sculta): centro da base da face frontal do terraço, `z=0` no nível médio da areia. Frente = `-y` (câmera em `y≈-65`).
- Caixa total: x −34…+28 (62 m; terraço x −34…+26,5) · y −62…+26 · z 0…42 (sem fundo).
- Simetria bilateral no eixo x=0 para terraço, escada, pedestal, chacais, avenida. **Quebras de simetria**: as duas
  divindades laterais são diferentes (Hórus × Ísis); braço erguido é o de dentro em ambas (Hórus: braço esquerdo dele;
  Ísis: braço direito dela); **terraço assimétrico**: lado direito ~7 m mais curto (painel direito 9,5 m contra 12,4 m do esquerdo, bloco terminal em talude termina em x≈+26,5, atrás da base de Ísis); poeira mais forte à esquerda; afloramentos de rocha em massas diferentes; desgaste e rachaduras
  assimétricos; areia invade mais o lado esquerdo da avenida no primeiro plano.
- Razões da imagem: altura do pedestal com cornija e laje / altura do conjunto central acima do terraço ≈ 0,45 (16,2 / 36,2); tronco do busto / ombros ≈ 0,9; largura do topo do pedestal / largura dos
  ombros do busto ≈ 1,2; envergadura das plumas da atef / ombros ≈ 0,85; barba / rosto de Osíris ≈ 1,15; diâmetro do disco solar / altura do rosto de Ísis (queixo–faixa) ≈ 1,6 (5,2 / 3,3); largura da
  escada / largura do terraço ≈ 0,15 (9 / 60,5); avenida / escada ≈ 0,75; altura dos colossos laterais ≈ 9,5 × altura do terraço.
- Linhas de força: triângulo com vértice no topo da coroa de Osíris; avenida converge para a escada (ponto de fuga na
  porta falsa do pedestal); os dois braços erguidos "emolduram" o busto central.

## 3. Decomposição (partes → subpartes → detalhes)
Medidas em metros, posições Sculta (centro, base em `z0`). Material: `sandstone` = arenito esculpido (novo, ver §4).

### P1 Terraço (plataforma) — `modelos/terrace.sculta`
| ID | Elemento | Forma | Dimensões | Posição | Qtd | Material | Chanfro/raio | Onde na imagem |
|---|---|---|---|---|---|---|---|---|
| P1.1 | Corpo do terraço | caixa | 51 × 26 × 3,8 | centro (−3, 13), x −28,5…+22,5, z0=0 (pontas: P1.6 à esquerda, P1.6.a à direita) | 1 | sandstone | 0,06 | faixa horizontal, y≈0,68–0,75 |
| P1.2 | Coroamento do muro | laje chata pouco saliente com friso de pequenos signos em relevo raso (0,01) e juntas de bloco a cada 1,5–2 m | alt 0,4, saliência 0,15 | topo, z 3,4–3,8 | 1 | sandstone | 0,03 | g3_r3c1 x380–930 y115–145 |
| P1.3 | Pilastra esquerda | caixa com 1–2 figuras gastas em relevo rebaixado (como P1.4.a) | 2,0 × 0,6 × 3,9 | x = −26,5 (à direita o painel termina no bloco terminal P1.6.a) | 1 | sandstone | 0,05 | g3_r3c1 x350–480 y120–260 |
| P1.3.a | Embasamento (plinto) do muro | faixa saliente mais escura sob os painéis, parcialmente enterrada | alt 0,5, saliência 0,2 | ao longo da frente, z 0–0,5 | 1 | sandstone | 0,04 | g3_r3c1 x380–930 y240–275 |
| P1.4 | Painéis de relevo frontais | relevo rebaixado (0,04–0,08 de profundidade) | 2 painéis contínuos: esquerdo ~12,4 × 2,6 (x −13…−25,5), direito ~9,5 × 2,6 (x +13…+22,5) | entre o bloco do chacal e a pilastra (esq.) / o bloco terminal (dir.), z 0,6–3,2 | 2 | sandstone | borda do rebaixo 0,01 | figuras sentadas e em pé |
| P1.4.a | Figuras dos painéis | divindades sentadas em trono (de perfil, voltadas para o eixo), oferentes em pé, um deus com braços abertos/asas no centro de cada bloco de chacal | 2,2–2,5 de altura | ~6 por painel + 3 em cada bloco de chacal (≈18 no total) | ≈18 | sandstone | arestas do relevo 0,01 | g3_r3c1, g3_r3c2, g3_r3c3 |
| P1.4.b | Faixa de hieróglifos acima e abaixo dos painéis | relevo 0,02 | faixas de 0,3 | z 0,6 e 3,2 | 2 por painel | sandstone | 0,005 | g3_r3c2 |
| P1.5 | Fiadas de blocos | juntas horizontais a cada 0,9–1,1, verticais desencontradas a cada 1,4–2,2; juntas 1–2 cm, rebaixadas 1 cm | toda a face | — | — | sandstone | arestas dos blocos 0,02–0,05, irregulares | visível no muro esquerdo |
| P1.6 | Trecho final esquerdo, mais baixo e recuado | bloco com topo ~0,5 abaixo do terraço e face recuada ~1 m; face com 1–2 figuras gastas em relevo | 5,5 × 26 × 3,3 | centro x −31,25 (x −34…−28,5, toda à esquerda das pernas de Hórus), y 14, z0=0, face em y=+1 | 1 | sandstone | 0,08 | full x65–180 y530–575 |
| P1.6.a | Bloco terminal direito em talude | extremidade tipo pilone, face externa inclinada ~10°, topo no nível do coroamento | 4 × 26 × 3,8 | x +22,5…+26,5 (centro 24,5), y 13, z0=0; borda inclinada atrás da base de Ísis, cuja parte externa se apoia na rocha P11.10 | 1 | sandstone | 0,06 | g3_r3c3 x520–650 y120–260 |
| P1.7 | Base exposta e areia acumulada | rampa de areia encostada no muro, 0,3–1,0 de altura, mais alta à esquerda | — | ao longo de y≈−1 | — | sand | n/a (areia) | todo o pé do muro |

### P2 Escadaria central
| ID | Elemento | Forma | Dimensões | Posição | Qtd | Material | Chanfro/raio | Onde |
|---|---|---|---|---|---|---|---|---|
| P2.1 | Degraus | caixas | largura 9, espelho 0,21, piso 0,38 | de y=−7 (base) a y=0 (topo, z=3,8) | 18 | sandstone | 0,02; quinas gastas no centro (até 0,06) | g3_r3c2 |
| P2.2 | Blocos dos chacais (ladeiam a escada) | caixa com relevos na face frontal (deus de asas abertas ao centro, oferentes ao lado), face quase no plano do muro; coroamento de topo saliente com friso (alt 0,35, saliência 0,12, chanfro 0,03, juntas de bloco) | 8,5 × 4,5 × 4,6 (topo ~0,8 acima do terraço; y −0,5…+4, sem cruzar o pedestal) | x de ±4,5 a ±13 (centro ±8,75), face frontal em y −0,5 | 2 | sandstone | 0,05 | full x350–465 e x575–690 |
| P2.2.a | Alfardas (muretas inclinadas da escada) | muretas que descem do topo dos blocos até o pé da escada, quinas chanfradas, areia acumulada no pé | 0,6 larg, de z 4,6 a z 0,4 | x ±4,8, y −7…−0,5 | 2 | sandstone | 0,04 | g3_r3c2 x370–415 e x650–700 |
| P2.3 | Areia nos degraus | acúmulos nos cantos de cada degrau e na base | — | — | — | sand | n/a (areia) | degraus de baixo meio cobertos |
| P2.4 | Continuação no topo | patamar de 9 × 4 até a base do pedestal | — | y 0…4, z 3,8 | 1 | paving | 0,02 | entre os chacais |

### P3 Chacais (Anúbis deitados) — `modelos/anubis_jackal.sculta`
| ID | Elemento | Forma | Dimensões | Posição | Qtd | Material | Chanfro | Onde |
|---|---|---|---|---|---|---|---|---|
| P3.1 | Corpo deitado de lado (eixo longo em x) | traseira para fora (longe do eixo), patas dianteiras para dentro/frente, cauda junto à traseira; pescoço e cabeça girados ~90° para −y; ocupa ~60% da largura do bloco | 5,0 c (em x) × 2,0 prof × altura total 4,5 com orelhas | sobre P2.2, x ±8,75, y +1,25 (corpo de y 0 a +2,5, patas a ~0,3 da borda frontal), z0=4,6 | 2 | sandstone | orgânico; 0,02 nas bordas | g3_r2c2 x180–335 e x710–870 |
| P3.2 | Cabeça | focinho longo e fino, olhos amendoados | 1,2 | voltada para −y | 2 | sandstone | 0,01 | — |
| P3.3 | Orelhas | pontudas, eretas, côncavas na frente | 0,9 a | — | 4 | sandstone | 0,01 | — |
| P3.4 | Toucado nemes listrado | abas caindo à frente dos ombros, listras horizontais em relevo (≈10) | — | — | 2 | sandstone | 0,01 | — |
| P3.5 | Colar largo | faixa no pescoço | — | — | 2 | sandstone | 0,01 | — |
| P3.6 | Pedestal próprio | laje baixa | 5,4 × 2,8 × 0,3 | sob o corpo, mesmo y de P3.1 | 2 | sandstone | 0,03 | — |

### P4 Pequenas estátuas sentadas (babuínos/guardiões)
| ID | Elemento | Forma | Dimensões | Posição | Qtd | Material | Chanfro | Onde |
|---|---|---|---|---|---|---|---|---|
| P4.1 | Figura sentada (babuíno de Thoth, sobre bloco) | sentado ereto, mãos nos joelhos | 1,4 a | quinas internas dos blocos dos chacais, x ±5,0, y +0,3 (atrás das patas dos chacais), z0=4,6 | 2 | sandstone | 0,02 | g3_r2c2 (ao lado das patas dos chacais) |

### P5 Pedestal central (pilone) — `modelos/central_pedestal.sculta`
| ID | Elemento | Forma | Dimensões | Posição | Qtd | Material | Chanfro | Onde |
|---|---|---|---|---|---|---|---|---|
| P5.1 | Corpo | tronco de pirâmide (talude ~2° por face) | base 15 × 12, topo 14 × 11, alt 13,5 | (0, 10, z0=3,8) | 1 | sandstone | 0,08 | coluna central |
| P5.2 | Toros verticais nas quinas | cilindro Ø0,35 | alt 13,5 | 4 quinas | 4 | sandstone | gasto, 0,03 | — |
| P5.3 | Cornija (gola egípcia) | cavetto com folhas verticais (≈32 na frente, largura 0,4) + toro | alt 2,2, saliência 0,6 | topo, z 17,3–19,5 | 1 | sandstone | 0,03 | g3_r2c2 topo |
| P5.4 | Nicho/janela na cornija | abertura retangular escura com moldura | 1,4 × 1,3, profundidade 0,8 | centro da frente da cornija | 1 | sandstone (interior escuro) | 0,02 | g3_r2c2 |
| P5.5 | Laje do topo (base do busto) | placa com borda quebrada | 14,6 × 11,6 × 0,5 | z 19,5 | 1 | sandstone | lascas | — |
| P5.6 | Painel central frontal emoldurado | rebaixo de 0,15 com moldura dupla | 6 × 11,5 | frente, z 4,5–16 | 1 | sandstone | 0,02 na moldura | — |
| P5.6.a | Wedjat alado superior | olho de Hórus com asas abertas (penas em 3 fileiras) | envergadura 5,0 | z ≈15 | 1 | sandstone | relevo 0,10; bordas 0,015 | — |
| P5.6.b | Wedjat alado inferior com disco solar | idem, com disco solar acima do olho | envergadura 5,2 | z ≈13,3 | 1 | sandstone | 0,015 | — |
| P5.6.c | Flores de lótus/papiro | hastes com umbelas flanqueando | 1,4 alt | dos dois lados do P5.6.d | 2 | sandstone | 0,01 | — |
| P5.6.d | Ankh pequeno dentro de asas/cartucho oval | ankh sob par de asas pequenas | 1,6 | z ≈11 | 1 | sandstone | 0,01 | — |
| P5.6.e | Ankh grande | ankh em relevo alto | 3,2 alt × 1,8 larg | z ≈7,5 | 1 | sandstone | 0,02 | — |
| P5.6.f | Porta falsa | nicho retangular com moldura e lintel | 1,6 × 2,0, prof. 0,3 | base do painel, z 4,0–6,0 | 1 | sandstone | 0,02 | — |
| P5.6.f.1 | Figura dentro da porta falsa | figura em pé em relevo | 1,2 alt, relevo 0,03 | fundo do nicho | 1 | sandstone | 0,01 | g3_r2c2 x500–550 y655–715 |
| P5.6.g | Colunas de hieróglifos internas | uma de cada lado do ankh grande, da altura do ankh até a porta falsa; signos 0,3 | 0,8 × 6, relevo 0,02 | dentro do painel central | 2 | sandstone | 0,005 | g3_r2c2 x440–475 e x575–610 |
| P5.7 | Colunas de hieróglifos frontais | 2 colunas de cada lado do painel, cada uma em faixa emoldurada | 1,1 × 12 cada | frente | 4 | sandstone | relevo 0,03; bordas 0,005 | — |
| P5.8 | Hieróglifos nas faces laterais (**não visíveis**, ver §10) | 3 colunas por face | 1,1 × 12 | laterais | 6 | sandstone | 0,005 | suposição |
| P5.9 | Escombros na junção busto-laje | blocos quebrados e lascas | 0,2–0,8 | borda do topo | ≈12 | sandstone | quebra | g3_r2c2 topo |

### P6 Busto de Osíris — `modelos/osiris_bust.sculta`
| ID | Elemento | Forma | Dimensões | Posição | Qtd | Material | Chanfro | Onde |
|---|---|---|---|---|---|---|---|---|
| P6.1 | Tronco (até a cintura) | anatômico: peitorais, esterno, reto abdominal em 3 pares, oblíquos | alt 10,8 (cintura até o queixo; queixo em z≈30,8, faixa da coroa z≈34,2, topo do botão z≈40), ombros 12 | sobre P5.5, (0, 10, z0=20) | 1 | sandstone | orgânico, sem aresta | g3_r1c2 |
| P6.2 | Braços | colados ao tronco, descendo até a laje; antebraços ocultos | Ø2,2 | laterais | 2 | sandstone | orgânico, sem aresta | g3_r1c2 |
| P6.3 | Colar largo (wesekh) | meia-lua com 6 fileiras de contas em relevo | raio 3,2 | peito | 1 | sandstone | 0,015 | g3_r1c2 |
| P6.4 | Cabeça e rosto | masculino sereno, olhos amendoados com pálpebra superior marcada, sobrancelhas em relevo, nariz reto, lábios com sorriso leve, orelhas grandes expostas | alt 3,4 (queixo–faixa), largura ~3,6 sem orelhas | — | 1 | sandstone (rosto mais liso) | orgânico, sem aresta | g3_r1c2 |
| P6.5 | Barba divina | cilindro levemente afunilado com ≈9 anéis em relevo, ponta reta | 3,8 × Ø1,0 (mais longa que o rosto, razão ≈1,15) | queixo, pende quase vertical | 1 | sandstone | 0,02 nos anéis | g3_r1c2 |
| P6.6 | Cabelo/abas atrás das orelhas | listrado vertical, cai até os ombros | — | — | 2 | sandstone | 0,015 | g3_r1c2 |
| P6.7 | Faixa da coroa | faixa com padrão geométrico (losangos/quadrados) | alt 0,6 | testa | 1 | sandstone | 0,015 | g3_r1c2 |
| P6.8 | Coroa branca (centro da atef) | bulbo alongado com botão esférico no topo e anel no meio | alt 5,7 (faixa ao botão), Ø4,4 no meio | sobre a faixa | 1 | sandstone | 0,04 | g3_r1c2 |
| P6.9 | Plumas da atef | 2 plumas de avestruz curvas, ponta enrolada para fora, nervuras em relevo (≈25 por pluma), borda grossa | 7,2 alt × 3,8 larg na volta da ponta × 0,6 esp; envergadura ponta a ponta ~10,5 | dos dois lados da coroa | 2 | sandstone | 0,02 | — |
| P6.10 | Uraeus | cobra erguida com capuz aberto | 1,4 | frente da coroa | 1 | sandstone | 0,015 | g3_r1c2 |
| P6.11 | Erosão do tronco | grandes lascas faltando (peito direito, abdômen), bordas em degraus | 0,1–0,6 de profundidade | ver §5 | — | sandstone | orgânico, sem aresta | g3_r1c2 |

### P7 Colosso de Hórus (esquerda) — `modelos/horus_colossus.sculta`
| ID | Elemento | Forma | Dimensões | Posição | Qtd | Material | Chanfro | Onde |
|---|---|---|---|---|---|---|---|---|
| P7.1 | Pernas (dois pilares ligados ao pilar dorsal) | duas pernas-pilar de ~3,5 de largura separadas por vão fundo e sombreado (~1 larg × 1,5 prof), perna esquerda dele 1 m à frente; avental plissado pende entre elas; cada face com 2–3 figuras em relevo (~2 alt) e colunas de signos | conjunto 9 × 7 × 12 | (−24, 6, z0=3,8) | 1 | sandstone | 0,08 | g3_r2c1 x370–720 y500–790 |
| P7.2 | Pilar dorsal | pilar retangular atrás do corpo, visível na lateral do braço pendente (suposição, ver §10) | 3 larg × 2 prof × 30 | atrás | 1 | sandstone | 0,06 | g3_r1c1 / g3_r2c1 |
| P7.3 | Saiote shendyt | saia plissada até o joelho, pregas radiais (≈60 visíveis) partindo da cintura, avental triangular frontal sobreposto, barra diagonal | alt 7,5 | — | 1 | sandstone | 0,01 nas pregas | g3_r2c1 |
| P7.4 | Cinto | faixa larga com fivela circular (medalhão Ø0,9) ao centro | alt 0,8 | cintura | 1 | sandstone | 0,015 | g3_r1c1 / g3_r2c1 |
| P7.5 | Tronco | anatômico, abdômen definido, umbigo | alt 9; ombros ≈12,8, cintura ≈7, profundidade do peito ≈4,5 | — | 1 | sandstone | orgânico, sem aresta | g3_r1c1 / g3_r2c1 |
| P7.6 | Braço direito dele (nosso esquerdo) pendente | reto ao longo do corpo, mão fechada solta à altura da coxa | ombro→cotovelo ≈7, cotovelo→punho ≈6, mão ≈2,8 (≈16–17); ponta dos dedos em z ≈ +5,5 acima do terraço | — | 1 | sandstone | orgânico, sem aresta | g3_r1c1 / g3_r2c1 |
| P7.7 | Braço esquerdo dele (nosso direito) erguido | cotovelo dobrado ~90°, antebraço vertical, mão aberta palma para a frente à altura da cabeça, dedos levemente separados | ombro→cotovelo ≈7, antebraço ≈6, mão ≈2,8 | — | 1 | sandstone | orgânico, sem aresta | g3_r1c1 |
| P7.8 | Braçadeiras | faixas largas com friso de hieróglifos | alt 0,7 | parte superior dos braços | 2 | sandstone | 0,015 | g3_r1c1 / g3_r2c1 |
| P7.9 | Pulseiras | faixas com 3–4 aros | alt 0,6 | pulsos | 2 | sandstone | 0,015 | g3_r1c1 / g3_r2c1 |
| P7.10 | Peitoral: ankh alado | ankh pendurado com asas abertas sob o colar | 3,0 envergadura, ankh 2,2 | peito | 1 | sandstone | 0,015 | g3_r1c1 |
| P7.11 | Colar largo | meia-lua listrada | raio 2,8 | — | 1 | sandstone | 0,015 | g3_r1c1 / g3_r2c1 |
| P7.12 | Cabeça de falcão | bico curvo forte, olho grande com contorno e "lágrima" (marca de falcão) abaixo, penas da face em relevo fino, **orelha humana** visível na lateral | alt 5,0 (queixo +23,5 à faixa +28,5); largura ≈3,5 | — | 1 | sandstone | orgânico, sem aresta | g3_r1c1 |
| P7.13 | Barba divina | cilindro com ≈7 anéis, sai de sob o bico | 3,5 × Ø0,9 | — | 1 | sandstone | 0,02 nos anéis | g3_r1c1 / g3_r2c1 |
| P7.14 | Peruca tripartida/nemes | abas listradas horizontalmente caindo à frente dos ombros até o colar | — | — | 2 | sandstone | 0,015 | g3_r1c1 / g3_r2c1 |
| P7.15 | Coroa dupla (pschent) — parte vermelha | gorro cilíndrico com faixa/aro, parte traseira alta | alt 3,0, Ø base ≈4,8, aro 0,4 alt × 0,1 saliência | — | 1 | sandstone | 0,04 | g3_r1c1 / g3_r2c1 |
| P7.16 | Coroa dupla — espiral (khabet) | haste fina que sobe da parte vermelha e termina em espiral | 3,5; seção ≈0,3, volta da espiral Ø≈1,0 | lado direito da imagem da coroa | 1 | sandstone | 0,04 | g3_r1c1 |
| P7.17 | Coroa dupla — parte branca | bulbo alto com botão no topo | alt 5,5, Ø bulbo ≈3,0, botão Ø≈1,5 | — | 1 | sandstone | 0,04 | g3_r1c1 / g3_r2c1 |
| P7.18 | Uraeus | cobra na frente da coroa, com detalhe de escamas | 1,3 | — | 1 | sandstone | 0,015 | g3_r1c1 / g3_r2c1 |


**Cotas z (Sculta) dos colossos laterais**, acima do terraço (z=3,8): Hórus — ponta do avental +3,8, barra lateral do saiote +7,5, cinto +15 (saiote de ~8–11 m; o bloco das pernas P7.1 continua por baixo do saiote até o cinto), queixo +23,5, faixa da coroa +28,5, topo +36. Ísis — barra do vestido no bloco +0, cintura em V +14,5, queixo +25, faixa do modius +28,5, topo do disco +35,5, pontas dos chifres +36,5.

### P8 Colosso de Ísis-Hathor (direita) — `modelos/isis_colossus.sculta`
| ID | Elemento | Forma | Dimensões | Posição | Qtd | Material | Chanfro | Onde |
|---|---|---|---|---|---|---|---|---|
| P8.1 | Bloco inferior + pilar dorsal | vestido que se funde ao bloco; pilar dorsal liso visível atrás do braço pendente, separado da rocha natural externa (P11.10) | 8 × 7 × 12 | (24, 6, z0=3,8) | 1 | sandstone | 0,08 | g3_r2c3 |
| P8.2 | Vestido justo (sheath) | colado ao corpo, linha da cintura em V sob o umbigo, padrão inciso fino (losangos/penas), dobra vertical longa em relevo 2–4 cm do quadril (lado de dentro) à barra, barra levemente alargada; borda superior em relevo 1–2 cm logo abaixo do busto (z ≈ +19 acima do terraço) | alt ≈19 (barra à borda sob o busto); cintura ≈5,5–6, quadril ≈9–10 | — | 1 | sandstone | orgânico, sem aresta | g3_r2c3 |
| P8.3 | Tronco feminino | seios com mamilos, abdômen suave, umbigo | alt 7; ombros ≈8,9, profundidade ≈3,5 | — | 1 | sandstone | orgânico, sem aresta | g3_r1c3 |
| P8.4 | Braço direito dela (nosso esquerdo) erguido | cotovelo dobrado, mão aberta palma para a frente/para cima à altura da cabeça | ombro→cotovelo ≈7, antebraço ≈6, mão ≈2,6 | — | 1 | sandstone | orgânico, sem aresta | g3_r1c3 / g3_r2c3 |
| P8.5 | Braço esquerdo dela (nosso direito) pendente | mão relaxada, dedos levemente curvados ao lado da coxa | ≈16–17 no total; ponta dos dedos em z ≈ +5,5 acima do terraço | — | 1 | sandstone | orgânico, sem aresta | g3_r1c3 / g3_r2c3 |
| P8.6 | Braçadeiras | faixa com friso geométrico | alt 0,6 | 2 | 2 | sandstone | 0,015 | g3_r1c3 / g3_r2c3 |
| P8.7 | Pulseiras | 2–3 aros | alt 0,5 | 2 | 2 | sandstone | 0,015 | g3_r1c3 / g3_r2c3 |
| P8.8 | Colar largo com pingente | colar + pingente alongado vertical no centro do peito | pingente 1,2 | — | 1 | sandstone | 0,015 | g3_r1c3 |
| P8.9 | Rosto | feminino, olhos amendoados, nariz reto, lábios cheios, queixo pequeno, orelha exposta | alt 3,3 (queixo–faixa) | — | 1 | sandstone (liso) | orgânico, sem aresta | g3_r1c3 / g3_r2c3 |
| P8.10 | Peruca tripartida de tranças | dezenas de tranças finas (≈30 por lado), terminando em pontas à altura do peito, com contas nas pontas | — | — | 1 | sandstone | 0,015 | g3_r1c3 / g3_r2c3 |
| P8.10.a | Touca listrada (tipo abutre) | calota sobre o topo da peruca, sob o modius, ~20 listras curvas radiais em relevo 0,02 | — | topo da cabeça | 1 | sandstone | 0,01 | g3_r1c3 x350–520 y300–345 |
| P8.9.a | Brinco | pingente cilíndrico sob o lóbulo | 0,4 | orelha visível | 1 | sandstone | 0,01 | g2_r1c2 x600–612 y283–300 |
| P8.11 | Faixa/modius com uraeus | faixa cilíndrica com friso, cobra à frente | alt 1,2 | topo da cabeça | 1 | sandstone | 0,015 | g3_r1c3 / g3_r2c3 |
| P8.12 | Chifres de vaca (lira) | dois chifres que sobem curvos e abrem para fora nas pontas, afinando | 6,5 alt, seção Ø0,9 → 0,2; pontas a ≈11 uma da outra, viradas para fora e levemente para baixo; maior aproximação ≈ disco + 0,3 | sobre o modius | 2 | sandstone | 0,04 | g3_r1c3 / g3_r2c3 |
| P8.13 | Disco solar | esfera/disco grosso entre os chifres, superfície picotada | Ø5,2, espessura 3,0 | — | 1 | sandstone | 0,04 | g3_r1c3 / g3_r2c3 |

### P9 Avenida processional — `modelos/avenue.sculta` (lajes podem ser geradas por script)
| ID | Elemento | Forma | Dimensões | Posição | Qtd | Material | Chanfro | Onde |
|---|---|---|---|---|---|---|---|---|
| P9.1 | Lajes | retângulos irregulares, quinas lascadas, alturas desniveladas ±3 cm, algumas inclinadas; ~5 na largura | 1,2–2,2 × 0,8–1,3 × 0,25 | faixa x −3,4…3,4 (~6,8 m, ≈0,75 da escada), y −62…−7 | ≈200 | paving | 0,01–0,04 | g3_r3c2 |
| P9.2 | Juntas | 1–4 cm, preenchidas de areia | — | — | — | sand | n/a (areia) | — |
| P9.3 | Rachaduras nas lajes | 1 a 3 por laje em ~40% das lajes | — | — | — | — | n/a (no material) | — |
| P9.4 | Lajes soltas/deslocadas nas bordas | lajes fora do alinhamento, meio enterradas | — | bordas da avenida | ≈25 | paving | 0,02 + lascas | g3_r3c1, g3_r3c3 |
| P9.5 | Areia invadindo as bordas | línguas de areia sobre as lajes, 0–0,4 m | — | bordas | — | sand | n/a (areia) | — |

### P10 Estelas, colunas e marcos da avenida (por lado; espelhar em x)
| ID | Elemento | Forma | Dimensões | Posição (lado esquerdo; direito = x positivo) | Qtd | Material | Chanfro | Onde |
|---|---|---|---|---|---|---|---|---|
| P10.1 | Estela grande | pilar quadrado + plinto único de 0,25 + capitel-laje saliente lascado (alt/larg ≈ 2,1) | 0,9 × 0,9 × 1,9 | x −4,4, y −48 | 2 | sandstone | 0,03 + lascas | g3_r3c1, g3_r3c3 |
| P10.1.c | Painel rebaixado emoldurado na face frontal | nicho retangular que contém o ankh | 0,65 × 1,25, prof. 0,03–0,05, moldura 0,06 | face frontal (−y) | 2 | sandstone | 0,01 | g3_r3c1 x750–845 y360–540 |
| P10.1.a | Ankh + feixe de papiro | ankh em relevo sobre 3 hastes de papiro abertas | 1,2 alt | face frontal, voltada para −y (a face lateral voltada para o eixo leva a coluna de hieróglifos P10.1.b) | 2 | sandstone | 0,01 | g3_r3c1 / g3_r3c2 / g3_r3c3 |
| P10.1.b | Coluna de hieróglifos | faixa vertical | 0,2 × 1,3 | face lateral voltada para o eixo | 4 | sandstone | 0,01 | g3_r3c1 / g3_r3c2 / g3_r3c3 |
| P10.2 | Estela com remate | pilar mais esbelto com remate em botão de lótus (0,35) sobre 2 discos | 0,6 × 0,6 × 1,8 | x −4,2, y −37 | 2 | sandstone | 0,03 | g3_r3c2 |
| P10.2.b | Painel rebaixado emoldurado | proporcional ao P10.1.c | 0,45 × 0,9, prof. 0,03 | frente | 2 | sandstone | 0,01 | g3_r3c2 |
| P10.2.a | Ankh com papiro | igual a P10.1.a, menor | 1,0 | frente | 2 | sandstone | 0,01 | g3_r3c1 / g3_r3c2 / g3_r3c3 |
| P10.3 | Coluna com capitel campaniforme | bloco quadrado 0,6 × 0,6 × 1,05 com painel de ankh + pescoço redondo Ø0,4 × 0,3 + capitel de papiro aberto 0,55 + ábaco | 2,1 alt | x −4,0, y −28 | 2 | sandstone | 0,02 | g3_r3c2 |
| P10.3.a | Ankh no bloco quadrado | relevo pequeno | 0,7 | frente | 2 | sandstone | 0,01 | g3_r3c1 / g3_r3c2 / g3_r3c3 |
| P10.4 | Marcos baixos | pilares quadrados com tampo; alguns com ankh, outros lisos | 0,4 × 0,4 × 0,9 | x −4,0, y −21 a −9 a cada 3 m (dentro do vão da escada) | 10 (5 por lado) | sandstone | 0,02 | fileira junto à escada |
| P10.5 | Areia nas bases | montículos com sombra de vento do lado protegido | — | — | — | sand | n/a (areia) | — |

### P11 Terreno, rochas e fundo
| ID | Elemento | Forma | Dimensões | Posição | Qtd | Material | Onde |
|---|---|---|---|---|---|---|---|
| P11.0 | Raios das rochas | arestas de P11.3–P11.10 com raio 2–10 cm; fraturas frescas 0,5–1 cm | — | — | — | rock_desert | — |
| P11.1 | Dunas | cristas sinuosas com face de escorregamento íngreme (~32°) e face de barlavento suave; altura 2–8 m | — | toda a área fora da avenida | — | sand | toda a metade inferior |
| P11.2 | Ondulações de vento (ripples) | comprimento de onda 8–15 cm, amplitude 1–2 cm, perpendiculares ao vento | normal/altura | — | — | sand | g3_r3c1, g3_r3c3 |
| P11.3 | Rochas do primeiro plano esquerdo | 7 blocos de arenito intemperizado, 0,6–3,5 m, estratos horizontais, arestas arredondadas | — | x −12…−4, y −60…−50 | 7 + seixos | rock_desert | g3_r3c1 |
| P11.4 | Rochas do primeiro plano direito | 6 blocos 0,6–3,0 m + cascalho | — | x 5…14, y −58…−45 | 6 + seixos | rock_desert | g3_r3c3 |
| P11.5 | Pedras e entulho espalhados | fragmentos 0,1–0,8 m nas bordas da avenida, ao pé das estelas e em faixa ao pé do muro do terraço e dos blocos dos chacais (20–30 a mais) | — | — | ≈60 | sandstone / rock_desert | g3_r3c1 |
| P11.6 | Maciço rochoso atrás do pedestal | penhasco natural de arenito abraçando as duas laterais do pedestal: pico junto a ele, descendo em talude até o terraço por volta de x ±25, atrás dos chacais; estratos e fraturas verticais | 50 larg × 20 prof × 13–16 alt | (0, 30, 0) | 1 | rock_desert | g3_r2c2 |
| P11.7 | Afloramentos atrás dos colossos laterais | penhascos médios | 15–20 alt | x ±40, y 40–80 | 2 | rock_desert | g3_r2c1, g3_r2c3 |
| P11.8 | Mesas/buttes distantes | silhuetas com topo plano e encostas em talude, estratos | 30–120 alt | 800–3000 m, horizonte entre x≈±1500 | 10–14 | rock_desert (sem detalhe) | horizonte |
| P11.9 | Afloramento médio direito | crista de 6–10 blocos de 2–5 m sobre as dunas | — | x 40–60, y −20…0 | 1 | rock_desert | g3_r3c3 x700–1024 y150–245 |
| P11.10 | Taludes de rocha junto às bases laterais | rampa de rocha erodida até a coxa, separada do pilar dorsal, com estratos e fraturas: 5–6 × 4 × 8–10 junto ao lado externo de Hórus (x ≈ −30, y 4…9); menor 2 × 2 × 5 no lado de dentro da base de Ísis; e massa externa à direita de Ísis ~4 × 4 × 10–12 (x≈+28, além do fim do terraço, y 4…9), da barra do vestido até a mão pendente, com estrias/fraturas verticais e blocos caídos no pé | — | — | 3 | rock_desert | g3_r2c1 x160–380 y600–790; g3_r2c3 x300–345 e x640–800 |

## 3b. Geometria verificada (`divine_triad_temple.plano.json`)
Caixas das peças principais com a posição medida na imagem (px originais, réguas de `tools/image_tiles.py`),
conferidas por `python tools/plan_check.py modelos/divine_triad_temple.plano.json --fit-camera`. Câmera ajustada:
ver §1. **Quando §3 e esta tabela divergirem, vale esta** (medida contra a câmera); §3 ainda não foi migrado.

Pendências apontadas pela ferramenta (resolver na modelagem): cabeça e coroa de Osíris projetam ~4 m abaixo da
imagem (cadeia de cotas do busto curta ou pedestal baixo); blocos das pontas do terraço (P1.6, P1.6.a) com
profundidade de 26 m largos demais em projeção (provavelmente são rasos).

<!-- parts:begin -->
<!-- generated by tools/plan_check.py --write from the .plano.json; edit the JSON -->

### `terrace`

| ID | Elemento | Forma | Caixa x × y × z (m) | Centro (x, y) · z0 | Apoio | Qtd | Material | Chanfro/raio | Onde na imagem (px) | Notas |
|---|---|---|---|---|---|---|---|---|---|---|
| P1.1 | Corpo do terraço | caixa | 51 × 26 × 3,8 | (-3, 13) · 0 | ground | 1 | sandstone | 0,06 | [198, 735, 1202, 817] |  |
| P1.6 | Trecho final esquerdo, mais baixo e recuado | caixa | 3 × 26 × 3,3 | (-30, 14) · 0 | ground | 1 | sandstone | 0,08 | [92, 749, 198, 817] |  |
| P1.6.a | Bloco terminal direito em talude | caixa | 2 × 26 × 3,8 | (23,5, 13) · 0 | ground | 1 | sandstone | 0,06 | [1195, 735, 1251, 813] |  |
| P2.1 | Escadaria (18 degraus) | degraus | 9 × 7 × 3,8 | (0, -3,5) · 0 | ground | 1 | sandstone | 0,02 | [643, 749, 837, 853] |  |
| P2.2 | Bloco do chacal | caixa | 8,5 × 4,5 × 4,6 | (-8,75 e espelho, 1,75) · 0 | ground | 2 | sandstone | 0,05 | [495, 732, 658, 820] |  |

### `anubis_jackal`

| ID | Elemento | Forma | Caixa x × y × z (m) | Centro (x, y) · z0 | Apoio | Qtd | Material | Chanfro/raio | Onde na imagem (px) | Notas |
|---|---|---|---|---|---|---|---|---|---|---|
| P3.1 | Chacal deitado | orgânico | 5 × 2,5 × 4,5 | (-8,75 e espelho, 1,25) · 4,6 | P2.2 | 2 | sandstone | orgânico | [516, 643, 618, 735] |  |
| P4.1 | Babuíno sentado | orgânico | 1 × 1 × 1,4 | (-5 e espelho, 0,3) · 4,6 | P2.2 | 2 | sandstone | 0,02 | — |  |

### `central_pedestal`

| ID | Elemento | Forma | Caixa x × y × z (m) | Centro (x, y) · z0 | Apoio | Qtd | Material | Chanfro/raio | Onde na imagem (px) | Notas |
|---|---|---|---|---|---|---|---|---|---|---|
| P5.1 | Corpo do pedestal | tronco de pirâmide | 15 × 12 × 13,5 | (0, 10) · 3,8 | P1.1 | 1 | sandstone | 0,08 | [591, 488, 874, 749] |  |
| P5.3 | Cornija do pedestal | caixa | 16,2 × 13,2 × 2,2 | (0, 10) · 17,3 | P5.1 | 1 | sandstone | 0,03 | [587, 421, 877, 488] |  |
| P5.5 | Laje do topo | caixa | 14,6 × 11,6 × 0,5 | (0, 10) · 19,5 | P5.3 | 1 | sandstone | lascas | — |  |

### `osiris_bust`

| ID | Elemento | Forma | Caixa x × y × z (m) | Centro (x, y) · z0 | Apoio | Qtd | Material | Chanfro/raio | Onde na imagem (px) | Notas |
|---|---|---|---|---|---|---|---|---|---|---|
| P6.1 | Tronco de Osíris | orgânico | 12 × 6 × 10,8 | (0, 10) · 20 | P5.5 | 1 | sandstone | orgânico | [605, 276, 851, 421] |  |
| P6.4 | Cabeça de Osíris | orgânico | 3,6 × 4 × 3,4 | (0, 10) · 30,8 | P6.1 | 1 | sandstone | orgânico | [676, 134, 785, 243] |  |
| P6.8 | Coroa branca da atef | caixa | 4,4 × 4 × 5,7 | (0, 10) · 34,2 | P6.4 | 1 | sandstone | 0,04 | [682, 7, 781, 134] |  |
| P6.9 | Plumas da atef (par) | caixa | 10,5 × 1,2 × 6,5 | (0, 10) · 34,2 | P6.4 | 1 | sandstone | 0,04 | [626, 28, 831, 177] |  |

### `horus_colossus`

| ID | Elemento | Forma | Caixa x × y × z (m) | Centro (x, y) · z0 | Apoio | Qtd | Material | Chanfro/raio | Onde na imagem (px) | Notas |
|---|---|---|---|---|---|---|---|---|---|---|
| P7.0 | Envelope do colosso de Hórus (mãos incluídas) | orgânico | 19 × 7 × 36 | (-22, 6) · 3,8 | P1.1 | 1 | sandstone | orgânico | [153, 14, 549, 735] |  |

### `isis_colossus`

| ID | Elemento | Forma | Caixa x × y × z (m) | Centro (x, y) · z0 | Apoio | Qtd | Material | Chanfro/raio | Onde na imagem (px) | Notas |
|---|---|---|---|---|---|---|---|---|---|---|
| P8.0 | Envelope do colosso de Ísis (mãos incluídas) | orgânico | 18 × 7 × 36,5 | (22,5, 6) · 3,8 | P1.1 | 1 | sandstone | orgânico | [926, 21, 1294, 742] |  |

### `avenue`

| ID | Elemento | Forma | Caixa x × y × z (m) | Centro (x, y) · z0 | Apoio | Qtd | Material | Chanfro/raio | Onde na imagem (px) | Notas |
|---|---|---|---|---|---|---|---|---|---|---|
| P9.1 | Avenida de lajes | lajes | 6,8 × 55 × 0,25 | (0, -34,5) · 0 | ground | 1 | paving | 0,01-0,04 | — | sem image_box: a avenida passa por baixo da câmera |
| P10.1 | Estela grande | caixa | 1,1 × 1,1 × 2,4 | (-5,2 e espelho, -48) · 0 | ground | 2 | sandstone | 0,03 | [400, 844, 481, 986] |  |
| P10.2 | Estela com remate | caixa | 0,8 × 0,8 × 2,3 | (-4,6 e espelho, -37) · 0 | ground | 2 | sandstone | 0,03 | [520, 827, 563, 926] |  |
| P10.3 | Coluna com capitel campaniforme | caixa | 0,8 × 0,8 × 2,7 | (-4,0 e espelho, -28) · 0 | ground | 2 | sandstone | 0,02 | [580, 799, 611, 894] |  |

### `rocks`

| ID | Elemento | Forma | Caixa x × y × z (m) | Centro (x, y) · z0 | Apoio | Qtd | Material | Chanfro/raio | Onde na imagem (px) | Notas |
|---|---|---|---|---|---|---|---|---|---|---|
| P11.6 | Maciço rochoso atrás do pedestal | rocha | 50 × 20 × 15 | (0, 36) · 0 | ground | 1 | rock_desert | 0,02-0,10 | — | atrás do terraço (y 26…46); sobe junto às laterais do pedestal |
<!-- parts:end -->

## 4. Materiais e superfícies (PBR)
Nenhum existe na biblioteca (`shared/materials/`): três materiais **novos** (skill `add-material`, texturas Poly Haven
CC0 de arenito/areia ou geradas em `tools/`). `paving` pode ser variante de `sandstone`.

### novo: `sandstone` (arenito esculpido — colossos, terraço, pedestal, estelas)
- Usado em: P1–P8, P10, P11.5
- Cor base: ocre-dourado `#C9944E`–`#DBA862`; variação em manchas de 0,5–3 m (±8% de valor), faixas sutis de
  estratificação horizontal mais claras/escuras (`#B98545`/`#E0B06A`) a cada 0,2–0,6 m; cavidades e fendas escurecem
  para `#7A5530`; superfícies voltadas para cima com pó de areia mais clara `#E8B870`.
- Rugosidade 0,78–0,95; rostos e áreas lisas originais 0,65–0,72 (polimento antigo); rupturas recentes mais ásperas.
- Metálico 0. IOR 1,55.
- Relevo: grão 0,5–2 mm (normal de alta frequência); marcas de cinzel 2–5 cm em áreas planas; alvéolos de erosão
  (tafoni) 1–8 cm; esfoliação em placas 5–40 cm com degrau de 0,5–3 cm.
- Ópticas: sem SSS; leve dispersão nas bordas finas não necessária.
- Resolução: 4K (macro + detalhe em camadas) para colossos e pedestal; 2K para terraço; 1K para estelas.

### novo: `paving` (lajes da avenida)
- Usado em: P2.4, P9
- Cor `#B89468`–`#C9A272`, levemente mais cinza que `sandstone`; variação por laje ±6% de valor e leve desvio de matiz
  (umas mais rosadas, outras mais amarelas); quinas lascadas mais claras `#D4B07E`; rachaduras finas escuras `#6E5034`.
- Rugosidade 0,6–0,75 no centro (trilha polida pelo uso, faixa de ~4 m) e 0,85–0,92 nas bordas e nas lascas. Metálico 0. IOR 1,55.
- Relevo: grão fino 0,5–1 mm, depressões de desgaste 1–3 mm, micro-riscos lineares no sentido da avenida, poros 1–3 mm.
- Imperfeições: areia nas juntas e em poças rasas nas depressões; manchas escuras de óleo antigo/líquen seco ausentes (deserto).
- Resolução 2K, uma variação de textura por laje (offset aleatório) para não repetir.

### novo: `sand`
- Usado em: P1.7, P2.3, P9.2, P9.5, P10.5, P11.1–P11.2
- Cor `#E3A355` (sombra lateral `#C27E3A`) a `#F2BE6E` nas cristas iluminadas.
- Rugosidade 0,92–0,98; micro-brilhos (glints) esparsos de quartzo sob o sol. Metálico 0. IOR 1,54.
- Relevo: ripples (P11.2) + grão 0,2–0,5 mm. Textura 2K tileável, quebra de repetição por ruído de escala grande.

### novo: `rock_desert` (rochas soltas, penhascos, mesas)
- Usado em: P11.0, P11.3–P11.10
- Cor `#9A6A42`–`#B57E4C`, com verniz do deserto (manchas escuras `#5E3E26`) escorrendo nas faces verticais; estratos
  horizontais de 5–40 cm alternando claro/escuro; fraturas frescas mais claras `#C89660`; areia nas faces de cima.
- Rugosidade 0,85–0,95, mais lisa (0,75) onde o verniz é espesso e nas faces polidas pelo vento. Metálico 0. IOR 1,55.
- Relevo: fraturas angulosas, camadas salientes/reentrantes de 1–5 cm, alvéolos de erosão 1–10 cm, grão 1–2 mm.
- Resolução: 4K nas rochas do primeiro plano, 2K no maciço, 1K/sem detalhe nas mesas distantes.

## 5. Imperfeições e história
| ID alvo | Tipo | Onde exatamente | Tamanho / intensidade |
|---|---|---|---|
| P7.5–P7.7 | rachaduras longas | antebraço erguido de Hórus (diagonal, 2–3 rachaduras), braço pendente (vertical até o cotovelo, com bloco faltando) | 1–3 cm de abertura, 2–6 m |
| P7.5 | esfoliação | peitoral direito e abdômen de Hórus | placas de 0,3–1,0 m, degraus 2–5 cm |
| P7.3 | rachaduras | atravessando as pregas do saiote em diagonal | 2–4 |
| P7.1 | erosão por areia | base do bloco das pernas, faces de barlavento arredondadas | perda de 5–15 cm nas quinas |
| P6.11 | lascas grandes | peito e abdômen de Osíris quase todo descascado em camadas; ombro esquerdo com perda | profundidade até 0,6 m |
| P6.4 | erosão leve | ponta do nariz e lábios de Osíris levemente gastos | 1–3 cm |
| P8.2 | rachaduras ramificadas | quadril e coxas de Ísis, ramificando para baixo | rede de 6–10 rachaduras |
| P8.2 | bloco faltando | quadril esquerdo (lado da imagem à esquerda) com cavidade | 0,8 × 0,5, prof. 0,3 |
| P8.4 | rachaduras | antebraço erguido de Ísis | 2–3, finas |
| P8.5 | rachaduras e lascas | antebraço e cotovelo do braço pendente de Ísis | 3–5 rachaduras longitudinais finas + 2 lascas de 5–10 cm |
| P8.2 | esfoliação | frente das coxas e joelhos de Ísis | placas de 0,3–1,0 m com degrau de 2–5 cm |
| P6.8 | rachadura vertical | eixo da coroa branca de Osíris | 1 cm de abertura, ~3 m |
| P6.4 | manchas de escorrimento | bochechas e testa de Osíris | −15% de valor, manchas de 0,2–0,8 m |
| P3, P4 | desgaste | focinho e orelhas dos chacais e babuínos arredondados; areia no dorso e entre as patas | raio 2–5 cm |
| P8.13 | picotado | disco solar com alvéolos | 1–5 cm, densidade alta |
| P5.1 | arestas gastas | quinas do pedestal arredondadas pela areia | raio 5–15 cm |
| P5.9 | escombros | blocos caídos na borda superior do pedestal | ver P5.9 |
| P1.4 | relevos gastos | figuras dos painéis com contornos suavizados, rostos ilegíveis | perda de 30–60% da profundidade |
| P10.1 | capitel lascado | quinas do tampo das estelas grandes quebradas | 2–3 lascas por tampo |
| P9.1 | lajes quebradas | ver P9.3/P9.4 | — |
| todos | sujeira/areia em cavidades | areia clara depositada em toda cavidade voltada para cima (relevos, pregas, ouvidos, dobras do braço) | máscara por AO + normal para cima |
| todos | escurecimento por umidade antiga | faixa mais escura de 0,3–0,8 m logo acima da areia em todas as bases | −10% de valor |

## 6. Detalhes pequenos e junções
- Juntas das fiadas do terraço e do pedestal (P1.5): 1–2 cm, desencontradas; blocos com faces ligeiramente abauladas.
- Colossos: emendas de blocos **não** visíveis (esculpidos em monólito) — manter contínuo.
- Folga de 1–3 cm entre lajes (P9.2), preenchida de areia.
- Base dos chacais (P3.6) assenta sobre o parapeito com junta de 1 cm.
- Remate das estelas P10.2 com junta visível ao pilar.
- Hieróglifos: alturas de signo 0,25–0,4 m nas colunas do pedestal, 0,12–0,2 m nas estelas; relevo rebaixado de
  1–3 cm com fundo levemente mais escuro.

## 7. Aparência de referência (para avaliar, não para a cena)
- Sol a ~45° de elevação vindo da **direita e um pouco da frente** (azimute de +x, ≈20° para o lado da câmera, −y);
  frentes voltadas à câmera iluminadas; sombras nítidas caindo para a esquerda e para longe da câmera (−x, +y)
  (confirmado na sombra da estela grande esquerda, g2_r2c1); lado esquerdo de cada objeto em sombra quente refletida
  pela areia; faces direitas (rosto de Osíris, pedestal, rochas) iluminadas.
- Céu limpo, azul saturado `#2E6FD6` no zênite clareando para `#9CC4EE` no horizonte; sem nuvens.
- Névoa de distância quente e leve (mesas a 2–3 km dessaturadas e clareadas); nuvem de poeira soprada **para a esquerda**
  no pé do colosso de Hórus e sobre o terraço esquerdo (volumétrico, laranja-claro); poeira fraca (~30% da esquerda) também ao pé de Ísis e do bloco terminal direito; névoa de poeira fraca (~20%) com brilho no patamar do topo da escada, em volta dos chacais e no pé do pedestal.
- Exposição alta, contraste forte, saturação quente; profundidade de campo praticamente infinita (tudo nítido).
- Preset mais próximo: nenhum (os existentes são entardecer). Criar `shared/outdoor_desert_noon.tscn` (skill
  `new-climate-preset`).

## 8. Ordem de construção no Sculta
1. Bloquear volumes: terraço P1.1, escada P2.1, pedestal P5.1, caixas dos colossos e do busto; conferir razões de §2.
2. Terraço: cornija, pilastras, fiadas, painéis de relevo (relevo por subtração rasa).
3. Pedestal: toros, cornija com folhas, nicho, painel frontal com todos os motivos P5.6.a–f, colunas de hieróglifos.
4. Colossos e busto (um `.sculta` cada): corpo anatômico → saias/vestido → braços e mãos → cabeça → toucado/coroa →
   joias (colar, braçadeiras, pulseiras, peitoral) → barba → uraeus.
5. Chacais e babuínos.
6. Avenida: lajes por script (Python gera a lista, colada no `.sculta`), estelas, colunas, marcos.
7. Rochas, maciço e afloramentos.
8. Arredondar/chanfrar todas as arestas (§3) e aplicar `mat("...")` por parte.
9. Imperfeições de §5 por subtração (lascas, cavidades) e no material (rachaduras finas, sujeira).
10. Terreno de dunas fora do Sculta (relevo gerado em `tools/` → `gerado/`), com a avenida achatada.

## 9. Cobertura (imagem → plano)
| # | Visto na imagem (recorte + região) | Coberto em |
|---|---|---|
| 1 | Colosso de cabeça de falcão com coroa dupla (g3_r1c1) | P7 |
| 2 | Busto com coroa de plumas e barba longa (g3_r1c2) | P6 |
| 3 | Colosso feminino com chifres e disco (g3_r1c3) | P8 |
| 4 | Pedestal com cornija, nicho, olhos alados, ankhs, porta falsa (g3_r2c2) | P5 |
| 5 | Chacais deitados nos parapeitos (g3_r2c2) | P3 |
| 6 | Pequenas figuras sentadas ao lado das patas dos chacais (g3_r2c2) | P4 |
| 7 | Muro do terraço com relevos de figuras (g3_r3c1–c3) | P1.4 |
| 8 | Escadaria central (g3_r3c2) | P2 |
| 9 | Avenida de lajes rachadas (g3_r3c2) | P9 |
| 10 | Estelas com ankh e papiro (g3_r3c1, g3_r3c3) | P10.1, P10.2 |
| 11 | Colunas com capitel campaniforme (g3_r3c2) | P10.3 |
| 12 | Fileiras de marcos baixos (g3_r3c2) | P10.4 |
| 13 | Rochas no primeiro plano (g3_r3c1, g3_r3c3) | P11.3, P11.4 |
| 14 | Dunas e ripples | P11.1, P11.2 |
| 15 | Maciço rochoso atrás do pedestal | P11.6 |
| 16 | Mesas no horizonte | P11.8 |
| 17 | Poeira soprada à esquerda (g3_r3c1) | §7 |
| 18 | Rachaduras e lascas nas estátuas | §5 |
| 19 | Céu azul limpo, sol forte da direita | §7 |
| 20 | Trecho baixo esquerdo e bloco terminal direito do terraço (full x65–180; g3_r3c3 x520–650) | P1.6, P1.6.a |
| 21 | Alfardas da escada (g3_r3c2 x370–415, x650–700) | P2.2.a |
| 22 | Escombros no topo do pedestal (g3_r2c2 topo) | P5.9 |
| 23 | Afloramentos atrás dos colossos (g3_r2c1, g3_r2c3) | P11.7 |
| 24 | Afloramento médio direito (g3_r3c3 x700–1024 y150–245) | P11.9 |
| 25 | Taludes de rocha nas bases laterais (g3_r2c1, g3_r2c3) | P11.10 |
| 26 | Painéis emoldurados das estelas (g3_r3c1, g3_r3c3) | P10.1.c, P10.2.b |

## 10. Suposições e partes não visíveis
- Escala inteira derivada da escada (18 degraus × 0,21 m).
- Costas dos colossos: pilar dorsal liso com coluna central de hieróglifos (padrão egípcio), não visível.
- Pernas: Hórus com duas pernas-pilar e vão (P7.1); Ísis com bloco único (P8.1); sem pés esculpidos visíveis.
- Topo do terraço atrás da escada: pavimento `paving` contínuo até o pedestal e os colossos.
- Laterais e fundo do terraço: mesma composição do muro frontal, painéis lisos com fiadas.
- Profundidades (eixo y) estimadas por perspectiva e oclusão.
- Faixa atrás da mão pendente de Ísis: pilar dorsal tratado como liso; pode ter entalhes (indistinto na imagem).
- Atef de Osíris **sem** chifres de carneiro horizontais na base das plumas (indistinto na imagem; não inventar).
- Faces laterais do pedestal (P5.8): não aparecem (maciço encostado); hieróglifos ali são suposição.
- Elemento vertical atrás da mão pendente de Hórus: tratado como lateral do pilar dorsal (P7.2), não um cetro.

## 11. Fora do plano (decidido)
| Item apontado | Por que fica fora |
|---|---|

## 12. Histórico de verificação
| Loop | Veredito | Altas / médias / baixas | Entrou no plano | Decidido fora |
|---|---|---|---|---|
| 1 | INCOMPLETO | 2 / 13 / 14 | Pose e escala dos chacais; maciço rebaixado em talude; blocos dos chacais 8,5 m no plano do muro; alfardas; coroamento chato; plinto do muro; ponta esquerda mais baixa e bloco terminal direito em talude; colunas internas e figura da porta falsa; pernas de Hórus; afloramento médio; rochas reposicionadas para a FOV; **sol da direita-trás**; chanfros em todas as linhas; rosto de Ísis 3,3; lajes 1,2–2,2 (~250); coluna com base quadrada; estela de plinto único; remate em lótus; brinco e touca de Ísis; rachadura da coroa de Osíris; entulho ao pé do muro; paving/rock_desert completos; P5.8 e pilar dorsal como suposição; marcos incertos | — |
| 2 | INCOMPLETO | 2 / 3 / 10 | Chacais assentados sobre o bloco (y +1,25); coroa e plumas da atef alargadas; rosto 3,4 e barba 3,8 de Osíris; ponta esquerda 6,5 m e pilastras realinhadas; taludes de rocha nas bases laterais; sol lateral 45°; painéis e talude 2°; §9/§10 coerentes; coluna Onde corrigida; manchas no rosto de Osíris; desgaste de chacais/babuínos; poeira fraca à direita; sand IOR; raios das rochas; dobra do vestido de Ísis | — |
| 3 | INCOMPLETO | 1 / 3 / 5 | Tronco de Osíris 10,8 (conjunto ~36 m, razão 0,45); só 2 pilastras e 2 painéis contínuos; cotas z dos colossos; rocha externa de Ísis; rachaduras do braço pendente e esfoliação das coxas de Ísis; atef sem chifres de carneiro; IDs de P11 reordenados; usos de rock_desert; P10.5 | — |
| 4 | INCOMPLETO | 0 / 7 / 7 | Terraço assimétrico (direita ~7 m mais curta); braços 16–17 m com cotas da mão; sol da direita-frente (sombras para −x,+y); larguras de Hórus e Ísis; diâmetros da coroa dupla; abertura dos chifres; painéis emoldurados das estelas; 5 marcos por lado; babuínos em y +0,3; blocos dos chacais sem cruzar o pedestal; P1.6 sem cruzar Hórus; relevos na pilastra e no trecho baixo; borda do vestido sob o busto; §9 completa | — |
| 5 | INCOMPLETO | 1 / 2 / 7 | Corpo do terraço 51 m (x −28,5…+22,5); avenida 6,8 m com estelas, colunas e marcos reaproximados e reduzidos (~0,75); câmera a 3–3,5 m; painel direito 9,5 m; cabeça de Hórus 5,0; vestido 19 m; P10.1.a sem dúvida; coroamento dos blocos dos chacais; poeira no patamar; pilar de Ísis como suposição. **Incorporado sem novo loop (limite de 5).** | — |
| pós | — | — | `plan_check.py`: câmera ajustada (82 m, 5,6 m de altura, fov 35°, não 65 m / 1,7 m / 28 mm); maciço tirado de dentro do terraço; estelas voltam a ~2,3–2,7 m e x ±5,2 (o loop 5 tinha encolhido e aproximado demais); pontas do terraço estreitadas | — |
