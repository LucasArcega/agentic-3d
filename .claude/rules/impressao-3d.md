---
paths:
  - "**/*.spec.json"
  - "projetos/print_parts/**"
  - "shared/print_profiles/**"
  - "tools/print_check.py"
---
# Regras: peças para impressão 3D

- Fluxo e números em `docs/impressao-3d.md`; skill `print-part`.
- Medida funcional só do usuário e só pela spec (`<peca>.spec.json`); nunca ajuste a spec para o verificador passar.
- `.sculta` de impressão: `units("mm")` no topo, parâmetros com a origem comentada, orientação de impressão com
  base em z=0, raio de furo `d / 2 * k` com `k = 1 / cos(pi / segs)`. `mat("pla")`/`mat("petg")` é só rótulo
  (exceção à biblioteca de materiais: não vai ao Godot).
- Aceite só com `python tools/print_check.py <spec>` sem ERROR; WARN corrigido ou explicado.
- Perfil calibrado com cupom: registre em `calibration` do `shared/print_profiles/<impressora>.json`.
