---
name: polyhaven-asset
description: Use when the scene needs an external texture, HDRI or model - searches Poly Haven (CC0, the preferred source), downloads with tools/fetch_polyhaven.py, registers it in assets/polyhaven.json, and generates a simplified LOD when the model will be instanced many times.
---

# Asset do Poly Haven

Restrição 4 do `CLAUDE.md`: evite serviço em nuvem e pago; script em `tools/`, CC0 do Poly Haven ou outro download
gratuito (licença não comercial vale; sem redistribuição → `assets/external/`, fora do git) com `ORIGEM.md` (fora desta skill, que cobre só o Poly Haven). **Nada de vegetação do Poly Haven**
(milhões de polígonos): árvores e plantas saem de `PineBuilder`/`GroundCover` e texturas de `tools/gen_*`.

## Passos
1. Escolher: buscar em polyhaven.com (texturas, HDRIs, modelos) e anotar o id (o trecho da URL). Preferir ids que já
   tenham mapa de altura (`_disp_`) para superfícies com relevo.
2. Baixar: `python tools/fetch_polyhaven.py <id> [<id>...] --res 1k` (2k só para superfície grande e próxima;
   HDRI 2k). Vai para `assets/` e entra em `assets/polyhaven.json` (conferir o registro).
3. Import 2×: `G --headless --path . --import`.
4. Modelo:
   - conferir triângulos: `python tools/validate.py <p> --full --skip-import --shots=<um>` (triângulos web apenas abaixo de nível 4; para desktop conte triângulos por malha e multiplique por instâncias);
   - peças do Poly Haven têm 10–16 mil tris: para instâncias repetidas, gerar versão simplificada com
     `G --headless --path . --script tools/gen_rock_lods.gd` (adaptar a lista de entrada) →
     `assets/generated/*.res`, e instanciar com `MultiMesh`.
5. Textura de superfície: skill `add-material`. HDRI: skill `new-climate-preset`.
6. Se uma versão 1k ficou sem uso (trocada por 2k), excluí-la em `export_presets.cfg` (`exclude_filter`, sem BOM).
7. Validar (skill `validate`, `--full` se for modelo) e registrar na nota de sessão o id e a resolução.

O catálogo é `assets/polyhaven.json`. Vincule o id ao ORIGEM.md da peça com URL, licença, resolução, data, triângulos × instâncias e orçamento antes/depois. Novas fontes externas seguem a restrição 4.
