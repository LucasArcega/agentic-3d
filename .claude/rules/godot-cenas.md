---
paths:
  - "**/*.gd"
  - "**/*.tscn"
---
# Regras: cenas e scripts Godot

- Não crie `WorldEnvironment`, `DirectionalLight3D` nem chão na cena: instancie `shared/studio.tscn` ou
  `shared/outdoor_<clima>.tscn`. Clima novo = preset novo em `shared/`.
- Recursos só do Forward+ (FogVolume, VoxelGI, SDFGI, névoa volumétrica) são criados por script após checar
  `RenderingServer.get_current_rendering_method() != "gl_compatibility"`. Nunca FogVolume num `.tscn`.
- `.glb` de construção: `ArchDetail.process(no)` **antes** de `MaterialLibrary.apply(no)`; materiais por código com
  `MaterialLibrary.get_material("nome")`.
- Luzes com sombra: `shadow_bias` ~0,12, `shadow_normal_bias` ~2.
- Muitas instâncias (árvores, vegetação, hera) = `MultiMesh` com cor por instância; vegetação rasteira em blocos com
  `visibility_range_end`.
- GDScript: `lerpf`/`clampf` (não `lerp`/`clamp`) quando atribuído com `:=`.
- Cálculos lentos (GI) vão para cache em `assets/generated/` com flag de recálculo; a abertura deve ficar < ~10 s.
- Cena com câmera: aceitar `--cam=` (enquadramento fixo para prints) e, se houver cinemática, `--cine-t=`.
- Desempenho: 24 FPS travados; a web precisa manter 24 em GPU integrada. Cena pesada ganha cortes em `if WEB`
  (resolução da janela 70%, menos instâncias, sem sombras pontuais). `scaling_3d_scale` não age no Compatibility.
  Meça com `-- --tris` / `-- --bench` e `?t=..&fps=0` na web (`docs/desempenho.md`).
- Transparente (partículas, alfa) só aparece com `render_priority = 127` (o `FilmFinish` copia a tela antes e a cobre).
  `CPUParticles3D` criado por código: `restart()` depois do `add_child`.
- Cena nova: `extends SceneBase` (`shared/scene_base.gd`) e implementar só `_build()` e os ganchos (`_cine_build`,
  `_on_cine_frame`, `_tick`, `_on_key`); não sobrescrever `_ready`/`_process`/`_unhandled_input`. Flags, câmera, música,
  perfil `WEB` e cache de GI (`voxel_gi()`, `bake_requested()`) vêm da base. Projeto novo ganha `validate.json`.
- Prints, `--bench`, `--tris` e `--bake-gi`: rodar com a janela oculta (`tools/validate.py`, ou Python com
  `hidden_window()` e `gui_exe()` de lá); nunca direto pelo terminal, que abre a janela na frente do usuário.
  O `..._console.exe` é só um lançador: o filho dele ignora `SW_HIDE`. Para ocultar, chame o `..._win64.exe` direto
  (a saída de texto continua chegando pelo pipe). Evitar janela é a regra; abrir é permitido quando não houver outro jeito.
- Toda mudança visual: `python tools/validate.py <projeto>` (desktop **e** web, de perto e de longe); `--full` mede FPS.
- Detalhes: `docs/cenario-externo.md`, `docs/ambiente-e-luz.md`.
