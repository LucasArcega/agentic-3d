# Hórus isolado — 16/12/2026

Snapshot anterior em shared/presets/horus_before_torso_20261216. Revisão própria da cena de prancha em clay com entalhes. Câmera e métricas fixas, sem mudar o templo.

- horus_atual → torso_a — curvas do reto abdominal, oblíquos e peitorais no MPFB. F1 frontal do torso 0,342 → 0,36, IoU 0,94 estável. Abdômen menos quadrado, mas as asas do pingente entram no novo peitoral. ΔE geral da estátua 13,9 → 13,8, SSIM 0,30.
- torso_b — braçadeiras largas e torso suavizado. F1 do torso caiu de 0,363 para 0,29. IoU do braço erguido 0,68 → 0,70 e do outro 0,75 → 0,76. SSIM geral 0,31. Recuperar curvas de torso_a e manter ajustes dos braços.
- torso_c — recuperação do abdômen de A, braços de B, ankh e asas conformados ao peito. F1 do torso 0,288 → 0,365, IoU frontal 0,906, SSIM 0,305. O chanfro comprimido do ankh acusou sobreposição no QA. Benchmark sem --relief 22,6 FPS.

- torso_final — removido o chanfro do ankh, após o limite reduzir sua largura a 0,0006 m. QA das 17 peças passou com avisos de vértices coincidentes. GLBs reimportados com material, corpo 120.000 tris e relevo 1.199.996 tris sem UV (projeção triplanar). Exportação intermediária em build/horus_stage, cabeçalho e tamanho verificados antes da troca.

## Medições e pendências

Pedido de melhorar o Hórus usando as skills atualizadas. Builds de assets 1797446359.4337888 e 1797446633.3707995 concluídos. Arquivos em build/validate/divine_triad/<config>/torso_final/ (report.md e result.json).

- validate.horus_statue_relief, 17cffff62d31439f804e80e700b23585, 58 s, cinco vistas desktop. F1 das linhas do tronco frontal em clay 0,342 → 0,465. IoU frontal 0,905 → 0,906. Ainda abaixo das metas de similaridade (SSIM 0,305), cor (ΔE 14) e silhuetas esquerda/costas/direita (0,845/0,886/0,848).
- validate.horus_statue_stone, 345c1a20d273461d9ab188e5498ca3d0, 36 s. F1 do tronco 0,531 com material. Falhou em cor, SSIM e desempenho. Desktop 1080p com --relief 7,9 FPS (1% lento 1,9), GPU 10,9 ms, meta 23. Web não avaliada.
- Revisão própria em build/anatomy/horus_tronco/review.png. Ajustar mão erguida e perfil do antebraço, rever cor e custo do relevo. Sem votação independente.
