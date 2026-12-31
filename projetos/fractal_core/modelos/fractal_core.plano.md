# Fractal Core: plano

Nível 4, só desktop, modo `match`. Peça-herói: o núcleo (`core.glb`). Medidas em px da capa (2000 × 2000).

## Câmera e régua
1 unidade = 100 px no plano z = 0; origem no ponto de luz (1005, 975). Câmera em (−0,05; −0,25; 27,475), fov 40.
Cada ponto é `(px, profundidade)` lançado no raio do próprio pixel (`world()` no gerador): a posição no quadro não
depende da profundidade escolhida. Por isso não há `.plano.json` de caixas nem portão de `plan_blockout.py`: os
contornos já são os da capa, e a conferência é o shot `reference` sobreposto.

## Camadas (frente → fundo)
| Camada | z | Peças | Material (etapa 4) |
|---|---|---|---|
| Letreiro | +5,4 / +4,4 | título, subtítulo | aço escovado, bisel |
| Lâminas em espiral | +1 a +5 | 15, quebram a simetria | vidro fosco cinza, borda clara |
| Mantos | −1 a +3 | capuz, drapeado, seixos | pele fibrosa azulada, avesso preto |
| Núcleo | +2 a −11 | 2 asas, 2 cúpulas, cavidade do olho de baixo, 2 olhos, 2 chifres, bojo | fibra radial, bojo escuro |
| Esferas | +1 a −11 | 22 fileiras × 30, em fluxo para o centro | pérola escura |
| Placas de vidro | +1 a −8 | 18 espelhadas | vidro azulado, aresta clara, riscos |

Profundidade e costas são interpretação: a capa só mostra a frente. O centro virou um túnel porque as esferas da capa
diminuem e se fecham nele.

## Ordem
1. Núcleo em argila (aprovação do usuário) → 2. material do núcleo → 3. vidro e véus → 4. luz e névoa → 5. FPS.
