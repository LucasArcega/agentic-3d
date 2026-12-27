# Divine Triad (Tríade Divina no Templo do Deserto)

Templo egípcio em ruína no deserto ao meio-dia. A cena tem:
- terraço com relevos e escadaria;
- três colossos de arenito: Hórus, busto de Osíris sobre pedestal e Ísis-Hathor;
- chacais e babuínos sobre os blocos da escada;
- avenida processional com estelas;
- dunas, rochas e mesas ao fundo.

Nasceu de uma imagem de referência (skills `image-to-plan` → `plan-to-model`). **Nível de realismo 4 (só desktop).**

## Build incremental

Na raiz, confira a sequência com `python tools/build.py divine_triad --dry-run`.
Exemplo de execução pelo manifesto `build.json` — `python tools/build.py divine_triad --target isis_colossus --validate --clay --shots=reference,isis`.
Na primeira execução os alvos selecionados são gerados. Veja [dependências e recuperação](../../docs/workflows.md).

O alvo isis_colossus gera o corpo e suas seções antes da roupa. Para o rosto use --target osiris_head. No templo figure_reliefs.py define reliefs e max_tris nas cópias intermediárias dos corpos de Ísis e Hórus. Traços vazios não iniciam o Blender interativo.

Para comparar os quatro GLBs de Hórus com as vistas disponíveis, incluindo uma vista inferida em três quartos, abra `build/anatomy/horus/review.png` após executar

```
python tools/anatomy.py projetos/divine_triad/modelos/horus_statue_pedestal.glb projetos/divine_triad/modelos/horus_statue.glb projetos/divine_triad/gerado/horus_statue_body.glb projetos/divine_triad/gerado/horus_statue_head.glb --size 360 --spec projetos/divine_triad/modelos/horus_statue.anatomy.json --out build/anatomy/horus
```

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
| `modelos/osiris_head.face.json` → `gerado/osiris_head.glb` | Rosto e orelhas do Osíris (P6.4): cabeça humana planar do Blender Studio (CC0, `assets/external/human_base_meshes/`) encaixada nos marcos e estilizada com pincéis `bx_sculpt` por `tools/blender_face.py`; o gerador do busto pula a cabeça de primitivas (`BLENDER_HEAD = True`) e o corpo descarta `head` e `neck_01` do MPFB |
| `modelos/<figura>_body.body.json` → `gerado/<figura>_body.glb` | Corpos de Hórus e Ísis: humano do MPFB (MakeHuman, CC0) posado nas articulações do plano por `tools/blender_figure.py` (Blender 4.5, sem janela), com braçadeiras e pulseiras abraçando o braço. Os `.sculta` de Hórus/Ísis ficam só com acessórios (`BLENDER_BODY = True` no gerador); o vestido da Ísis segue as seções medidas em `gerado/isis_body.sections.json` |
| `sessoes/` | Histórico |
| `horus_statue.tscn` / `.gd`, `validate.horus_statue.json` | Peça isolada: Hórus das vistas 4K de `360/horus/` (modo match por 4 vistas). A estátua gira (`--turn=`), `--clay` tira a textura (fase de forma), câmera `--tele=16.5`; preset `shared/studio_sheet.tscn` |
| `360/<figura>/` (`horus`, `osiris`, `isis`) | **Referências padrão**: quatro vistas separadas de 2160×3840 por figura (`<Figura>_Frente/Costas/Perfil_Direito/Perfil_Esquerdo.png`), fora da importação do Godot (`.gdignore`) |
| `modelos/<figura>_statue.views.json` → `<figura>_statue.<vista>.ref.png` (40 px/m) + `360/<figura>/<figura>_statue.<vista>.hi.png` (160 px/m, fora do git) | Recortes por `tools/views_to_refs.py`. `left` = giro 90 = `Perfil_Direito` (figura olhando para a direita). `horus_statue.match.json` (caixas dos itens) é mantido à mão |
| `isis_statue.tscn` / `.gd`, `modelos/isis_statue_gen.py`, `isis_statue_body.body.json`, `isis_statue_pedestal_gen.py` | Peça isolada: Ísis das vistas 4K (limites aprovados; falta conferir o tronco a olho). Refazer e validar: `python tools/build.py divine_triad --target isis_statue --validate --clay` (pedestal: `--target isis_statue_pedestal`; friso: `--target isis_statue_frieze`; lascas: `--target isis_statue_pedestal_worn`). Em pedra: `validate.isis_statue_stone.json`. Estado em `sessoes/2026-12-22-isis-inicio.md` |
| `osiris_statue.tscn` / `.gd`, `modelos/osiris_statue_gen.py`, `osiris_statue_pedestal_gen.py` | Peça isolada: busto de Osíris sobre pedestal, das vistas 4K. Refazer e validar: `python tools/build.py divine_triad --target osiris_statue --target osiris_statue_pedestal_worn --validate --clay`. Em pedra: `validate.osiris_statue_stone.json`. Os painéis `modelos/osiris_statue_<painel>.trace.json` são gerados. Estado em `sessoes/2026-12-23-osiris-estatua.md` |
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
"$B" -b --factory-startup --disable-autoexec --python tools/blender_face.py -- projetos/divine_triad/modelos/osiris_head.face.json   # Osiris face (planar human head)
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

Referências das três figuras e estátua isolada do Hórus:
```
for f in horus osiris isis; do python tools/views_to_refs.py projetos/divine_triad/modelos/${f}_statue.views.json; done
"$B" -b --python tools/blender_figure.py -- projetos/divine_triad/modelos/horus_statue_body.body.json
# brush strokes on the body (Blender 5.3 WITH a window, opens and closes by itself; skips a glb that already has them)
"C:/Users/lucas/Apps/blender-5.3.1-windows-x64/blender.exe" --factory-startup --python tools/blender_brush.py -- projetos/divine_triad/modelos/horus_statue_body.brush.json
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
- Hórus isolado (16/12/2026, face_b) tem estudo facial a 160 px/m. F1 médio dos contornos 0.340 (meta 0,50).
  [Rodadas](sessoes/2026-12-16-horus-face.md). Para repetir após gerar e importar a cabeça, rode
  `python tools/validate.py divine_triad --config=validate.horus_face.json --tag=rosto --full` e depois
  `python projetos/divine_triad/measure_horus_face.py build/validate/divine_triad/validate.horus_face/rosto`.
- Hórus isolado (2026-12-16, `mao_rosto`) tem palma voltada para cima e nova escultura do bico e dos olhos.
  Para reproduzir os [closes da sessão](sessoes/2026-12-16-horus-mao-rosto.md), rode
  `python tools/validate.py divine_triad --config=validate.horus_statue_stone.json --shots=portrait,profile,face --tag=mao_rosto`.
- Hórus isolado (2026-12-16, `torso_final`) ganhou curvas no abdômen e peitorais, braçadeiras mais largas e ankh alado.
  F1 frontal das linhas do tronco em clay 0,342 → 0,465. Cor, SSIM, perfis e desempenho ainda pendentes (7,9 FPS com relevo).
  Para ver em pedra, execute `python tools/validate.py divine_triad --config=validate.horus_statue_stone.json --full`.
  [Medições e backup](sessoes/2026-12-16-horus-tronco.md).
- Hórus isolado, closes a 160 px/m (2026-12-13, `fix_r6`): entalhe em malha fina só nas caixas (`fine`), coroa,
  colar e avental sem relevo de foto, bico mais estreito; relevo com 1,2 M tris (FPS ainda não medido).

- **Hórus isolado, entalhe (2026-12-13, `fix_r3`):** corpo MPFB e cabeça fora do relevo projetado (só a peça
  `horus_statue.glb` recebe foto + `patterns`); abdômen por `reliefs` (sulcos + gomos positivos); cabeça com bico em
  gancho e olhos visíveis; saiote com penas `curves` e barra `hem` em Λ. IoU 0,90/0,84/0,89/0,85. Nota
  `sessoes/2026-12-12-horus-plano-4k.md`.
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
  Base de IA (Hunyuan3D, cor projetada) tentada e **descartada** em 2026-12-11: malha em blocos e cor duplicando
  membros fora do lugar. Decisão do usuário: seguir só com o que roda offline (Sculta, MPFB, Blender).
  Nota `sessoes/2026-12-11-fluxo-por-etapas.md`, partes 3 a 9.
- **Fluxo por etapas (2026-12-11, `.claude/rules/staged-match.md`):** o plano **não passa** o portão de blockout
  (`python tools/plan_blockout.py projetos/divine_triad/modelos/divine_triad_temple.plano.json`): Hórus −50 px, Ísis
  +69 px, Osíris 37 px baixo, terraço e chacais fora; Hórus e Ísis são uma caixa só (47–51% de céu dentro). Próximo
  passo: corrigir o plano (uma caixa por massa das figuras), depois peça-herói = pedestal central + busto de Osíris
  pela skill `item-match`. Métricas e metas: IoU ≥ 0,85 (figuras), "best move" ≤ 3 px, F1 de linhas ≥ 0,5, cobertura
  ≥ 0,6, ΔE ≤ 10; o SSIM do quadro deixou de ser meta (só relatório). Nota `sessoes/2026-12-11-fluxo-por-etapas.md`.
- Estado "photo" anterior (7/10 no portão de revisores) congelado em `shared/presets/divine_triad_photo/`.

- **Hórus isolado contra as vistas 4K, só offline (2026-12-11, `v4k_r4`):** IoU 0,88/0,86/0,88/0,84 (era
  0,83/0,72/0,84/0,73): pilar dorsal novo, pedestal no tamanho medido, braço erguido na posição medida, nuca da peruca.
  Caixas por vista (`items_by_shot`) no `horus_statue.match.json`. Nota `sessoes/2026-12-11-horus-vistas-4k-offline.md`.
  `v4k_r10`: 0,88/0,87/0,88/0,83. Peruca em sino atrás da orelha, orelhas, bico na altura medida e barba postiça
  (cabeça 0,92/0,87/0,93/0,85); ombros e pescoço mais altos no `.body.json` (ombro 11,45); braço erguido limitado pela
  dobra do cotovelo do MPFB (0,61/0,55/0,67/0,44).
  `v4k_r11`: 0,89/0,87/0,89/0,83. Antebraço erguido corrigido a pincel (Grab mascarado na vista frontal,
  `horus_statue_body.brush.json` → `tools/blender_brush.py`, Blender 5.3 com janela): braço 0,68/0,55/0,76/0,44.
  `v4k_r14`: 0,89/0,87/0,88/0,84. Corpo refeito no gerador: proporção do MPFB ajustada aos alvos (`fit`) e juntas
  que preservam volume (`deform`); tronco 0,94/0,90/0,92/0,87. Traços de pincel aposentados (eram do corpo antigo).
  `v4k_r15`: mesmos números; corpo atlético (músculo 1,0, peso 0,4, alvos de músculo no peito, abdômen e pernas).

## Estado das referências (2026-12-11)

As vistas 4K de `360/<figura>/` são o padrão; as pranchas antigas de 1536×1024 (três imagens em `360/`) e o
`horus_statue.sheet.json` foram apagados (baixa resolução, desenho diferente do atual). Consequências:
- As peças modeladas do Hórus (`horus_statue_gen.py`, corpo, cabeça) foram ajustadas à prancha antiga: os números de
  `validate.horus_statue.json` contra as vistas novas precisam de nova linha de base (pilar dorsal, friso do pedestal).
- Osíris (2026-12-23): estátua isolada pronta, IoU 0,97/0,93/0,95/0,89, pedra dentro de todos os portões de imagem; F1 de linhas
  abaixo de 0,5 em 17 de 28 medidas, aceito pelo usuário (2026-12-27). Nota `sessoes/2026-12-23-osiris-estatua.md`.
- Base de IA apagada (malhas, configs `validate.horus_statue_ai*`, `horus_statue_ai.project.json`) e relevos
  projetados `gerado/horus_statue*_relief.glb` (vinham da prancha antiga; refazer com
  `python tools/project_relief.py projetos/divine_triad/modelos/horus_statue.project.json`). As ferramentas ficam em
  `tools/`. Histórico: `sessoes/2026-12-11-fluxo-por-etapas.md`, Partes 11 a 14.
