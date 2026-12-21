---
name: snapshot
description: Freeze editable sources and dependencies before a major visual change or recover a verified snapshot.
---

# Congelar o estado antes de mudar muito

Exemplos: `shared/presets/estilizado/`, `anoitecer_roxo/`, `topo_bran/`.

## Passos

Para snapshots novos, use `python tools/iterations.py snapshot <nome> --preview <png> --files <fontes e dependências>` antes de editar. Inclua geradores, configurações e recursos mutáveis referenciados. Preserve as licenças e não copie assets externos de redistribuição restrita. O arquivo .gdignore isola o conteúdo do Godot. Confira parameters.json, preview.png e a exclusão de shared/presets/* em export_presets.cfg.

Complete o LEIAME com o escopo, a cadeia de regeneração e os arquivos externos necessários. Simule com `python tools/iterations.py restore-snapshot <nome>`. Para restaurar de fato acrescente --apply após conferir a lista. O comando guarda o estado anterior e verifica os hashes. Regenere e valide com a mesma câmera. Não altere snapshots antigos, que seguem a receita .txt do próprio LEIAME. Cite o snapshot na sessão.
