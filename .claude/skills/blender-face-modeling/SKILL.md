---
name: blender-face-modeling
description: Model or rebuild a face, socket, eyelid, orbit or animal portrait with editable layered geometry in Blender.
---

# Modelar o rosto por componentes

Use `blender-director` e `anatomy-match` para localizar o gerador e distinguir as vistas observadas. Preserve a base de origem, o material e o pivô. Para retrato humano com topologia pronta use tools/blender_face.py. Para cabeça híbrida use tools/blender_sculpt.py e uma fonte .sculpt.json. Salve a versão inicial com tools/iterations.py e mantenha câmeras fixas.

1. Registre a largura da face, centros das órbitas, mandíbula e ponto extremo do perfil com a skill `facial-landmark-match`. Mantenha a abóbada craniana de boa proporção. Separe mandíbula e focinho quando a linha da boca precisar de controle independente.
2. Use a skill `blender-organic-loft` nas superfícies de controle. Em cada olho defina o centro C e o raio R. Para um ponto da pálpebra no plano do olho, use profundidade frontal sqrt(R² − u² − v²) a partir de C. Modele os arcos de cima e de baixo separadamente, com cantos comuns e sobreposição real no globo. Confira pupila, íris e dobra em três quartos e nos dois perfis. Espelhe apenas partes simétricas.
3. Refaça volume malar e encaixe das orelhas. Use a skill `sculpt-refinement` para sulcos locais. Separe testes de forma em clay e de pedra. Execute Blender 4.5 com `-b --factory-startup --disable-autoexec --python-exit-code 1 --python tools/blender_sculpt.py -- caminho.sculpt.json`. Confira proporções, QA da malha, reimportação e prints do destino. Compare com a mesma referência por fase. Guarde o melhor estado e anote regressões. Uma malha de estátua em partes não é automaticamente adequada para rig ou impressão.
