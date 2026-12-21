---
name: sculpt-refinement
description: Refine a sculpt locally with reproducible normal displacement strokes for folds, feathers, incisions and small stone details.
---

# Refinamento localizado

Revise a forma em clay e guarde o GLB e a fonte antes de intervir. Se faltar volume primário corrija as seções primeiro. Em tools/blender_sculpt.py use strokes na raiz para a pele fundida ou dentro de uma entrada de surfaces para limitar o efeito a ela. Coordenadas locais em metros após rot e at, antes de mirror da superfície e da origem global.

```json
{"path":[[0.22,-0.6,0.15],[0.32,-0.62,0.12]],"radius":0.04,"depth":-0.009,"mirror":true}
```

Em tools/organic_surface.py refine calcula a menor distância a uma polilinha ou ponto e desloca na normal original com queda cúbica. Profundidade negativa escava. Ancore a trajetória nos vértices reais, comece com profundidade menor que um quarto do raio e evite dupla aplicação sobre o eixo. O raio deve abranger várias amostras. Se o decimador apagar o traço, redistribua a densidade local ou use baking para microdetalhes. Não compense uma falha de registro com mais profundidade.

Confira luz rasante, normais, costuras, auto-interseção e volume antes e depois em três quartos. Reimporte com `blender-interchange-qa`. Compare no mesmo enquadramento, registre variações e restaure a melhor rodada se houver regressão.
