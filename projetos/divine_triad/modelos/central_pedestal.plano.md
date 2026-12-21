# Sub-plano: `central_pedestal`

Gerado por `tools/plan_check.py --model-plans` a partir de `divine_triad_temple.plano.json` (não editar à mão).
Plano geral: `divine_triad_temple.plano.md` (materiais, aparência, ordem de construção).

Técnica `sculta` · `modelos/central_pedestal.sculta` → `modelos/central_pedestal.glb`
- references — reference
- validation — silhouette, clay_review

Coordenadas do plano geral (Sculta, m, Z-up,
frente = −y); se o modelo for instanciado em outro lugar, subtraia a origem do grupo.

## Partes

| ID | Elemento | Forma | Caixa x × y × z (m) | Centro (x, y) · z0 | Apoio | Qtd | Material | Chanfro/raio | Onde na imagem (px) | Notas |
|---|---|---|---|---|---|---|---|---|---|---|
| P5.1 | Corpo do pedestal | tronco de pirâmide | 15 × 12 × 13,5 | (0, 10) · 3,8 | P1.1 | 1 | sandstone | 0,08 | [591, 488, 874, 749] |  |
| P5.3 | Cornija do pedestal | caixa | 16,2 × 13,2 × 2,2 | (0, 10) · 17,3 | P5.1 | 1 | sandstone | 0,03 | [587, 421, 877, 488] |  |
| P5.5 | Laje do topo | caixa | 14,6 × 11,6 × 0,5 | (0, 10) · 19,5 | P5.3 | 1 | sandstone | lascas | — |  |

## Materiais

- `sandstone`: arenito esculpido (novo)

## Detalhes (tabela §3 do plano geral, mesmos grupos)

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

## Imperfeições (do plano geral)

| ID alvo | Tipo | Onde | Tamanho |
|---|---|---|---|
| P5.1 | arestas gastas | quinas do pedestal arredondadas pela areia | raio 5–15 cm |
