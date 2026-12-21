---
name: debug-render
description: Use when something does not show up or looks wrong on screen in Godot - an object, particles, smoke, fog, light, texture or material missing, black, flickering, washed out, or different between desktop and web. Walks the checklist of causes already seen in this project before guessing.
---

# "Não aparece" / "aparece errado"

A tabela completa é "Solução de problemas" em `docs/validacao-e-exportacao.md`. Percorra nesta ordem (do mais
frequente ao mais raro) e confirme cada hipótese com um print (`python tools/validate.py <p> --shots=<um>`), nunca
abrindo o Godot com janela.

## 1. Está mesmo na cena?
- `.glb`/textura nova sem `--import` (ou import só 1×): o print sai com o antigo. Import 2× e repita.
- Criado por código sem `add_child`, ou `CPUParticles3D` sem `restart()` depois do `add_child`.
- Só desktop (FogVolume, VoxelGI, SDFGI, névoa volumétrica, TAA): na web não existe por desenho. Num `.tscn` quebra a
  web (`shader type fog not supported`): criar por script com checagem de renderizador.
- Perfil `WEB` cortou (instâncias, sombras pontuais): procurar `if WEB` no script da cena.

## 2. Existe mas não se vê
- Transparente (partículas, fumaça, vidro alfa): o `FilmFinish` cobre a passada transparente → `render_priority = 127`
  (o FilmFinish usa 126). Alpha hash vira opaco na web.
- Escuro demais: textura escura (hera) precisa de cor por instância mais clara (desktop 2,6×, web 1×).
- Fora do alcance: `visibility_range_end`, câmera dentro de um objeto (quadro preto), `cull_mask`.

## 3. Aparece errado
- Moiré/anéis nas paredes: `shadow_bias` 0,12 / `shadow_normal_bias` 2.
- Cintilando de longe: sem mipmaps → `[importer_defaults]` e reimportar.
- Laranja/lavado contra o sol: `fog_sun_scatter` e anisotropia volumétrica altos.
- "Vira dia": faixa de exposição automática larga.
- Linhas coloridas na borda: aberração amostrando fora da tela.
- Desktop × web divergentes além do esperado: comparar na folha de contato; isolar com `--args="--no=<chave>"`
  (chaves em `docs/desempenho.md`).

## 4. Isolar
- `python tools/validate.py <p> --shots=<um> --tag=antes` e `--tag=depois` para comparar mudanças.
- `--args="--no=film,volfog,..."` desliga recursos um a um até o defeito sumir.
- Causa nova: acrescentar à tabela de `docs/validacao-e-exportacao.md` (skill `session-wrapup`).

## Testes controlados

Repita o mesmo shot com --tag=antes e --tag=depois. Mude uma variável por vez. Objeto ausente → confira AABB, imports e câmera em clay. Preto ou lavado → compare black_pct e clip_pct sob o mesmo preset. Textura invisível → compare clay e material e confira UV e nome da superfície. Divergência web → só em perfil elegível, reproduza com --only=web e depois `web-check`. Aceite a hipótese se o sintoma reaparecer ao reverter a variável.
