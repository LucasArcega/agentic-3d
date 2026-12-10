---
name: snapshot
description: Use before a large visual change (new style, climate, roof or top redesign, material overhaul, big model rework) to freeze the current state in shared/presets/<name>/ so it can be restored - restriction 8 of CLAUDE.md.
---

# Congelar o estado antes de mudar muito

Exemplos: `shared/presets/estilizado/`, `anoitecer_roxo/`, `topo_bran/`.

## Passos
1. Nome curto do estado **atual** (não do que vem): `shared/presets/<nome>/` (snapshots antigos ficam em pt-BR; novos
   podem ter nome em inglês).
2. Copiar só o que a mudança vai tocar:
   - código (`.gd`, `.gdshader`, `.sculta`) com extensão `.txt` (`castelo.gd.txt`), para o Godot não compilar nem
     registrar `class_name` duplicado;
   - recursos (`.tres`, `.tscn`) com o nome original; se referenciarem outros arquivos que também vão mudar, copie-os
     e aponte os caminhos para `res://shared/presets/<nome>/...`.
3. `LEIAME.md` do snapshot: data absoluta, o que é, prints de referência (caminho em `build/validate/` ou copiar um
   PNG pequeno), e como restaurar (renomear `.txt` e recolocar nos caminhos originais).
4. Conferir que `shared/presets/*` está no `exclude_filter` de `export_presets.cfg` (já está) e que nada da cena
   aponta para o snapshot.
5. Snapshots são congelados: não traduzir nem refatorar (regra `.claude/rules/idioma.md`).
6. Citar o snapshot na nota de sessão ("Snapshot antes: ...").
