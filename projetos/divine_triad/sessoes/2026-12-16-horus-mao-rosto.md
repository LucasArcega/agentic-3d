# Hórus isolado — mão e rosto, 16/12/2026

Pedido de melhorar a mão erguida e o rosto, com print. Revisão própria. Parâmetros iniciais e rodadas em build/iterations/horus_mao_rosto, 001 a 005.

- Frente e perfil esquerdo em clay, IoU do braço erguido. Base torso_final 0,704 / 0,301. palma_a 0,736 / 0,485 após alinhar a palma pelo eixo do médio e pela largura dos nós dos dedos.
- palma_b 0,549 / 0,680. Mover o cotovelo mudou a orientação local do punho e afastou os dedos da referência frontal.
- palma_c 0,733 / 0,611. Recalculei as rotações das falanges e do punho com os ossos na posição final. Melhor equilíbrio nas duas vistas. Polegar ainda mais vertical que o da referência.
- mao_rosto 0,733 / 0,609. Bico mais curto com separação das mandíbulas, narinas, pálpebras e íris. F1 de cabeça e toucado frente/perfil passou de 0,565 / 0,490 em palma_c a 0,556 / 0,525. A caixa inclui ombros. Cabeça e coroa com altura relativa 1,00.

## Verificações

Godot desktop, relatórios em build/validate/divine_triad/validate.horus_statue_*/mao_rosto/. Relief 179b5620b8784061a4ae0eccdadca0ba (61 s), silhueta frontal 0,907 e esquerda 0,876. Direita caiu de 0,848 para 0,834. Laterais e costas abaixo da meta. Stone f13f360b55384c4f8aec2ec3921e2cf1 (57 s), 1080p com relevo 24.2 FPS, 1% lento 23.3, GPU 9.7 ms. Cor e SSIM pendentes em ambos.
Reimportação Blender aprovada para corpo e cabeça (120.000 e 40.000 triângulos). QA de geometria sem UV reprovado em 26 pares coplanares no centro do tronco (z 9,46–10,40), fora da mão e do rosto. Prancha em build/anatomy/mao_rosto/review.png.
