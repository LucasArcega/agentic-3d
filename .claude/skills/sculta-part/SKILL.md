---
name: sculta-part
description: Create or repair parametric Sculta geometry, architecture and mechanical parts. Route anatomical work through blender-director.
---

# Peça no Sculta

Conhecimento em `docs/sculta.md` (linguagem, armadilhas, receitas de arquitetura, topo Bran, nomes de materiais).
Leia a seção que importa antes de escrever; esta skill só fixa as convenções e o ciclo.

## Convenções
- Z-up no Sculta; no Godot `(x, y, z)` → `(x, z, -y)`. Frente da construção = Sculta `-y`.
- `at=` é o **centro**; `z0=` apoia a base (e sobrescreve o z do `at`).
- Material pelo tipo de superfície: `mat("pedra")`, `reboco`, `cantaria`, `telha`, `rocha`, `madeira`, `metal`,
  `janela`, `janela_escura`. Nome sem `.tres` em `shared/materials/` fica com a cor do Sculta (ex.: `luz`).
  Material novo: skill `add-material`.
- Nunca deixe peças só **encostando** (face, aresta, vértice) nem faces coplanares: sobreponha alguns cm.
- Listas longas de coordenadas: gere com Python e cole, comentando no `.sculta` que foi gerado.
- Nome de parte vira nome de nó no `.glb`; `ArchDetail` reconhece alguns (ver `shared/arch_detail.gd`).

## Ciclo
1. Antes de uma mudança grande: skill `snapshot`.
2. Editar e compilar: `npx -y sculta-3d eval --scene --out <m>.glb <m>.sculta` (ou a ferramenta MCP `sculta eval`).
3. `ERR`/`non-manifold ... (auto-rolled back)`: a linha apontada é o início da parte, não a operação. Bisseção:
   copiar a parte para um arquivo temporário no scratchpad, acumulando uma linha por vez com o `mat(...)`, até falhar.
4. Mais de ~3 voltas de compilar/corrigir: delegar ao agente `sculta-modeler` (Sonnet por padrão; passe
   `model: "opus"` para peça orgânica: estátua, rosto, mãos, animal) (devolve o `.sculta` compilando e um
   resumo), para não encher o contexto principal.
5. Sem `ERR`: skill `regenerate` a partir do passo 5 (import 2×, GI/AO, validar).
6. Armadilha nova: tabela "Armadilhas" de `docs/sculta.md` (+ `docs/en/sculta.md`).

Para encaixes funcionais use `print-part`. Para anatomia, superfícies vestidas ou fusão suave consulte `blender-director`. Se houver um gerador, edite essa fonte e valide o resultado por `asset-build`.
