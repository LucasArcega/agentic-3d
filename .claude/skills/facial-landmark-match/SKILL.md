---
name: facial-landmark-match
description: Measure facial landmarks and proportion error across registered renders and reference images, with per-point offsets and segment lengths.
---

# Medir marcos faciais

Fixe projeção, tamanho e recorte no mesmo sistema de pixels. Não mova as imagens para melhorar a pontuação. Registre manualmente só pontos visíveis, com a origem no alto à esquerda. Um JSON por vista. Anote a origem da referência, o nome do render e qualquer incerteza. Exemplo sintético
```json
{"reference":{"view":"front","size":[480,480],"face_width":220,"points":{"L":[180,190],"R":[300,190]},"segments":[["L","R"]]},"samples":{"start":{"view":"front","size":[480,480],"points":{"L":[182,188],"R":[299,192]}}}}
```
Execute `python tools/facial_landmarks.py marcos.json --out medidas.json`. O erro é a média das distâncias euclidianas dividida pela largura facial de referência. Deslocamentos em pixels são render menos referência. Segmentos retornam comprimentos na ordem referência, render. Anote centros de pupila, cantos da boca, base das orelhas e ponta do bico, se visíveis. Para simetria compare distâncias de cada lado ao eixo mediano e alturas dos pares. Meça projeção em perfil. Não use marcos inferidos como observados.

Relate pior deslocamento, erro médio, largura adotada e sensibilidade à marcação. Combine com a avaliação de linhas de tools/canny_lines.py e a silhueta de tools/validate.py. A aprovação técnica do render é uma checagem separada.
