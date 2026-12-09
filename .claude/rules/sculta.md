---
paths:
  - "projetos/**/*.sculta"
---
# Regras: modelos Sculta

- Nomeie cada parte pelo material da biblioteca: `pedra`, `reboco`, `cantaria`, `telha`, `rocha`, `madeira`, `metal`, `janela`,
  `janela_escura`; emissivo simples = `luz` com `emissive` ≤ 1 por canal.
- `at=` é o **centro**; `z0=` apoia a base (e sobrescreve o z do `at`).
- Nunca deixe peças só encostando (face, aresta ou vértice) nem faces coplanares: sobreponha alguns cm.
  Em erro "non-manifold", faça a bisseção acumulando uma linha por vez.
- Compreensão de lista só com `range()`. Coordenadas longas: gere por script e cole.
- Torre quadrada → pirâmide de 4 águas; redonda → cone; ambos com beiral curvo (`loft` 4 seções). Nunca cone sobre torre quadrada.
- Janelas: corte de 2,4 m de profundidade, vidro recuado ~0,9 m. Base em talude abaixo do peitoril mais baixo.
- Depois de mudar o modelo: `npx -y sculta-3d eval --scene --out <m>.glb <m>.sculta` sem `ERR`, recalcular GI
  (`-- --bake-gi`) e validar por print. Antes de mudança grande, copie o `.sculta` para um backup.
- Telhado maciço com oitão aberto: o `cut` precisa ir até atrás da parede do oitão.
- Após recompilar o `.glb`: `--import` antes de prints e `--bake-gi` (senão usa a importação antiga).
- Janelas: lista única gerada por script → cortes, vidros, molduras (arco + ombreiras em `cantaria`), peitoris,
  venezianas (`madeira`) e grades (`metal`). Escorridos/oclusão saem sozinhos (ArchDetail + AOVolume): recalcule com
  `--bake-gi` depois de mudar a geometria.
- Receitas completas: `docs/sculta.md` (inclui o topo estilo Bran).
