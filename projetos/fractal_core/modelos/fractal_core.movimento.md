# Fractal Core: plano de movimento

Objetivo: o modelo parece um organismo, não um mecanismo. Estado: **plano, nada implementado**.
Unidade: 1 u = 100 px da capa. Eixos do Godot: x direita, y cima, +z para a câmera. Origem no ponto de luz.

## 1. Regras do movimento
1. **Um relógio só.** Tudo deriva da respiração e do pulso; nenhuma peça tem temporizador solto.
2. **Nasce na luz.** Ordem: luz → raiz → meio → ponta → mantos. O atraso cresce com a distância da luz.
3. **A capa é o repouso.** Com `t = 0` a cena é idêntica à de hoje; todo movimento parte dela e volta a ela.
4. **Quase simétrico.** Direita com 4% a menos de amplitude e 0,12 s de atraso em relação à esquerda.
5. **Nunca igual.** Período e amplitude variam a cada ciclo; há pausas e suspiros.
6. **Pouco e legível.** O vidro quase não se move, para o corpo parecer mole por contraste.

## 2. Relógio mestre

| Sinal | Forma | Calmo | Alerta |
|---|---|---|---|
| Respiração | inspira 38%, pausa 6%, expira 46%, pausa 10%; entradas e saídas suaves | 6,0 s ± 12% | 3,5 s |
| Suspiro | respiração com 1,4× a amplitude, dentro do limite da seção 4 | a cada 7–11 ciclos | não ocorre |
| Pulso | batida dupla: segunda batida 0,28 s depois, com 60% da força | 52 bpm | 84 bpm |
| Deglutição | onda que percorre o túnel da borda ao fundo em 1,6 s | a cada 2–3 ciclos | suspensa |
| Arrepio | frente que corre da luz para fora a 4 u/s | a cada 20–40 s | na entrada do estado |

Semente fixa, para o mesmo `t` dar sempre a mesma pose.

## 3. Articulações

"Inspira" leva a peça ao valor da primeira amplitude; "expira", ao da segunda.

| ID | Peça | Eixo e pivô | Inspira | Expira | Atraso na ponta | Tipo |
|---|---|---|---|---|---|---|
| A1 | asa esq./dir. | vertical (y) em (0, 0, −3), dobra crescente de r 0,3 a 2,2 u | 2° para trás | 6° para a frente | 0,6 s | dobra |
| A2 | lobos da asa | vinco horizontal da asa | abrem 2° | fecham 4° | 0,8 s | dobra |
| A3 | borda externa da asa | faixa final, r > 3,4 u | 0,04 u | −0,08 u | 1,0 s | onda |
| C1 | cúpula de cima | horizontal (x) em (0, 0, −3) | 3° para cima | 2° para baixo | 0,4 s | dobra |
| C2 | cúpula de baixo | horizontal (x) em (0, 0, −3) | 2° para baixo | 3° para cima | 0,5 s | dobra |
| B1 | bojo | centro; escala radial | +2% | −1,5% | 0,3 s | escala |
| B2 | túnel | anéis ao longo de z, de −2 a −12 u | deglutição: −12% do raio na crista | | 1,6 s no total | onda |
| O1 | globo de cima | centro (0; 1,94; 0,62); herda C1 | olhar: ±14° na horizontal, ±9° na vertical | | — | giro |
| O2 | globo de baixo | centro (0; −2,17; 0,72); herda o bojo | igual a O1, 60 ms depois | | — | giro |
| P1–P4 | pálpebras (2 por olho, **peças novas**) | eixo horizontal no centro do globo | abertas | piscada | — | giro |
| H1 | chifres | base em (±1,5; 2,3; 0,8), 4 trechos em cadeia | 2° por trecho | −3° por trecho | 0,25 s por trecho | cadeia |
| M1 | manto de baixo | crista presa, barra livre | onda de 0,12 u na barra | | período de 9 s | onda |
| M2 | capuz | topo preso | onda de 0,08 u | | 9 s, em oposição a M1 | onda |
| F1 | fibras | superfície inteira | arrepio: +60% no relevo dos fios na frente da onda | | — | relevo |

Acompanham, sem articulação própria:

| Item | Movimento |
|---|---|
| Luz e halo | pulso: +18% de energia; respiração: +10% |
| Névoa clara | deriva de 0,05 u e intensidade junto com a respiração |
| Esferas | a corrente que já existe acelera 1,6× na inspiração e para na pausa; as próximas das asas acompanham A1 |
| Lâminas | giro da espiral de 0,4°/s em torno de z, com ±1° de balanço individual |
| Vidro | deriva de até 0,03 u, com período acima de 20 s |

## 4. Limites medidos
Medição em 2026-12-31 sobre o `core.glb` atual: porcentagem dos vértices da peça que atravessam a vizinha. É uma
estimativa pelo ponto mais próximo (`python projetos/fractal_core/modelos/fractal_core_clearance.py`, 8 s): vale a **diferença em relação ao repouso**, não o valor absoluto.

| Peça | Repouso | Resultado | Consequência |
|---|---|---|---|
| Asa × bojo, para trás | 2,2% | 2°: 3,8%; 4°: 8,9% | só 2° para trás; por isso a respiração dobra mais para a frente |
| Asa × bojo, para a frente | 2,2% | 2°: 2,4%; 4°: 4,7%; 8°: 9,6% | 6° só se o bojo contrair menos na frente da asa; começar em 4° |
| Asa × cúpula de baixo | 0% | 4° para a frente: 0,4% | folga boa |
| Cúpula de cima × bojo | 5,3% | entre 4,1% e 6,7% em ±4° | livre nessa faixa |
| Cúpula de cima × olho | 1,9% | não piora até ±4° | o olho herda C1 para não escorregar |
| Cúpula de baixo × cavidade | 0,1% | 2° para baixo: 0,7%; 4°: 1,6% | limite de 2° ao abrir |
| Cúpula de baixo × asa | 0% | 4° para cima: 0,7%, 0,05 u de fundo | 3° ao fechar |

O repouso já tem peças que se cruzam, escondidas na vista da capa. As dobras vão expor parte disso de lado.

## 5. Olhos
- **Pupila:** fenda vertical escura no shader do globo. A capa não tem pupila: em repouso ela fica fechada num traço
  quase invisível e abre conforme a câmera se afasta da vista da capa ou chega perto.
- **Olhar:** alvo na câmera, limitado a ±14° e ±9°. Saltos de 40–70 ms, fixação de 1–4 s e microtremor de 0,3°.
  Um salto em cada cinco vai para uma esfera próxima, não para a câmera.
- **Piscada:** fecha em 0,10 s, segura 0,04 s e abre em 0,25 s, a cada 3–8 s. O olho de baixo pisca 80 ms depois e, uma
  vez em cada seis, sozinho.
- **Pálpebras:** cascas finas de `fibre_skin`, em duas metades por olho, recolhidas nas dobras que já existem. A de
  baixo não pode ser o lábio da cúpula: ela encosta no globo e na cavidade (seção 4).

## 6. Estados

| Estado | Quando | O que muda |
|---|---|---|
| Calmo | câmera a mais de 12 u | valores "calmo" da seção 2; olhar divaga |
| Atento | entre 5 e 12 u | olhar preso na câmera, pupila a 40%, chifres apontam para ela |
| Alerta | menos de 5 u | respiração curta, asas 2° mais fechadas, pálpebras a 60%, pulso rápido |
| Susto | câmera acima de 9 u/s a menos de 8 u | piscada, contração em 0,15 s, arrepio; volta em 3 s |

Transição entre estados em 1,5 s, com margem de 1 u para não oscilar na fronteira.
Tecla `V`: liga e desliga o movimento, voltando ao repouso em 1 s. Vista 1 (capa): o movimento cai para 40%.

## 7. Técnica
**Deformação no shader, giro por nó.** O núcleo tem 1,8 milhão de triângulos em peças sólidas; as dobras são poucas e
suaves. Um esqueleto exigiria pesos por osso e só compensaria para poses muito diferentes.

| Parte | Como |
|---|---|
| Relógio e estados | `shared/life_rhythm.gd`: recebe `t` e a distância da câmera, devolve respiração, pulso, deglutição e estado |
| Dobra, onda, relevo | função de vértice em `fibre.gdshader`, desligada por padrão (`life_amount = 0`), para não afetar outras peças |
| Pesos | `UV2` gravado pelo gerador: x = distância da raiz (atraso), y = posição entre os lobos ou da crista à barra |
| Qual articulação | parâmetro por instância: eixo, pivô, amplitudes e lado |
| Olhos, pálpebras | nós próprios, girados pelo script; O1 usa a mesma conta de C1 |
| Esferas | mesma função de dobra, em GDScript, na posição de cada instância |
| Lâminas, vidro | transformação do nó |

Cuidados:
- A normal gira junto com a dobra; nas ondas ela é recalculada, senão a luz não acompanha.
- Aumentar a margem de recorte das malhas, para não sumirem na borda da tela.
- Conferir rastro do TAA nas asas e nos fios; se houver, reduzir a velocidade do arrepio antes de mexer no TAA.
- A sombra da lâmpada central passa a ser recalculada a cada quadro.
- O vidro recebe a imagem por UV gravada: pode mover sem descolar. Deriva pequena, senão a soma das folhas deixa de
  dar a capa.

## 8. Etapas e portões
Cada etapa só começa com a anterior aprovada. Folha de tempo = 8 fases do ciclo lado a lado, de frente e a 3/4.

| # | Etapa | Entrega | Portão |
|---|---|---|---|
| 0 | Base | relógio, `UV2`, `--life-t=<s>` para congelar a pose, verificador de folga | com `t = 0`, print igual ao atual (ΔE das 13 caixas muda ≤ 0,3) |
| 1 | Respiração (A1, A2, C1, C2, B1), em argila | asas, cúpulas e bojo | vértices atravessando ≤ repouso + 2 pontos em todas as fases; aprovação do ritmo em vídeo |
| 2 | Costas do núcleo | bojo e cone com fibra, sem emenda | nenhuma emenda visível na folha de tempo a 3/4 e por trás |
| 3 | Luz e esferas | pulso, corrente, névoa | luz da capa com ΔE ≤ 10 em todas as fases |
| 4 | Olhos | pupila, olhar, 4 pálpebras | olho fechado sem fresta; pupila some na vista da capa |
| 5 | Acompanhamento (A3, H1, M1, M2, lâminas, vidro) | pontas, chifres, mantos | atraso visível da raiz à ponta; sem peças se cruzando de frente |
| 6 | Deglutição e arrepio (B2, F1) | ondas ocasionais | sem rastro nem cintilação em vídeo |
| 7 | Estados | calmo, atento, alerta, susto | aproximar e afastar 3 vezes sem salto de pose |
| 8 | Fecho | cena completa | 24 FPS com 1% mais lento ≥ 22; vídeo de 30 s em tomada única; revisor visual |

Primeiro resultado para você julgar: vídeo de 12 s da etapa 1, em argila.
O FPS só entra na etapa 8. Ponto de partida: 24,1 FPS, 13 ms de GPU por quadro, de 41,7 ms disponíveis.

## 9. Riscos

| Risco | Sinal | Saída |
|---|---|---|
| Parece máquina | ciclo reconhecível em 3 repetições | mais variação de período e atraso, não mais amplitude |
| Parece borracha | asa inteira dobra junto | dobra concentrada no vinco e na borda |
| Avesso cru à mostra | manchas lisas e azuis a 3/4 | etapa 2 antes de aumentar a amplitude |
| Pintura da capa estica | fios largos nas dobras | limitar A2; os fios do shader cobrem o resto |
| Serrilha em movimento | borda da asa cintila | corrigir a borda externa na etapa 5 |
| Olhos viram desenho animado | olhar gruda na câmera | mais fixações fora da câmera, menor curso |

## 10. Decisões assumidas
Valem se não houver objeção:
1. Pupila em fenda vertical, invisível na vista da capa.
2. Os dois olhos pertencem à mesma criatura e olham para o mesmo ponto.
3. Reage à câmera, não ao clique nem ao mouse.
4. Sem som e sem sincronia com música nesta versão; o relógio mestre deixa um ponto de entrada para isso.
5. As costas do núcleo entram logo depois da respiração.
