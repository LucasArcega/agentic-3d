# Hórus — estudo do rosto em 16/12/2026

Pedido de aproximar o rosto ao máximo das referências. Revisão própria com câmera ortográfica e recortes de 480 px a 160 px/m. A caixa exclui a maior parte do toucado e da barba. O F1 de linhas com tolerância de 3 px é medido sem deslocar o render. Os perfis têm alturas diferentes e o bico frontal está encurtado na referência. Não interpretar como porcentagem de semelhança.

- base (36f4e929c6824c128f025bb8d70a40c1) frente / left / right 0,369 / 0,378 / 0,214, média 0,320. Fonte inicial em build/iterations/horus_face_detail/iteration_001.
- face_a (059a666eb68a44d78baaffa54703ac96) 0,338 / 0,384 / 0,253, média 0,325. Órbitas, bochechas, hélice da orelha e projeção do bico. Linha da boca interrompida e quase tangente ao polegar na vista left.
- face_b (e2d7fcb87f24466b96b9835f16eb624c) 0,387 / 0,358 / 0,276, média 0,340. Pupilas, curva inferior da órbita, sulcos malares. O perfil perdeu o gancho e a borda inferior gerou um segundo traço.
- face_c (15c5b00488dc47ac852e853947dd462e) 0,380 / 0,270 / 0,279, média 0,310. Gancho melhor de perfil, mas órbita e bochecha divergiram. Restauração simulada e aplicada só ao sculpt.json para retomar B.
- face_d (93647a9f26fd47b5beacbd9595d2e3dc) 0,373 / 0,377 / 0,239, média 0,329. Perfil esquerdo recuperado, orelha deslocada no direito. Retomar a implantação de B.
- face_e (5add1569ac5c432798cf9f6d77be8b4e) 0,383 / 0,362 / 0,274. Contorno malar e ponta do bico. Média 0,3399 contra 0,3404 de B. Três tentativas sem superar B. Após simulação restaurei a fonte de B (003), verifiquei o JSON e reinstalei a malha regenerada.

## Resultado e limites

Desktop em pedra com relevo a 1080p em face_b, 24.2 FPS (1% lento 23.2, GPU 9.6 ms). Sem alteração de cena, mão, coroa, barba ou material. A meta de 0,50 dos contornos continua pendente. Frente com bico ainda baixo e duas linhas na união da mandíbula. Perfis com diferenças na pálpebra, na orelha e na transição para o pescoço. Para avançar, usar uma malha de controle por seções para o bico e curvas independentes para as pálpebras. Comparações em build/validate/divine_triad/validate.horus_face/face_b/<vista>_face/face_pair.png. O resultado OK do Godot cobre execução e orçamento, não a semelhança facial.

Confirmação rosto_final (053c52bc6cb146c0bb6c6af4c1c99cf8, 31 s) com pontuações idênticas a B. Retrato em rosto_final/portrait_desktop.png. QA da cabeça com material triplanar, sem teste UV, passou com aviso de três pares internos e altura acima da origem. Reimportação limpa com 40.000 triângulos.
