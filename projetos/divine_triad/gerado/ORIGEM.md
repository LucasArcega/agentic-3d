# Origem dos arquivos que não saem só de script local

Restrição 4 do `CLAUDE.md`: malha gerada por IA ou malha pronta só sem custo, com a origem registrada aqui.

## ai_src/horus_statue_ai.glb (malha base do Hórus, 2026-12-11)

Fica em `ai_src/` com `.gdignore`: a malha crua (487 mil faces) travava o `--import` do Godot por mais de 10 minutos.

- **Serviço:** Hugging Face Space `tencent/Hunyuan3D-2mv` (https://huggingface.co/spaces/tencent/Hunyuan3D-2mv),
  modelo `hunyuan3d-dit-v2-mv-turbo`, só forma (sem textura). Uso anônimo, sem custo (cota diária de GPU).
- **Licença:** Tencent Hunyuan3D 2.0 Community License (não cobre UE, Reino Unido e Coreia do Sul; conferir o texto
  no repositório do modelo antes de distribuir).
- **Entrada:** as quatro vistas da prancha, `modelos/horus_statue.{front,back,left,right}.ref.png` (enviadas ao serviço).
- **Parâmetros:** steps 30, guidance 5, seed 1234, octree 384, remoção de fundo ligada
  (`ai_src/horus_statue_ai.origem.json`).
- **Refazer:**
  `python tools/ai_mesh.py --front=projetos/divine_triad/modelos/horus_statue.front.ref.png --back=...back.ref.png --left=...left.ref.png --right=...right.ref.png --out=projetos/divine_triad/gerado/ai_src/horus_statue_ai.glb`
  (o serviço pode mudar ou sair do ar: o `.glb` salvo é a fonte).

## ai_src/horus_statue_ai_hd.glb (em uso)

Mesmo serviço, licença e entradas; steps 50, octree 512, seed 1234 (`ai_src/horus_statue_ai_hd.origem.json`).
Ajuste atual: `python tools/sheet_spans.py projetos/divine_triad/modelos/horus_statue_ai.project.json build/project_relief/horus_statue_ai/spans.json`
e `blender -b --python tools/blender_fit_mesh.py -- <ai_src/horus_statue_ai_hd.glb> <horus_statue_ai_fit.glb> --height=15.79 --center=0.6,0 --conform=<spans.json> --mat=sandstone --tris=300000`.

## horus_statue_ai_fit_relief.glb

Derivado local: relevo raso e cor das quatro vistas da prancha por vértice,
`python tools/project_relief.py projetos/divine_triad/modelos/horus_statue_ai.project.json`.

## horus_statue_ai_fit.glb (primeira versão, substituída)

Derivado local do anterior, na escala e posição da estátua (altura 15,79 m, centro x 0,6, 200 mil triângulos,
material `sandstone`):
`blender -b --python tools/blender_fit_mesh.py -- projetos/divine_triad/gerado/ai_src/horus_statue_ai.glb projetos/divine_triad/gerado/horus_statue_ai_fit.glb --height=15.79 --center=0.6,0 --mat=sandstone --tris=200000`

## ai_src/horus_statue_4k_ai.glb (2026-12-11, vistas 4K) — APAGADO

Malha e derivados (`horus_statue_4k_fit.glb`, `horus_statue_4k_paint.glb`) apagados a pedido em 2026-12-11: braço
da malha fora do lugar da vista de perfil, cor projetada duplicou o membro. O registro abaixo fica para refazer.

Mesmo serviço e licença. Entrada: `360/horus_4k/horus_statue_4k.{front,left,back,right}.hi.png`, recortadas das
quatro imagens do usuário (`360/horus_4k/Horus_*.png`; left = Perfil_Direito, right = Perfil_Esquerdo, pela
convenção de giro) com `python tools/views_to_refs.py ... --ppm=160 --crop=1200x2640 --suffix=hi`. Steps 50,
octree 512, seed 1234 (`ai_src/horus_statue_4k_ai.origem.json`).
Ajuste: `tools/sheet_spans.py modelos/horus_statue_4k.project.json build/project_relief/horus_statue_4k/spans.json`
e `blender_fit_mesh.py ... --height=15.79 --center=0.472,0 --conform=<spans.json> --mat=sandstone --tris=300000`
→ `horus_statue_4k_fit.glb`. Textura: `python tools/project_relief.py projetos/divine_triad/modelos/horus_statue_4k.project.json`
→ `horus_statue_4k_paint.glb` + `horus_statue_4k_paint_albedo.png`.
