---
name: polyhaven-asset
description: Use when the scene needs an external texture, HDRI or model - searches Poly Haven (CC0, the only allowed source), downloads with tools/fetch_polyhaven.py, registers it in assets/polyhaven.json, and generates a simplified LOD when the model will be instanced many times.
---

# Asset do Poly Haven

Restrição 4 do `CLAUDE.md`: CC0 do Poly Haven, ou gerado por script em `tools/`; desde 2026-12-11 também malha
gerada por IA ou malha pronta **sem custo**, com `ORIGEM.md` (fora desta skill, que cobre só o Poly Haven). **Nada de vegetação do Poly Haven**
(milhões de polígonos): árvores e plantas saem de `PineBuilder`/`GroundCover` e texturas de `tools/gen_*`.

## Passos
1. Escolher: buscar em polyhaven.com (texturas, HDRIs, modelos) e anotar o id (o trecho da URL). Preferir ids que já
   tenham mapa de altura (`_disp_`) para superfícies com relevo.
2. Baixar: `python tools/fetch_polyhaven.py <id> [<id>...] --res 1k` (2k só para superfície grande e próxima;
   HDRI 2k). Vai para `assets/` e entra em `assets/polyhaven.json` (conferir o registro).
3. Import 2×: `G --headless --path . --import`.
4. Modelo:
   - conferir triângulos: `python tools/validate.py <p> --full --skip-import --shots=<um>` (linha de tris da web);
   - peças do Poly Haven têm 10–16 mil tris: para instâncias repetidas, gerar versão simplificada com
     `G --headless --path . --script tools/gen_rock_lods.gd` (adaptar a lista de entrada) →
     `assets/generated/*.res`, e instanciar com `MultiMesh`.
5. Textura de superfície: skill `add-material`. HDRI: skill `new-climate-preset`.
6. Se uma versão 1k ficou sem uso (trocada por 2k), excluí-la em `export_presets.cfg` (`exclude_filter`, sem BOM).
7. Validar (skill `validate`, `--full` se for modelo) e registrar na nota de sessão o id e a resolução.
