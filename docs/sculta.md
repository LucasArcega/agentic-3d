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
| Peça no lugar errado em altura | `at=` posiciona pelo **centro**; `z0=` sobrescreve o z do `at` | Use `z0=` para apoiar a base; para pontos no ar, z explícito no `at` |
| `non-manifold result ... (auto-rolled back)` | Peças que só **encostam** (face, aresta ou vértice), ou faces coplanares | Sobreponha alguns cm ou afaste. Ex.: cilindro de raio 1,8 tocando a face de uma caixa → 1,85; muralha que terminava exatamente na base da torre → estendida 0,15 m para dentro |
| Erro numa linha que é o início da parte | O erro aponta a parte, não a operação | Bisseção: compile a parte acumulando uma linha por vez (`sed -n inicio,Np` + `mat(...)` num arquivo temporário) |
| Blocos empilhados dão non-manifold | Altura igual ao passo (faces encostadas) | Altura 3 cm maior que o passo (sobreposição) e faces externas em planos levemente diferentes |
| `--render` com arquivo dá "unexpected extra input file" | Sintaxe do subcomando | Valide pelo Godot (prints) |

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

`pedra`, `reboco`, `cantaria`, `telha`, `rocha`, `madeira`, `metal`, `janela`, `janela_escura` (e `casca`, `chao` para outros usos).
Nome sem arquivo correspondente em `shared/materials/` fica com a cor do Sculta (ex.: `luz`).
