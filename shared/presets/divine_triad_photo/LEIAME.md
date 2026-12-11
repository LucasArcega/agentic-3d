# Snapshot: divine_triad em modo "photo" (2026-12-11)

Estado do `divine_triad` antes de passar ao modo `match` (cor e posição calibradas para igualar a referência
dourada). Corresponde à final28 da nota `projetos/divine_triad/sessoes/2026-12-10-portao-nivel-4.md`: 7/10 no
portão com 3 revisores Opus; pedra pálida e pouco saturada (fotorrealismo). Print: `print_reference.png`.

Métricas de match neste estado: silhueta Hórus 0,64, Osíris 0,79, Ísis 0,45; ΔE pedra 29,1, pedestal 27,9,
areia 17,1, pavimento 23,1, céu 6,6; SSIM 0,34.

## Restaurar
- `sandstone.tres`, `sandstone_fine.tres`, `paving.tres`, `sand.tres`, `rock_desert.tres` → `shared/materials/`.
- `triplanar_relevo.gdshader.txt` → `shared/materials/triplanar_relevo.gdshader`.
- `temple.gd.txt` → `projetos/divine_triad/temple.gd`.
- `env_desert_noon.tres`, `camera_desert.tres` → `shared/`; `outdoor_desert_noon.tscn` → `shared/` trocando os
  caminhos `res://shared/presets/divine_triad_photo/` de volta para `res://shared/`.
- `validate.json` do projeto: `"realism_mode": "photo"`.
