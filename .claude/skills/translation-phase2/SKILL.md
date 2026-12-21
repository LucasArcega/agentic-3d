---
name: translation-phase2
description: Use when the user asks to continue the English translation of names (folders projetos/gerado/modelos/sessoes, material names like pedra/reboco, files like castelo.gd, flags, public GDScript API) - applies one batch of docs/en/translation-plan.md phase 2 at a time, updating every referrer in the same commit, and re-validates.
---

# Fase 2 da tradução: renomear sem quebrar

Plano e tabelas "Referenced by": `docs/en/translation-plan.md` ("Phase 2 — proposed renames"). Regra:
`.claude/rules/idioma.md`. Snapshots em `shared/presets/` nunca são renomeados.

## Um lote por vez
Lotes na ordem de menor risco:
1. `.claude/rules/*.md` (carregadas por glob, ninguém referencia);
2. `tools/gravar_video.ps1` → `record_video.ps1` e seus parâmetros;
3. `sessoes/` → `sessions/`, `LEIAME.md` → `README.md`;
4. flags de linha de comando e API pública do GDScript;
5. nomes de material (`mat("pedra")` ↔ `pedra.tres`): `.sculta`, `.tres`, `ArchDetail`, `screenshot.gd`,
   `MaterialLibrary`, docs; recompilar os `.glb`;
6. pastas `projetos/`, `gerado/`, `modelos/` e `castelo.*` (o maior: `project.godot`, `export_presets.cfg`, `.import`,
   caches de GI/AO).

## Para cada lote
1. Pedir o ok do usuário para o lote (mexe em muitos arquivos).
2. `git status` limpo antes; `git mv` para manter histórico (o `.uid` e o `.import` andam junto com o arquivo).
3. Atualizar **todos** os referenciadores da tabela; depois `grep -rn "<nome antigo>"` no repositório inteiro
   (fora de `shared/presets/` e notas de sessão antigas) deve voltar vazio.
4. Godot: import 2× (`G --headless --path . --import`); `res://` quebrado aparece como `Failed to load`.
5. Se mudou modelo, material ou caminho de cache: skill `regenerate` (`--bake`); sempre
   `python tools/validate.py <p>` nos projetos Godot afetados, e `web-check` apenas para a cena web elegível.
6. Marcar o lote como feito no plano, atualizar `CLAUDE.md`/docs que citam os nomes, e um commit por lote.

Só para pedidos explícitos dessa migração. Preserve os nomes públicos durante manutenção de skills. Revise também production e build.json e sincronize os adaptadores se necessário.
