# ORIGEM

- **O quê:** Human Base Meshes Bundle v1.4.1 (Blender Studio e colaboradores), um `.blend` com 382 malhas: corpo
  masculino e feminino realista e estilizado (~10–12k faces, 1,69 m), corpos de primitivas por massa (peito, barriga,
  braço, coxa...), cabeça para escultura e para animação, **cabeça e crânio planares** (planos do rosto, bom para
  pedra), mãos, pés, olhos, mandíbula, crânio e esqueleto realistas.
- **Fonte:** https://www.blender.org/download/demo-files/ (Asset Bundles)
- **Arquivo:** https://download.blender.org/demo/asset-bundles/human-base-meshes/human-base-meshes-bundle-v1.4.1.zip
  (50,6 MB, sem conta). Baixado em 2026-12-13, extraído aqui e o `.zip` apagado.
- **Licença:** CC0 (pode ir para o git; fica em `assets/external/` só pelo tamanho).
- **Refazer:** manter o `.gdignore` desta pasta (sem ele o `--import` do Godot tenta abrir o `.blend` e trava); baixar o `.zip` acima e extrair nesta pasta (`human-base-meshes-bundle-v1.4.1/human_base_meshes_bundle.blend`).
- **Uso:** `bpy.ops.wm.append` do objeto (ex.: `GEO-body_male_realistic`, `Head - Planar`, `GEO-head_sculpting_realistic`, `Hand  - Realistic` (dois espaços)) num Blender sem janela;
  abrir com `--factory-startup --disable-autoexec`. Ver `docs/anatomia.md`.
