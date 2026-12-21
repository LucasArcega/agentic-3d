---
name: blender-organic-loft
description: Build controlled organic solids from cross sections or swept curves for beaks, horns, eyelids and anatomical rims in Blender.
---

# Seções e curvas orgânicas

No .sculpt.json de tools/blender_sculpt.py, sob surfaces, cada objeto recebe name, kind, rows e opcionalmente sides (padrão 24), steps (4), rot em graus XYZ, at em metros e mirror em X. A origem global é somada por último. tools/organic_surface.py gera anéis de quads e tampas, com interpolação cúbica de Bézier pelos nós. Não deixe seções coincidentes.

- loft usa [x,y,z,raio_x,altura_acima,altura_abaixo] com Y estritamente decrescente. Z marca a largura máxima. Use rot para orientar os eixos. Para um bico, enterre a raiz, construa dorsais e mandíbula separadas, termine com seção pequena positiva e confira a abertura em perfil.
- sweep usa [x,y,z,raio]. A seção circular acompanha a tangente. Evite reversões bruscas, curvas mais apertadas que o raio e pontas soltas. Exemplo de arco local
```json
{"name":"rim","kind":"sweep","rows":[[0,0,0,0.02],[0.15,-0.06,0.1,0.035],[0.3,0,0,0.02]],"sides":12}
```
Para testar sem Blender passe o dicionário a rings. Inspecione vértices, incidência de arestas e orientação das faces. Gere o GLB pelo gerador do projeto e valide a silhueta, os cantos e o contato da base com `blender-asset-qa`. Confira a malha após a redução do orçamento, especialmente nas seções terminais.
