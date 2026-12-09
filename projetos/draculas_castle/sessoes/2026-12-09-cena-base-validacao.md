# 2026-12-09: cena base e validação em um comando

## Feito
- `shared/scene_base.gd` (`SceneBase`): câmera orbital, cinemática em tomada única (Catmull-Rom), flags
  `--cam`/`--cine-t`/`--bake-gi`/`--mute`, parâmetros de URL na web, perfil `WEB` (resolução 70%), FilmFinish,
  música (M), reinício da cinemática (C), `voxel_gi()` com cache. Cena implementa `_build()` + ganchos.
- `castelo.gd` migrado (725 → ~470 linhas) e traduzido para inglês; `teste_flange/main.gd` também (auto-órbita,
  sem FilmFinish, semente fixa nos prints).
- `tools/validate.py` + `validate.json` por projeto: import, prints desktop+web em paralelo, folha de contato,
  erros, `--full` (FPS e triângulos contra orçamento), `--bake`, `--export`.

## Aprendizados
- A primeira rodada logo após um import já travou os dois Godot (timeout); não repetiu. Timeout de 120 s + 1 nova tentativa.
- O erro `Texture ... leaked` ao fechar no Compatibility já existia antes; fica em `ignore_errors`.
- Comparação antes/depois: quadros iguais; diferença só no balanço de câmera (depende do relógio).

## Pendências
- Fase 2 da tradução (API pública, materiais, pastas): ver `docs/en/translation-plan.md` quando a sessão paralela terminar.
