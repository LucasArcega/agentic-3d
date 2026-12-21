---
name: new-climate-preset
description: Create a shared Godot environment preset for a new lighting, weather or time-of-day treatment.
---

# Clima novo = preset novo

Restrição 2 do `CLAUDE.md`: cenas não criam `WorldEnvironment`, `DirectionalLight3D` nem chão. Referência:
`docs/ambiente-e-luz.md` (Presets, céu procedural, anoitecer animado, ambiente externo, luzes, GI).

## Passos
1. Mudança grande no visual de um projeto existente: skill `snapshot` antes.
2. Copiar o preset mais próximo: `shared/outdoor_dusk.tscn` (HDRI) ou `shared/outdoor_dusk_purple.tscn` (céu
   procedural + sol), com o `env_*.tres` correspondente, para `shared/outdoor_<clima>.tscn` / `env_<clima>.tres`
   (nomes novos em inglês). Script comum: `shared/outdoor_preset.gd`.
3. Ajustar sol (rotação, cor, energia), céu, ambiente, névoa e exposição. Armadilhas já vistas:
   - contra o sol, `fog_sun_scatter` e `volumetric_fog_anisotropy` baixos (senão laranja e lavado);
   - faixa de exposição automática estreita (larga = a cena "vira dia");
   - céu animado: `Sky.process_mode = 3`, `radiance_size = 2`;
   - albedo do chão do estúdio ≤ ~0,5 (estoura na web); sem exposição automática na web, emissivos ficam néon;
   - névoa volumétrica e FogVolume só no Forward+, criados por script (o preset não pode tê-los no `.tscn`);
   - HDRI do Poly Haven em 2k (skill `polyhaven-asset`).
4. Trocar a instância do preset na cena do projeto (o `.tscn` do projeto, não o script).
5. GI depende da luz: `python tools/validate.py <p> --bake` e depois `--full` (céu e névoa custam GPU).
6. Documentar: linha na tabela "Presets" de `docs/ambiente-e-luz.md` (+ `docs/en/`), valores calibrados na nota de
   sessão.

Use a cena padrão de comparação em `projetos/teste_flange/main.tscn` numa cópia temporária do projeto. Troque somente a instância de ambiente na cópia, mantenha o shot settled e a semente fixos. Salve tags distintas por preset, compare sombras, exposição e cor. Repita na cena de destino com o enquadramento final.
