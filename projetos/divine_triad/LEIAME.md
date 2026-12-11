# Divine Triad (Tríade Divina no Templo do Deserto)

Templo egípcio em ruína no deserto ao meio-dia. A cena tem:
- terraço com relevos e escadaria;
- três colossos de arenito: Hórus, busto de Osíris sobre pedestal e Ísis-Hathor;
- chacais e babuínos sobre os blocos da escada;
- avenida processional com estelas;
- dunas, rochas e mesas ao fundo.

Nasceu de uma imagem de referência (skills `image-to-plan` → `plan-to-model`). **Nível de realismo 4 (só desktop).**

## Arquivos

| Caminho | O quê |
|---|---|
| `temple.tscn` / `temple.gd` | Cena: dunas, os 8 modelos na origem (`ArchDetail` + `MaterialLibrary`), câmera da referência; mesas distantes sem `ArchDetail` e com textura mais grossa |
| `validate.json` | Enquadramentos `reference` (câmera do plano, compara com a referência), `osiris` (perto) e `overview`; nível 4 com `image_budget` próprio (cast ≤ 22, chroma ≤ 42: a própria referência mede 15,9 / 38,7) |
| `modelos/divine_triad_temple.ref.png` | Imagem de referência |
| `modelos/divine_triad_temple.plano.md` / `.plano.json` | Plano de criação e caixas/câmera conferidas por `tools/plan_check.py` |
| `modelos/<modelo>.plano.md` | Sub-plano de cada modelo (gerado; não editar) |
| `modelos/<modelo>_gen.py` → `<modelo>.sculta` → `<modelo>.glb` | Os 8 modelos: `terrace`, `central_pedestal`, `anubis_jackal`, `osiris_bust`, `horus_colossus`, `isis_colossus`, `avenue` (gerador `gen_avenue.py`), `rocks`. O `.sculta` é gerado: edite o gerador |
| `gerado/terrain.bin` | Dunas (`tools/gen_dunes.py`) |
| `modelos/<figura>_body.body.json` → `gerado/<figura>_body.glb` | Corpos de Hórus e Ísis: humano do MPFB (MakeHuman, CC0) posado nas articulações do plano por `tools/blender_figure.py` (Blender 4.5, sem janela), com braçadeiras e pulseiras abraçando o braço. Os `.sculta` de Hórus/Ísis ficam só com acessórios (`BLENDER_BODY = True` no gerador); o vestido da Ísis segue as seções medidas em `gerado/isis_body.sections.json` |
| `sessoes/` | Histórico |
| `horus_statue.tscn` / `.gd`, `validate.horus_statue.json` | Peça isolada: Hórus da prancha `360/` (modo match por 4 vistas). A estátua gira (`--turn=`), `--clay` tira a textura (fase de forma), câmera `--tele=16.5`; preset `shared/studio_sheet.tscn` |
| `modelos/horus_statue.sheet.json` → `horus_statue.<vista>.ref.png` + `.match.json` | Recorte das vistas da prancha por `tools/sheet_views.py` |
| `modelos/horus_statue_gen.py`, `horus_statue_pedestal_gen.py`, `horus_statue_body.body.json`, `horus_statue_head.sculpt.json` | Acessórios, pedestal, corpo MPFB e cabeça por metaballs da estátua isolada (saídas em `modelos/` e `gerado/`) |

Usa de `shared/`:
- preset `outdoor_desert_noon.tscn` (`env_desert_noon.tres`, `camera_desert.tres`);
- materiais `sandstone`, `paving`, `rock_desert` e `sand`;
- `MaterialLibrary`, `ArchDetail` e `TerrainData`.

## Regenerar

```
# terrain first: rocks_gen.py and sand_drifts_gen.py read gerado/terrain.bin
python tools/gen_dunes.py --out projetos/divine_triad/gerado --core=-36,30,-8,50 --flat=-6,6,-64,-6 --flat-level=0.17 --flat-ramp=40 --ramp=80 --height=26 --small-height=5
B="C:/Program Files/Blender Foundation/Blender 4.5/blender.exe"   # corpos primeiro: o vestido da Ísis lê as seções
"$B" -b --python tools/blender_sculpt.py -- projetos/divine_triad/modelos/horus_head.sculpt.json   # falcon head
python projetos/divine_triad/modelos/figure_reliefs.py   # tendons and veins -> *.body.json
for f in horus isis osiris; do "$B" -b --python tools/blender_figure.py -- projetos/divine_triad/modelos/${f}_body.body.json; done
cd projetos/divine_triad/modelos
python terrace_gen.py; python central_pedestal_gen.py; python anubis_jackal_gen.py; python osiris_bust_gen.py
python horus_colossus_gen.py; python isis_colossus_gen.py
python gen_avenue.py > avenue.sculta; python rocks_gen.py > rocks.sculta; python sand_drifts_gen.py
# rocks_gen.py also writes boulders.rocks.json (fractured boulder clusters) and debris.rocks.json (fallen spalls, off
# in temple.gd BODIES: read as repeated dice); sand_drifts_gen.py reads boulders.rocks.json for the lee drifts
"$B" -b --python ../../../tools/blender_rocks.py -- boulders.rocks.json   # -> gerado/boulders.glb
for m in terrace central_pedestal anubis_jackal osiris_bust horus_colossus isis_colossus avenue rocks sand_drifts; do npx -y sculta-3d eval --scene --out $m.glb $m.sculta; done
cd ../../..
godot_console --headless --path . --import   # 2×
python tools/validate.py divine_triad --full  # prints do desktop, comparação com a referência, orçamento de imagem, FPS
python tools/plan_check.py projetos/divine_triad/modelos/divine_triad_temple.plano.json   # câmera e caixas do plano
```

Estátua isolada do Hórus (prancha `360/`):
```
python tools/sheet_views.py projetos/divine_triad/modelos/horus_statue.sheet.json
"$B" -b --python tools/blender_figure.py -- projetos/divine_triad/modelos/horus_statue_body.body.json
"$B" -b --python tools/blender_sculpt.py -- projetos/divine_triad/modelos/horus_statue_head.sculpt.json
cd projetos/divine_triad/modelos
python horus_statue_gen.py; python horus_statue_pedestal_gen.py
for m in horus_statue horus_statue_pedestal; do npx -y sculta-3d eval --scene --out $m.glb $m.sculta; done
cd ../../..
godot_console --headless --path . --import   # 2×
python tools/validate.py divine_triad --config=validate.horus_statue.json
# optional carved parts (curved-surface relief from the 4 sheet views), loaded only with --args="--relief"
python tools/project_relief.py projetos/divine_triad/modelos/horus_statue.project.json   # -> gerado/horus_statue*_relief.glb, then --import 2x
```

## Controles

Arrastar gira, rodinha aproxima. Prints: `-- --cam=yaw,pitch,dist,fx,fy,fz --fov=35.09` (ver `validate.json`).

## Estado

Em 2026-12-11, modo `match` (igual à referência, aceite por número; nota `sessoes/2026-12-11-modo-match.md`):
- **Silhueta (IoU):** Hórus 0,80, Osíris 0,83, Ísis 0,81 (meta ≥ 0,8).
- **Cor (ΔE):** céu 6,6, pedra 1,6, pedestal 3,4, areia 8,1, pavimento 9,9, rochas 11,2 (meta ≤ 10).
- **Estrutura (SSIM 256 px):** 0,40 (meta 0,5), em platô.
- **Desempenho:** 24,2 FPS no desktop (1% em 23,6; GPU 15,0 ms).
- **Falta:** SSIM (entalhes fundos, cristas de duna e rochas nos lugares da referência), rochas ΔE ≤ 10, cast dos
  closes 23–27 (orçamento 22).
- **Hórus isolado (prancha 360, 2026-12-11, r15):** IoU 0,91/0,89/0,90/0,84 (frente/esquerda/costas/direita; a
  direita é limitada pela prancha), ΔE ≤ 3,4, SSIM 0,32–0,43 (meta 0,5) em platô: falta forma (torso, saiote envelope,
  peruca em mechas, cabeça). Nota `sessoes/2026-12-11-horus-prancha-360.md`.
- **Hórus isolado, etapa 2 (2026-12-11):** `items` por peça no `horus_statue.match.json`; peruca refeita (capuz justo
  com abertura do rosto), mais próxima a olho, mas o F1 de linhas do portão caiu (0,27 → 0,20): o instrumento não vê
  forma interna em clay (limiar global dominado pelo contorno). Trocado para `"lines": "inner"` (base nova, média das
  4 vistas: coroa 0,29, cabeça+peruca 0,37, torso 0,20, saiote 0,34, pernas 0,41, pedestal 0,41; portão 0,5). Coroa
  refeita duas vezes (F1 0,26, silhueta do item 0,79 → 0,85) e saiote com camadas diagonais duas vezes (0,28): os
  dois no platô, aguardando decisão de alavanca. Python da máquina agora é o 3.15 (`py -3.15`).
  Linhas internas passaram para o relevo projetado (`validate.horus_statue_relief.json`, `--relief`): coroa 0,35,
  cabeça+peruca 0,40, torso 0,36, saiote 0,46, pernas 0,41; o rosto piora a olho com relevo.
  Malha base por IA (`--ai`, Hunyuan3D multivista, `gerado/ORIGEM.md`): forma melhor a olho, F1 interno menor
  (coroa 0,27, saiote 0,39 com relevo); base ainda não escolhida.
  Base de IA escolhida: ajuste por faixa de altura (silhueta 0,92/0,92/0,89/0,85) e cor das vistas projetada por
  vértice (`validate.horus_statue_ai_paint.json`, `--ai --relief --paint`): todos os itens 0,58 a 0,72 sem clay.
  Nota `sessoes/2026-12-11-fluxo-por-etapas.md`, partes 3 a 9.
- **Fluxo por etapas (2026-12-11, `.claude/rules/staged-match.md`):** o plano **não passa** o portão de blockout
  (`python tools/plan_blockout.py projetos/divine_triad/modelos/divine_triad_temple.plano.json`): Hórus −50 px, Ísis
  +69 px, Osíris 37 px baixo, terraço e chacais fora; Hórus e Ísis são uma caixa só (47–51% de céu dentro). Próximo
  passo: corrigir o plano (uma caixa por massa das figuras), depois peça-herói = pedestal central + busto de Osíris
  pela skill `item-match`. Métricas e metas: IoU ≥ 0,85 (figuras), "best move" ≤ 3 px, F1 de linhas ≥ 0,5, cobertura
  ≥ 0,6, ΔE ≤ 10; o SSIM do quadro deixou de ser meta (só relatório). Nota `sessoes/2026-12-11-fluxo-por-etapas.md`.
- Estado "photo" anterior (7/10 no portão de revisores) congelado em `shared/presets/divine_triad_photo/`.

## Estado da base de IA do Hórus (2026-12-11)

Rodada das vistas 4K apagada (braço fora do lugar, cor duplicou o membro; `sessoes/2026-12-11-fluxo-por-etapas.md`,
Partes 11 e 12). Ficam `360/horus_4k/` (imagens), `modelos/horus_statue_4k.*` e `validate.horus_statue_4k*.json`
para a próxima malha (`gerado/horus_statue_4k_fit.glb`). As malhas de IA da prancha antiga (`gerado/ai_src/*.glb`,
`gerado/horus_statue_ai_fit*.glb`) não estão no git: licença do Hunyuan3D restringe territórios (`gerado/ORIGEM.md`).
