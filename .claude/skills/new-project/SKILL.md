---
name: new-project
description: Scaffold an Agentic 3D project with a scene, build manifest, renderer profile and project notes.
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
4. `validate.json`: escolha o perfil abaixo e defina a cena deste projeto; um enquadramento de perto e um de longe (`--cam=` ou `--cine-t=`),
   `budget.fps_min: 23`, `ignore_errors: ["leaked"]`.
5. `LEIAME.md` no formato de `projetos/draculas_castle/LEIAME.md`: o que é, Arquivos, o que usa de `shared/`,
   Regenerar (comandos exatos), Controles, Estado.
6. `sessoes/AAAA-MM-DD-inicio.md` com o modelo da skill `session-wrapup`.
7. Se for a cena padrão (web): `run/main_scene` em `project.godot`; senão citar no `CLAUDE.md` ("Projetos hoje").
8. Selecione a técnica por `blender-director`, crie build.json e confira com `asset-build` e `validate`.

## Modelos de configuração

- Objeto de estúdio ou externa desktop + web — parta de `projetos/teste_flange/validate.json`. Ajuste orçamento e câmera. Use o preset conforme o ambiente.
- Externa fotográfica nível 4 — `projetos/draculas_castle/validate.json`, só desktop. Retire opções de câmera ou bake exclusivas do castelo.
- Reconstrução por imagem — `projetos/divine_triad/validate.json` e regiões próprias. Para prancha use `validate.horus_statue.json` e fotos da peça.
- Impressão — use `projetos/print_parts/build.json` com `print-part`, omita cena e validação Godot desde o início.

Em todos os casos substitua caminhos, alvos e nomes antes de executar. Não mude a cena padrão por conveniência.
