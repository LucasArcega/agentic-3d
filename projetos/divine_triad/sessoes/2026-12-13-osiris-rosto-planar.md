# 2026-12-13: rosto planar no Osíris, skills e acervo de anatomia

## Feito

- Correção de rumo: estátua é corpo humano estilizado. `staged-match.md` §7 passou a mandar usar anatomia humana
  (MPFB, `docs/anatomia.md`, skills de escultura), rosto e mãos incluídos.
- 12 skills de terceiros (MIT) instaladas em `.claude/skills/` (Blender: escultura, rig, retopo, bake, QA; artista de
  personagem; `scenario-blender-sculpting` com pincéis `bx_sculpt` sem janela). Acervo em `docs/anatomia.md` /
  `docs/en/anatomy.md`: cânone egípcio, marcos humanos, livros em domínio público, vídeos, escaneamentos.
- Baixados para `assets/external/` (com `ORIGEM.md` e `.gdignore`): Human Base Meshes do Blender Studio (CC0) e
  Z-Anatomy (CC BY-SA 4.0).
- `tools/blender_face.py`: cabeça de estátua a partir de `Head - Planar` (encaixe por marcos, corte, traços
  `bx_sculpt`). Osíris: `modelos/osiris_head.face.json` → `gerado/osiris_head.glb` (60 mil tris); gerador do busto
  com `BLENDER_HEAD = True` e coluna de pescoço (`neck_part`); corpo descarta `head` e `neck_01`; barba nasce
  abaixo do queixo.

## Rodadas (`validate.py divine_triad --only=desktop --shots=osiris,reference`)

| tag | mudança | IoU osiris |
|---|---|---|
| osiface_r0 | rosto de primitivas (base) | 0.82 |
| osiface_r1 | primeiro encaixe planar, aspect 1.12 | 0.82 |
| osiface_r2 | aspect 1.28, Multires nível 4 | 0.82 |
| osiface_r3 | rosto maior, traços (pálpebra, sobrancelha, sorriso, lábio, orelhas) | 0.83 |
| osiface_r4 | barba −0,29 (cobria o lábio) | 0.83 |
| osiface_r5 | corpo sem `neck_01` (o pescoço MPFB tapava boca e queixo) | 0.83 |
| osiface_r6 | revisão r5: miolo do rosto sobe, testa menor, queixo livre, mandíbula afina, nariz −1/4, boca e orelhas maiores | 0.83 |
| osiface_r7–r8 | coluna de pescoço sob a cabeça | 0.83 |
| osiface_r9 | normais recalculadas no `blender_face.py` (2127 faces invertidas viravam buraco escuro na mandíbula) | 0.83 |

## Aprendizados (já levados a docs/regras)

- `.blend` em `assets/external/` sem `.gdignore` trava o `--import` do Godot (regra de assets, `ORIGEM.md`).
- Multires nível 4 da cabeça planar basta (40 s); nível 5 passa de 5 min.
- `bx_sculpt`: `smooth` é método próprio, não pincel de `dab`/`stroke`; `grab` forte inverte faces → recalcular
  normais antes de exportar.
- Corpo MPFB com cabeça trocada: descartar também `neck_01`, senão o pescoço fica na frente do queixo.

## Pendente

- Revisão comparador do r9 (a do r5 pedia distribuição vertical, mandíbula oval, nariz menos projetado; aplicado
  no r6, não revisado ainda). Conferir em `--clay` antes de declarar platô.
- Fresta entre bochecha e lapela; faixa da coroa, lapelas e barba (itens seguintes).
- GI: `python tools/validate.py divine_triad --bake --skip-import` quando a forma assentar.
- Decisões do usuário: mpfb-mcp (GPL), transcrever vídeos, escaneamentos do Sketchfab (login).
