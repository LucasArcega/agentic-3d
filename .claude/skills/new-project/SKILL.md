---
name: new-project
description: Use when starting a new theme or scene in this repository (a new projetos/<name>/), or when an existing project is missing its standard pieces (LEIAME.md, sessoes/, validate.json, SceneBase) - scaffolds folders, the scene extending SceneBase, the environment preset, validate.json, LEIAME.md and the first session note.
---

# Projeto novo

Organização em `CLAUDE.md` ("Organização: projetos + peças compartilhadas"); cena de referência
`projetos/draculas_castle/` (externa) e `projetos/teste_flange/` (objeto no estúdio).

## Passos
1. Nome: minúsculas, sem espaço nem apóstrofo (`draculas_castle` = "Dracula's Castle").
   Pastas: `projetos/<nome>/{modelos,gerado,sessoes}`.
2. Cena `<cena>.tscn` com um `Node3D` raiz e o script `<cena>.gd`, e uma instância do preset de ambiente:
   `shared/studio.tscn` (objetos) ou `shared/outdoor_<clima>.tscn` (externas). Nada de `WorldEnvironment`,
   `DirectionalLight3D` nem chão na cena; clima que não existe = skill `new-climate-preset`.
3. Script em inglês, `extends SceneBase`, só `_build()` e os ganchos (`_cine_build`, `_on_cine_frame`, `_tick`,
   `_on_key`). Em `_build`: `focus`, `dist`, `pitch`, `yaw`, `dist_limits`; `film_finish = false` para peças no
   estúdio; `web_resolution`; semente fixa quando houver `--shot` nos argumentos (prints iguais entre rodadas).
   Modelos: `ArchDetail.process(no)` e depois `MaterialLibrary.apply(no)`.
4. `validate.json`: copiar o do projeto parecido; um enquadramento de perto e um de longe (`--cam=` ou `--cine-t=`),
   `budget.fps_min: 23`, `ignore_errors: ["leaked"]`.
5. `LEIAME.md` no formato de `projetos/draculas_castle/LEIAME.md`: o que é, Arquivos, o que usa de `shared/`,
   Regenerar (comandos exatos), Controles, Estado.
6. `sessoes/AAAA-MM-DD-inicio.md` com o modelo da skill `session-wrapup`.
7. Se for a cena padrão (web): `run/main_scene` em `project.godot`; senão citar no `CLAUDE.md` ("Projetos hoje").
8. Modelo: skill `sculta-part`; depois `regenerate` e `validate`.
