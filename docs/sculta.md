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

Listas grandes de coordenadas (janelas, peitoris, cunhais, cravos): gere com um script Python e cole no `.sculta`
(o próprio `.sculta` registra que foi gerado).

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

`pedra`, `reboco`, `cantaria`, `telha`, `rocha`, `madeira`, `metal`, `janela`, `janela_escura`, `sandstone`, `sandstone_fine`, `paving`,
`rock_desert`, `sand` (e `casca`, `chao` para outros usos).
Nome sem arquivo correspondente em `shared/materials/` fica com a cor do Sculta (ex.: `luz`).
