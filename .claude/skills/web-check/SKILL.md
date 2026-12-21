---
name: web-check
description: Use before delivering anything to the web build, or when the web version misbehaves - exports the Web build, serves it on localhost:8060, reloads with a cache-busting ?v=N, reads the browser console and measures window.godotFps with the browser pane visible.
---

# Conferir a web de verdade

Referência: `docs/validacao-e-exportacao.md` (seção "Web") e `docs/desempenho.md` (seção "Medir").
O print do `validate.py` em Compatibility não pega erros de carregamento, de cache nem o FPS do navegador.

## Passos
1. Confira nível < 4 e igualdade de scene com run/main_scene. Se divergir, pare sem trocar a cena global. Exporte com `python tools/validate.py <p> --export --shots=<um>`. Prossiga somente com exit 0, run_id novo, ok, projeto e cena corretos e os quatro arquivos em artifacts.web no result.json atual. Sem templates ou com saída antiga, pare antes de servir.
   Conferir o tamanho do `.pck` no `report.md` (salto grande = algo entrou sem querer: revisar
   `exclude_filter` em `export_presets.cfg`). Editar esse arquivo sem BOM (nunca `Set-Content -Encoding utf8`).
2. Servir: `preview_start` com `{name: "agentic-3d-web"}` (`.claude/launch.json`, porta 8060).
3. Abrir `http://localhost:8060/?v=<N>` com N novo a cada exportação (o navegador guarda o `.pck`).
4. Console: `read_console_messages` com `onlyErrors`. Ignorar o `leaked` da saída; qualquer outro erro é bug.
5. FPS: o painel do navegador precisa estar **visível** (em segundo plano o navegador desacelera). Esperar ~20 s
   (shaders compilam), então `javascript_tool`: `window.godotFps` e `window.godotPerf`. Para medir sem limite:
   `?v=N&t=<seg>&fps=0` (`t` congela a cinemática; `no=` desliga recursos, como na skill `debug-render`).
   Com vsync de 60 Hz o FPS cai em degraus (60/30/20/15).
6. Critério: 24+ FPS na GPU integrada. Abaixo disso: agente `performance-meter` (Sonnet, propõe cortes) ou perfil `WEB`
   (`docs/desempenho.md`).
7. Print de prova: `computer` → `screenshot`.
