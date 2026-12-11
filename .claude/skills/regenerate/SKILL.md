---
name: regenerate
description: Use when a .sculta model, the terrain, the trail or a generated texture changed - runs the regeneration chain in the right order (sculta eval, Godot --import, terrain/trail, GI and AO bake, validate, web export) so nothing renders from stale data.
---

# Regenerar o que depende do que mudou

Restrição 6 do `CLAUDE.md`: tudo regenerável por comando. O erro que já aconteceu foi de **ordem** (o rebake saiu
com o modelo antigo porque faltou `--import`), então siga a cadeia de cima para baixo, começando no primeiro item que
mudou. Comandos do projeto: seção "Regenerar" de `projetos/<p>/LEIAME.md`.

`G` = `"$LOCALAPPDATA/Microsoft/WinGet/Packages/GodotEngine.GodotEngine_Microsoft.Winget.Source_8wekyb3d8bbwe/Godot_v4.7.2-stable_win64_console.exe"`

## Cadeia
Com 3+ passos a rodar, delegue os passos 1–6 a um agente `general-purpose` com `model: "haiku"`: passe a lista exata
de comandos (já com argumentos do LEIAME) e peça de volta só: comando, tempo, `ERR`/erros e arquivos gerados. Ele para
no primeiro erro; `ERR` de Sculta volta para a sessão (bisseção ou agente `sculta-modeler`). Os passos 7–8 (ler
prints, decidir) ficam na sessão.

1. **Modelo `.sculta`** →
   `npx -y sculta-3d eval --scene --out projetos/<p>/modelos/<m>.glb projetos/<p>/modelos/<m>.sculta`.
   Parar em qualquer `ERR` ou `non-manifold` (bisseção: `docs/sculta.md`).
2. **Relevo** → `python tools/gen_terrain.py --out projetos/<p>/gerado [--seed N]`. Mudou o relevo, refaça a trilha.
3. **Trilha** → `python tools/gen_path.py --dir projetos/<p>/gerado --from=x,z --to=x,z [--avoid=...]` com os
   argumentos do LEIAME (valores negativos só na forma `--opt=valor`).
4. **Texturas geradas** → `python tools/gen_pine_frond.py` / `python tools/gen_ground_cover.py` (com `--seed`).
4b. **Painéis de relevo** (`modelos/<painel>.relief.json` ou a referência mudou) →
   `python tools/relief_panel.py projetos/<p>/modelos/<painel>.relief.json` → `gerado/<painel>_relief.glb`.
5. **Import** (sempre que 1–4b rodou ou entrou asset novo) → `G --headless --path . --import`, **duas vezes**.
6. **GI e oclusão** (modelo ou relevo mudou) → `python tools/validate.py <p> --bake --skip-import`. Recalcula VoxelGI e
   `AOVolume` (`gerado/*_gi.res`, `gerado/*_ao.res`) com a janela oculta. Nunca `-- --bake-gi` pelo terminal.
7. **Validar** → skill `validate` (o passo 6 já tira os prints; acrescente `--full` se a mudança pesa).
8. **Web** → `python tools/validate.py <p> --skip-import --export --shots=<um>` ou
   `G --headless --path . --export-release "Web" build/web/index.html` (headless, sem janela).

## Depois
- Listar na nota de sessão (skill `session-wrapup`) o que foi regenerado e com que argumentos.
- Ferramenta ou argumento novo: atualizar "Regenerar" no LEIAME e a tabela de ferramentas de `docs/pipeline.md`.
- Vídeo (`tools/gravar_video.ps1`) não faz parte da cadeia: abre janela por ~9 min; só a pedido do usuário, avisando.
