---
name: anatomy-match
description: Compare a face, body, character or statue with observed views and anatomical landmarks. Diagnose proportions and volume before carving or texturing.
---

# Anatomia por vista

Leia `docs/anatomia.md` e a regra 7 de `.claude/rules/staged-match.md`. Fixe a câmera, o cânone e os marcos visíveis. Distinga foto observada, estimativa e vista inferida. Para uma figura composta passe todos os GLBs na posição final.

```
python tools/anatomy.py <body.glb> <head.glb> --out build/anatomy/<item> --spec <views.json>
```

Sem referências omita `--spec`. Abra `review.png` (frente, perfis, três quartos e costas) e leia `review.json`. Formato das anotações em `docs/workflows.md`. A prancha ortográfica serve para inspecionar volumes. Só compare medidas em recortes registrados, na mesma projeção. Sem marcos correspondentes não alegue precisão numérica.

- Rosto — distância orbital, largura e ângulo da mandíbula, queixo, projeção nasal e profundidade da órbita em perfil. Confirme transição testa–têmpora em três quartos.
- Corpo — comprimentos e eixos articulares, massas, espaços negativos, contato de mãos e pés, compressão e interpenetração da roupa. Confira `tools/figure_rows.py` e a razão alvo de 0,9 a 1,1 nas medições da etapa 1.
- Escultura — leia quebras de curvatura nas normais, volumes no clay e transições sob luz rasante. Silhueta aceitável sozinha não encerra a análise.

Relate o pior desvio por vista com evidência, altere uma causa por vez quando autorizado a editar e compare de novo nas outras vistas. Aplique os portões e a regra de platô de `item-match`.
