# Modelagem no Sculta

## Linguagem (o que usamos)

- Z para cima, metros. Partes nomeadas: `muralha = box(...) | add(...) | cut(...) | mat("pedra", color=..., roughness=...)`.
  Cada parte vira uma malha no `.glb` com `--scene`.
- Primitivas: `box(sx, sy, sz, at=..., z0=..., rot=...)`, `cyl(r, h, segs=, axis=x|y, at=, z0=)`,
  `cone(r0, r1, h, segs=, at=, z0=)`, `sphere(r, at=)`, `loft([(z, [(x, y), ...]), ...])`,
  `extrude2d([(x, y), ...], a, b) | rot(rx, ry, rz) | move(x, y, z)`.
- `at=[(...), (...)]` com lista instancia a mesma primitiva em vários pontos (janelas, ameias, cravos): uma linha só.
- Compreensão de lista: só `[... for i in range(n)]`.

## Armadilhas (custaram tempo)

| Sintoma | Causa | Correção |
|---|---|---|
| Roupa "engole" as pernas, lê como vestido | `loft` é sólido: o que está dentro some | Recortar a abertura (prisma `extrude2d(...) \| rot(90,0,0)`) onde o corpo aparece; o perfil lateral continua dado pelas abas |
| Colar/acessório sai como prateleira à frente do peito | Anel revolvido não segue o tronco | Casca: `loft` das seções medidas do tronco (`sections` do `blender_figure.py`) + 7 cm; borda em V com dois `cut(box \| rot(0,±20,0))` |
| Peça no lugar errado em altura | `at=` posiciona pelo **centro**; `z0=` sobrescreve o z do `at` | Use `z0=` para apoiar a base; para pontos no ar, z explícito no `at` |
| `non-manifold result ... (auto-rolled back)` | Peças que só **encostam** (face, aresta ou vértice), ou faces coplanares | Sobreponha alguns cm ou afaste. Ex.: cilindro de raio 1,8 tocando a face de uma caixa → 1,85; muralha que terminava exatamente na base da torre → estendida 0,15 m para dentro |
| Erro numa linha que é o início da parte | O erro aponta a parte, não a operação | Bisseção: compile a parte acumulando uma linha por vez (`sed -n inicio,Np` + `mat(...)` num arquivo temporário) |
| Blocos empilhados dão non-manifold | Altura igual ao passo (faces encostadas) | Altura 3 cm maior que o passo (sobreposição) e faces externas em planos levemente diferentes |
| `ERR: unexpected character ':'` | Comentário com `//` | Comentário no `.sculta` é `#` |
| `ERR: expected 3-tuple` | `at=(x,y)` | `at=` sempre `(x,y,z)`, mesmo com `z0=` |
| Peça girada sai do lugar | `rot`/`scale` giram em torno da **origem do mundo** | Modele na origem, gire, depois `move`. `rot(+a,0,0)` leva +z para −y |
| Pregas/caneluras somem no `loft` | `loft` reduz seções densas (120 → ~72 pontos) | `sweep(perfil, [p0,p1], scale_end=k)` mantém os vértices (no caminho +z o x do perfil vira y) |
| `sphere(r, at=[lista])` pesado | Resolução alta (~860 tris por instância) | `sphere(r, segs=8, ...)` para contas e pequenos volumes |
| `add()` de tubos/cilindros dá non-manifold | Tubos que se tocam (espaçamento < 2r) | Fileiras intercaladas como partes separadas (partes podem se sobrepor) |
| `cut(sphere, at=[90 pontos])` leva minutos e falha | Muitos cortes curvos numa superfície curva | Picotado e alvéolos ficam no material |
| `bevel(...)` dá "folds faces" | Degraus de estrato mais finos que o chanfro | Chanfro menor que o degrau, ou sem chanfro |
| Elipsoides somados mostram costura / lascas viram buracos a 85 m | Relevo anatômico como volumes separados; lascas de fundo plano | Some o relevo nas seções do `loft` (função no gerador); lasca = placas rasas (3–10 cm) |
| `--render` com arquivo dá "unexpected extra input file" | Sintaxe do subcomando | Valide pelo Godot (prints) |
| Peça anexa (aba, cabelo) fica para trás / vira "poste" depois de mover a cabeça | Herdou o transform do grupo em vez de acompanhar o volume | Peças anexas em coordenadas finais, fora do grupo; conferir em 3/4 frente **e** 3/4 trás |
| Dobra ou prega fina lê como risco | Tubo fino de raio constante | `sweep` grossa com centro enterrado (relevo = r − profundidade) e `scale_end` < 1 para sumir sem aresta |
| Membro em dois trechos mostra anel na emenda | Duas `sweep` com o mesmo raio na junta | Um trecho só |
| Perda de bloco lê como furo redondo | Cavidade feita com elipsoide | Prisma `extrude2d` de polígono irregular, fundo em degraus, alinhado à tangente |
| `extrude2d` dá "área não positiva" | Polígono horário | Contorno CCW |
| `mcp__sculta__eval` com `out=` estraga o `.glb` | Grava só a última parte | `out` só no CLI, ou caminho de teste |
| Laje/bloco com chanfro, lasca ou fenda sem booleanos | — | `loft` de polígono (côncavo vale) com 3 seções, a última reduzida; `loft \| cut \| rot \| move` dentro de `add()` para variação por peça |
| Topo de rocha "liso" | Último estrato plano | 2–3 seções finais deslocadas do centro e menores (calota facetada) |
| `loft` em trapézio sai assimétrico (x −1,52…+1,44 para meia-largura 1,52) | Reamostragem do perímetro não cai nos cantos | Tolerar (~0,08 m; num bloco de 5 m chega a 0,18 m e deixa aparecer a peça de trás) ou `extrude2d` por segmento; bloco com chanfro: `add(box(...), sweep(perfil, [p0,p1], scale_end=k))`, cantos exatos; `mirror(x)` numa peça que cruza x = 0 dá auto-interseção |
| Faixa inclinada deixa vão sob a peça de cima | Caixa do plano (z0, altura) + inclinação é ambígua | Fundo nivelado e topo cortado por plano inclinado (`cut`); a peça de cima afunda nesse plano e o z0 dela é o visível |

Listas grandes de coordenadas (janelas, peitoris, cunhais, cravos): gere com um script Python e cole no `.sculta`
(o próprio `.sculta` registra que foi gerado).

## Princípios de modelagem a partir de vistas

Conceitos de modelagem poligonal por referência, independentes da ferramenta (fontes: tutorial "First steps | 3D
Modeling with Blender for Cosplay", Kamui Cosplay, princípios 1–12; vídeo "Estudei a filosofia de modelagem 3D do
Japão por 30 dias", com o método de veteranos do anime 3D/Guilty Gear, princípios 13–19; tutorial "Esculpa seus
músculos", PIXXO 3D, princípios 20–25; vídeos de dez/2026 sobre polos em superfície dura, erosão por nós de geometria,
baixo-relevo por separação de frequência, decimar em vez de retopologia e um timelapse da "Green Head" egípcia de
Berlim, princípios 26–33). Valem para Sculta, Blender e peças de impressão. Luz: `ambiente-e-luz.md`.

| # | Princípio | Na pipeline hoje |
|---|---|---|
| 1 | **Referência antes da forma:** vistas ortogonais (frente + lado, no mínimo) na mesma escala e alinhadas; referência torta faz tudo torto | vistas 4K, `sheet_views.py` |
| 2 | **Forma = duas projeções:** cada ponto é posto na frente (X, Z) e corrigido no lado (Y); o volume é a interseção das silhuetas | manual no Sculta (lacuna: casco por silhuetas automático) |
| 3 | **Simetria é restrição, não cópia:** modelar meia peça sobre um eixo fixo, costura soldada no plano de simetria (sem fenda no meio) | espelhar por código |
| 4 | **Crescer por extrusão, do pouco ao muito:** plano → bordas estendidas → espessura só no fim, extrudando o contorno | `extrude2d`, `loft` |
| 5 | **Pouco detalhe até a forma estar certa:** blocos o maior tempo possível; refino depois | portão de forma em `--clay` (`staged-match.md`) |
| 6 | **Quadriláteros onde a malha subdivide ou deforma:** subdividem e suavizam previsivelmente; ali triângulo e face de 5+ lados dão defeito; cortar em laços de aresta (loop cut). Fora disso vale o 14 | sem regra (lacuna) |
| 7 | **Suavidade controlada por vinco:** subdivisão arredonda tudo; o vinco (crease) mantém arestas duras. Peça rígida: contorno externo duro, miolo suave. É o que separa peça fabricada de bolha | subdivisão só em figura (lacuna: receita de superfície dura) |
| 8 | **Detalhe por subtração:** rebaixo e entalhe saem de uma peça cortadora subtraída (booleana), não modelados na malha | `cut(...)`, `relief_panel.py` |
| 9 | **Orientação das faces:** toda face tem um lado de fora; face invertida quebra sombra, booleana e impressão — checar como invariante | não verificado (lacuna) |
| 10 | **Encaixe contra o corpo real:** peça vestível conferida sobre o scan de quem usa, não só por medidas | não há (lacuna) |
| 11 | **Unidade e escala explícitas até a saída:** o tamanho físico sobrevive à exportação; fixar e conferir, não descobrir por tentativa | mm no `.sculta`, `print_check.py` |
| 12 | **Desgaste conta a história do material:** camadas que se revelam nas quinas e nas áreas expostas (base metálica → tinta → raspada no atrito) | `edge_wear`, `spall` (`materiais.md`) |
| 13 | **Regiões de forma × regiões de ligação:** modele as massas que dão forma (tronco, coxa, braço, peça) separadas e só depois una pelas juntas; geometria a mais numa região não se espalha pelas outras pelo fluxo de arestas | peças separadas no Sculta; figura MPFB é uma malha só |
| 14 | **Topologia serve ao propósito:** "só quads, polos no lugar" é convenção de estúdio para passar a malha adiante (rigger, animação). Triângulo e corte que quebra o fluxo são aceitáveis se a forma final fica certa. Render parado e peça que não deforma (nível 4, arquitetura, impressão) podem triangular à vontade | a pipeline já triangula no `.glb` |
| 15 | **Refinar à mão, não subdividir e aplicar:** subdivisão aplicada só multiplica vértices sem dar forma; acrescente geometria só onde a forma pede | lacuna: `subdiv` alto no `blender_figure` como substituto de forma |
| 16 | **N-gon como ferramenta de forma:** dissolva as arestas da região a mudar (vira uma face só), desenhe a nova forma com faca/linhas (músculo, maçã do rosto, borda) e limpe depois: na limpeza só o n-gon sai, triângulo pode ficar | sem equivalente (o `relief_panel`/`project_relief` desenha por mapa, não por linha) |
| 17 | **Perfil + frente, depois preencher:** desenhe o contorno de lado e o de frente, una e preencha rápido com faces grandes; só então esculpa as formas internas | igual ao 2 (lacuna: casco por silhuetas) |
| 18 | **Esforço proporcional ao que aparece:** cabelo em planos, o que a câmera não mostra fica bruto; para render parado, não refine topologia que ninguém vê | câmera do plano e orçamento de triângulos |
| 19 | **Pose cedo:** a referência neutra (T-pose, vistas) dá a proporção; a referência posada dá forma e vida. Faça o blockout, ponha na pose logo e compare com a referência posada antes de detalhar (perna curta, pescoço longo, volume faltando aparecem aí) | parcial: `joints`/`pose` do `.body.json` e `figure_rows`, mas a pose costuma vir depois da forma |
| 20 | **Anatomia por massas primitivas:** tronco em bloco + uma cápsula/placa por grupo muscular (peitoral, abdômen em 6 placas, deltoide, bíceps, oblíquo), posicionadas e espelhadas; cada peça é fechada (estanque) para a fusão funcionar | `blender_sculpt.py` (metaballs: elipsoides e cadeias) |
| 21 | **Fundir por voxel, depois simetrizar:** juntar as peças e remalhar por voxel vira uma malha só, contínua; a remalha sai levemente assimétrica, então simetrize antes de esculpir | metaball já funde; simetria não é reaplicada (conferir) |
| 22 | **Arquivo-base reutilizável:** o corpo de primitivas é feito uma vez e ajustado (escala, posição) a cada personagem, em vez de recomeçar | corpo MPFB + `.body.json` (mesma ideia, mais completa) |
| 23 | **Ordem do esculpir:** suavizar as junções → volume com faixas de argila → grandes massas com grab → linhas de separação com vinco (V das costas, coluna, contorno do deltoide) → mais argila de um lado do vinco → suavizar onde a linha encontra um grupo grande → detalhe pequeno (clavícula, fúrcula como argila invertida). Suaviza-se mais do que se acrescenta | `blender_brush.py` (traços Grab, Clay Strips, Smooth...) sem ordem prescrita (lacuna) |
| 24 | **Músculo sobreposto = vinco + volume de um lado:** a linha marca a borda e a argila só do lado de cima faz um músculo passar por cima do outro; a ponta da linha some suavizada, nunca termina seca | idem; o relevo projetado só dá sulco simétrico |
| 25 | **Fechar com grab, não com mais detalhe:** quando as linhas estão postas, pare de esculpir detalhe e só redistribua volume (põe onde falta, tira onde sobra) olhando a referência | combina com o platô do `item-match` |
| 26 | **Polos fora das arestas duras:** polo de 3 (N) ou 5 (E) arestas desvia o laço de apoio e afunda a aresta vincada, por mais que se subdivida. Polo vai para dentro da face ou para um canto (no canto o fluxo dobra junto); para tirá-lo da aresta: chanfro com perfil 1 ou faca + unir. E-polo nasce na base de extrusão e no laço de apoio em volta de um detalhe; N-polo no topo de canto extrudado; polo de 6 evitar | só vale para malha que subdivide (Blender); o CSG do Sculta não tem polo (lacuna da receita de superfície dura) |
| 27 | **Laço de apoio, não vinco, para aresta dura em superfície curva:** o vinco belisca; dois laços paralelos à aresta dão dureza sem distorcer a curvatura. Espaçar e relaxar os laços por igual | idem |
| 28 | **Testar a superfície pelo reflexo:** matcap duro ou listras (zebra) mostram afundado, costura e polo mal posto que a luz da cena esconde; o reflexo tem que seguir a curvatura, reto onde a peça é reta | lacuna: `validate.py` não tem vista de matcap/zebra |
| 29 | **Erosão geométrica procedural:** quina gasta = arestas acima de um ângulo → tubos com raio variado por ruído (reamostrar a curva para ter resolução) → SDF/remalha → distorção fina → subtração booleana em modo estanque. Erosão de face = pontos espalhados, apagados por ruído com viés → SDF com raio aleatório (profundidade variada) → distorção → subtração. Depois apagar ilhas soltas pela área total da ilha. Funciona em qualquer malha e se refaz ao mudar o modelo | lacuna: o shader tem `edge_wear`/`spall` só em cor e normal; nada tira volume da pedra (seria uma etapa Blender headless, nível 4) |
| 30 | **Baixo-relevo por separação de frequência:** volume global (baixa frequência, de profundidade estimada: evita o relevo achatado), estrutura principal (altura) e linhas entalhadas (curvatura, alta frequência), com pesos altura > volume > linhas; entrada ≥ 2K (abaixo disso a curvatura vira serrilhado); queda suave na borda da figura (sem dente de serra); fundo limpo e escuro isola a silhueta | parcial: `project_relief.py` usa uma banda de brilho só; `canny_lines.py` já acha as linhas; falta a banda de volume (um estimador de profundidade local e gratuito resolveria) |
| 31 | **Pedra polida engana a leitura de forma:** reflexo e brilho de foto escondem a forma e inventam formas falsas; leia a forma em várias fotos e luzes, não pelo sombreado de uma só | alerta para `project_relief.py` (brilho vira altura: um reflexo vira calombo) |
| 32 | **Câmera da peça = câmera de cada foto:** referências tiradas de ângulos e focais diferentes; gire o modelo para o ângulo de cada foto e compare lado a lado, com a silhueta em preto sempre à vista. Parte quebrada é reconstruída com os traços típicos do estilo (nariz egípcio), não copiada | vistas 4K por ângulo + IoU de silhueta; reconstruir × copiar o dano é decisão do plano |
| 33 | **Decimar em vez de retopologia:** decimar preserva a silhueta, é instantâneo e deforma bem o bastante até para animação; vigiar o total de polígonos e manter densidade com grupo de vértices onde dobra (dedos, rosto) | `max_tris` no `blender_figure`/`blender_sculpt`/`blender_fit_mesh`; lacuna: densidade por grupo de vértices |

## Receitas de arquitetura (castelo)

- **Telhados:** torre **quadrada** → pirâmide de 4 águas; torre redonda → cone. Nunca cone redondo sobre torre
  quadrada. Os dois com **beiral curvo**: `loft` com 4 seções (aba larga e rasa com ~1,18× o raio da parede, depois
  0,93×, 0,5× e a ponta com raio ~0,04). Beiral sempre maior que a parede.
- **Cumeeira:** `cyl(0.15, comprimento, axis=x, at=(.., .., z_cumeeira - 0.08))` nas águas do corpo/ala.
- **Paredes grossas:** corte das janelas com profundidade 2,4 m centrado na face (1,2 m para dentro) + arco
  `cyl(0.45, 2.4, axis=y)`; vidro recuado ~0,9 m da face. Lateral do vão e sombra interna aparecem de perto e de longe.
- **Base em talude:** `loft` da planta alargada 0,6 m em z≈-0,1 até a planta da parede (recuada 5 cm) em z≈2. Deixe o topo
  do talude abaixo do peitoril mais baixo (senão o corte da janela entalha o talude).
- **Cantaria** (`mat("cantaria")`, pedra clara): cordão entre andares (caixa 0,22 m que sobra 15 cm), cornija no topo,
  cunhais alternando 0,95×0,55 e 0,55×0,95 a cada 0,5 m (altura 0,53), peitoris sob cada janela.
- **Janelas:** vidros em partes próprias: `mat("janela")` (acesa, interior falso) e `mat("janela_escura")`. Emissivos
  simples (`mat("luz")`) com `emissive` ≤ 1 por canal (acima estoura para branco).
- **Portão:** tábuas recuadas no arco (caixa + meio-cilindro, 16 cm), sulcos com `cut(box(0.025, 0.04, ...))`,
  travessas e cravos em `metal`.
- **Lampião de parede:** braço (caixa fina saindo da parede), haste, tampa `cone(..., segs=4)`, 4 hastes verticais,
  base, e vidro em parte `luz`. A luz de verdade é criada no Godot.
- **Mastro:** cilindro fino acima do pináculo + esfera; a bandeira é criada no Godot.
- **Calha e condutor:** cilindros em `metal` sob o beiral e descendo num canto (fora de janelas e cunhais).
- Outros detalhes baratos que rendem: mísulas sob andares em balanço, ameias, pináculos, mansardas, chaminés.

## Topo no estilo Bran (castelo do Drácula), o que mais vende realismo

Referências: fotos do Castelo de Bran (Wikimedia Commons). A silhueta contra o céu é o que a cinemática mais mostra.

- **Donjon com mirante:** a torre quadrada mais alta não termina em pirâmide lisa: parapeito (caixas 0,45 m de espessura,
  1,3 m de altura) + ameias 0,7×0,45×0,75 + guarita 3×3 m no meio com pirâmide própria de 4 águas e pináculo.
- **Cones íngremes com beiral "chutado":** `loft` com 5 seções (1,23× o raio da parede, 1,06×, 0,77×, 0,4×, ponta),
  altura do cone ~4× o raio; lucarna pequena (caixa + `extrude2d` de 2 águas) atravessando o cone.
- **Chaminés altas e finas** (0,75 m, 5–6 m acima do beiral) com capa em `cantaria` (base, corpo e tampa).
- **Oitão em cruz na frente com enxaimel:** telhado de 2 águas atravessando a água principal. O telhado é **maciço**:
  recorte a ponta (`cut` de um triângulo menor, ~0,85 m de fundo) **até atrás** da parede do oitão, senão o fundo do
  recorte continua sendo telha. Vigas de `madeira` 12 cm à frente da parede (sobrepondo 2 cm).
- **Mãos-francesas** sob os beirais: viga 0,16×1,1 saindo da parede + escora inclinada 40°, a cada 0,8 m.
- **Balcão de pedra com mísulas** (3 degraus de caixas recuando) diante de uma janela do 1º andar.
- **Reboco claro** (`mat("reboco")`) no corpo e torres redondas; pedra aparente só no donjon.

Depois de recompilar o `.glb`, rode `--import` antes dos prints e do `--bake-gi`: sem isso o Godot usa a importação
antiga (os prints e o GI saem com o modelo anterior).

## Nomes de materiais reconhecidos pela biblioteca

`pedra`, `reboco`, `cantaria`, `telha`, `rocha`, `madeira`, `metal`, `janela`, `janela_escura`, `sandstone`, `sandstone_fine`, `fibre_skin`, `fibre_dark`, `pearl`, `mantle`, `paving`,
`rock_desert`, `sand` (e `casca`, `chao` para outros usos).
Nome sem arquivo correspondente em `shared/materials/` fica com a cor do Sculta (ex.: `luz`).
