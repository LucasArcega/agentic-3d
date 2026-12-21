# Sub-plano: `isis_colossus`

Gerado por `tools/plan_check.py --model-plans` a partir de `divine_triad_temple.plano.json` (não editar à mão).
Plano geral: `divine_triad_temple.plano.md` (materiais, aparência, ordem de construção).

Técnica `sculta` · `modelos/isis_colossus.sculta` → `modelos/isis_colossus.glb`
- depends_on — isis_body
- references — reference
- validation — silhouette, clay_review

Coordenadas do plano geral (Sculta, m, Z-up,
frente = −y); se o modelo for instanciado em outro lugar, subtraia a origem do grupo.

## Partes

| ID | Elemento | Forma | Caixa x × y × z (m) | Centro (x, y) · z0 | Apoio | Qtd | Material | Chanfro/raio | Onde na imagem (px) | Notas |
|---|---|---|---|---|---|---|---|---|---|---|
| P8.0 | Envelope do colosso de Ísis (mãos incluídas) | orgânico | 18 × 7 × 36,5 | (22,5, 6) · 3,8 | P1.1 | 1 | sandstone | orgânico | [926, 21, 1294, 742] |  |

## Materiais

- `sandstone`: arenito esculpido (novo)

## Detalhes (tabela §3 do plano geral, mesmos grupos)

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
