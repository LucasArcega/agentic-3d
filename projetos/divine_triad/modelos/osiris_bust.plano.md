# Sub-plano: `osiris_bust`

Gerado por `tools/plan_check.py --model-plans` a partir de `divine_triad_temple.plano.json` (não editar à mão).
Plano geral: `divine_triad_temple.plano.md` (materiais, aparência, ordem de construção).

Técnica `sculta` · `modelos/osiris_bust.sculta` → `modelos/osiris_bust.glb`
- depends_on — osiris_body, osiris_head
- references — reference
- validation — silhouette, clay_review

Coordenadas do plano geral (Sculta, m, Z-up,
frente = −y); se o modelo for instanciado em outro lugar, subtraia a origem do grupo.

## Partes

| ID | Elemento | Forma | Caixa x × y × z (m) | Centro (x, y) · z0 | Apoio | Qtd | Material | Chanfro/raio | Onde na imagem (px) | Notas |
|---|---|---|---|---|---|---|---|---|---|---|
| P6.1 | Tronco de Osíris | orgânico | 12 × 6 × 10,8 | (0, 10) · 20 | P5.5 | 1 | sandstone | orgânico | [605, 276, 851, 421] |  |
| P6.4 | Cabeça de Osíris | orgânico | 3,6 × 4 × 3,4 | (0, 10) · 30,8 | P6.1 | 1 | sandstone | orgânico | [676, 134, 785, 243] |  |
| P6.8 | Coroa branca da atef | caixa | 4,4 × 4 × 5,7 | (0, 10) · 34,2 | P6.4 | 1 | sandstone | 0,04 | [682, 7, 781, 134] |  |
| P6.9 | Plumas da atef (par) | caixa | 10,5 × 1,2 × 6,5 | (0, 10) · 34,2 | P6.4 | 1 | sandstone | 0,04 | [626, 28, 831, 177] |  |

## Materiais

- `sandstone`: arenito esculpido (novo)

## Detalhes (tabela §3 do plano geral, mesmos grupos)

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

## Imperfeições (do plano geral)

| ID alvo | Tipo | Onde | Tamanho |
|---|---|---|---|
| P6.4 | erosão leve | ponta do nariz e lábios de Osíris levemente gastos | 1–3 cm |
| P6.8 | rachadura vertical | eixo da coroa branca de Osíris | 1 cm de abertura, ~3 m |
| P6.4 | manchas de escorrimento | bochechas e testa de Osíris | −15% de valor, manchas de 0,2–0,8 m |
