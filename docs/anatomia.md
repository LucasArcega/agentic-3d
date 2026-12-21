# Anatomia para figuras (estátuas)

Estátua de figura é corpo humano estilizado: a base, os marcos ósseos e as massas musculares são humanos; mudam a
superfície (planos de pedra) e a proporção (medida na referência e no cânone egípcio). Regra de uso em
`.claude/rules/staged-match.md` §7. Pesquisa de 2026-12-13 (4 agentes: skills, textos, vídeos, malhas).

## Skills instaladas (`.claude/skills/`, cada uma com `ORIGEM.md` e `LICENSE`, todas MIT)

| Skill | Para quê | Modo |
|---|---|---|
| `scenario-blender-sculpting` (+ `scenario-blender-expert`) | **Escultura por script**: `bx_sculpt.py` reproduz os pincéis (draw, clay, crease, pinch, flatten, scrape, grab, mask) em numpy direto na malha; cortes por plano (`plane_cut`, `corner_cut`), SDF (`smin`, `sd_*`), relatórios de estágio (`stage_report`, `form_report`), guias da cabeça (`head_guides`), render de lente longa. Músculo vira geometria, não mapa | Sem janela (testado no 4.5) |
| `blender-sculpting` (+ `blender-core`) | `sculpt_ops` (remesh, symmetrize, multires, inflate, detail, smooth, apply) por `run_in_blender.py`; tabela de proporção humana e marcos do rosto; operadores de Multires (`multires_reshape`, `multires_rebuild_subdiv`) | Sem janela (testado no 4.5) |
| `blender-character-rigging` | `stress_poses`, `rig_check`: junta que colapsa (cotovelo do MPFB) | Sem janela |
| `blender-retopology-uv`, `blender-texture-baking` | Retopologia (quadriflow dá ~metade dos triângulos pedidos) e bake alto → baixo | Sem janela |
| `blender-asset-qa`, `blender-interchange-qa` | Malha aberta, normais, ilhas; reimporta o `.glb` e compara com a fonte (pega nome de material trocado) | Sem janela |
| `blender-workflow-recipes` | Ordem de etapas de um personagem completo | Texto |
| `character-artist`, `sculpting` (arjun988) | Checklist de topologia de rosto e pincéis | Blender com janela via MCP; conteúdo genérico |

Comando base: `BLENDER_EXE="C:/Program Files/Blender Foundation/Blender 4.5/blender.exe" python
.claude/skills/blender-core/scripts/run_in_blender.py --list` (as skills miram o 5.2; no 4.5 rodaram `sculpt_ops` e
`bx_sculpt` sem erro). `bx_sculpt` se importa direto num script do Blender (`sys.path.append(<skill>/scripts)`).

**Armadilha sem janela:** em `-b`, `sculpt.symmetrize`, `mesh_filter`, `mask_flood_fill`, criação de face set e
`voxel_remesh` dentro do modo Sculpt derrubam o Blender, e `sculpt.brush_stroke`/`trim` falham no poll. Use
`bx_sculpt` (numpy), simetria no modo Edit, `object.voxel_remesh`, `quadriflow_remesh` e operadores de Multires.

Não instalado (decidir): `makehumancommunity/mpfb-mcp` (MCP oficial do MPFB, GPL-3, Blender com janela; pose da mão
Rigify, alvos, exportação Godot), `VGCLUB/facefit-mpfb` (GPL-3, ajusta ~48 controles do rosto do MPFB a uma foto por
marcos do MediaPipe, sem janela, protótipo).

## Cânone egípcio (para checar figuras)

Fontes: Robins, *Proportion and Style in Ancient Egyptian Art* (1994, pago; empréstimo no archive.org
`proportionstylei0000robi`), resumo por período em encyclopedia.com "Grid Systems (Visual Art)", OpenLearn
(Open University) seção 5.1, Wikipedia "Artistic canons of body proportions".

| Marco (figura em pé) | Antigo/Médio Império (18 quadrados) | Época Baixa (21 quadrados) |
|---|---|---|
| Sola → linha do cabelo | 18 (topo da cabeça ~19) | 21 (quadrado = 5/6 do antigo = 1 palmo) |
| Topo do joelho | 6 | 7 |
| Base das nádegas | 9 | 11 |
| Lombar/cintura | 11 (Novo Império 12) | 13 |
| Junção pescoço-ombro | 16 | 19 |
| Cotovelo | 12 (Narmer), 9 (Médio Império) | — |
| Largura dos ombros | ~6 (homem, Médio Império), 5 (Novo Império); mulher 4–5 | — |
| Comprimento do braço | 5 | 6 |

- Sentado: 14 quadrados da sola ao cabelo. Umbigo ~linha 10–11 (Iversen: 11). Côvado real ≈ 0,523 m = 7 palmos.
- Homem em pé avança o pé **esquerdo**; mulher de pés juntos. A grade era guia, não molde: variava na mesma tumba.
- Razões de teste no corpo MPFB escalado a 18 unidades (sola → cabelo): joelho 1/3, pescoço-ombro 8/9. Espere ombro
  mais alto e perna mais longa que o ideal ocidental de 8 cabeças. Novo Império x Época Baixa: o joelho, a lombar e
  as nádegas descem; decida o período da referência antes de medir.

## Marcos humanos (base antes do cânone)

| | Valor |
|---|---|
| Cabeças de altura | realista 7,5; heroico 8–9; cabeça ≈ 0,22–0,23 m num adulto de 1,75 m |
| Verticais (8 cabeças) | queixo 1, mamilos 2, umbigo 3, virilha 4, meio da coxa 5, joelho 6; metade da altura = púbis |
| Braço | envergadura ≈ altura; cotovelo na cintura, pulso na virilha, ponta dos dedos no meio da coxa |
| Larguras | ombros ≈ 2 cabeças (homem), 1,75 (mulher); quadril 1,5 (homem), 1,75–2 (mulher) |
| Mão / pé | mão ≈ altura do rosto (queixo → cabelo); pé ≈ antebraço |
| Rosto | olhos na metade da cabeça, uma largura de olho entre eles; base do nariz a meio caminho sobrancelha → queixo; boca a 1/3 do nariz ao queixo; cantos da boca sob as pupilas; orelha da sobrancelha à base do nariz; largura da cabeça ≈ altura/1,5; mandíbula 0,90–1,00 × a largura dos zigomáticos; ponte do nariz = distância interna dos olhos |
| Leitura | mover o canto da boca 1/8 da largura da boca se lê; 1/30 some |

Ordem de forma (vale para pedra): massas e inclinações (caixa torácica, pelve, crânio) → planos declarados (borda
cortada, depois suavizada) → grupos musculares e marcos ósseos (clavícula, crista ilíaca, patela, cotovelo) → só
então superfície. Forma primária errada não se salva com detalhe.

## Fontes para estudar

**Textos de domínio público (archive.org, OCR em `djvu.txt` para busca):** Thomson, *A Handbook of Anatomy for Art
Students* (1915, `handbookofanatom00thom_0`); Duval, *Artistic Anatomy* (1905, `cu31924030666790`); Bridgman,
*Constructive Anatomy* (1920, `cu31924014504371`, simplificação em blocos); Fripp & Thompson, *Human Anatomy for Art
Students* (1911/1920). OpenStax *Anatomy and Physiology 2e* (CC BY) para nomes dos marcos. Loomis e as edições Dover
de Schider/Richer: tratar como protegidos (só razões, que não têm direito autoral).

**Vídeos (narrados, para transcrever com `youtube-transcriber`; conferir legenda antes):**
corpo masculino completo no Blender, partes 1–3 (`WhfTNvfOWUU`, `mvQzvKIiArs`, `-yHWdeh5B30`); anatomia completa
(`fQtSXfBzAM8`); playlist por partes (`PLboXykqtm8dxTOQtZD7VvKHUCl9gUwuzQ`); anatomia masculina dinâmica
(`d9p9ITltrH4`); peito superior (`bgWUezYtFsk`); cânone egípcio (`vuAFkV86tSs`, `Xttp5S0csns`); planos da cabeça
(`j8Qx_MDwkpw`, `nZx_xUDuWgc`); 3 formas de começar um retrato (`QXQiji6fgjg`); posar MPFB (`U8yJInR5dS8`). Busto
colossal de Ramsés II (CG Cookie, livestream). Proko (anatomia para artistas) tem os cortes grátis no YouTube.

**Baixados (2026-12-13, fora do git, `ORIGEM.md` versionado):**
- `assets/external/human_base_meshes/`: Human Base Meshes v1.4.1 (CC0, 382 malhas): `GEO-body_male_realistic`
  (1,69 m, 10,6k faces), `GEO-head_sculpting_realistic`, `Head - Planar` / `Skull - Planar` (planos do rosto, base
  para rosto de pedra), `Hand  - Realistic`, `Foot - Realistic`, corpos de primitivas por massa, esqueleto.
- `assets/external/z_anatomy/`: Z-Anatomy (CC BY-SA 4.0, 307 MB): 894 músculos individuais, 2218 ossos, inserções
  musculares. É template de aplicativo: abrir o `.blend` com `--factory-startup --disable-autoexec`, não rodar os
  `.py` do pacote.

**Malhas e escaneamentos (baixar só com ORIGEM.md; CC0 pode ir para o git):**

| Item | Licença | Lacuna |
|---|---|---|
| Blender Studio *Human Base Meshes* (blender.org/download/demo-files, ~49 MB, sem conta) | CC0 | Rosto, mãos e pés com topologia limpa; alvo de Shrinkwrap |
| Z-Anatomy / BodyParts3D (GitHub, `.blend`, sem conta) | CC BY-SA (ficar em `assets/external/`) | Músculos individuais em geometria, para formar o volume do braço/peito |
| Osíris de bronze do Mia (Sketchfab `s/6BtHy`; cópia no Zenodo 10241168 a confirmar) | CC0 | Coroa atef, barba, cajado, corpo envolto |
| Falcão de Hórus em bronze, Hunt Museum (Sketchfab) | CC0 | Cabeça de falcão real |
| Ramsés II colossal, British Museum (Sketchfab, danielpett) | CC0 | Rosto de faraó colossal, nemes, planos de pedra |
| Falcão de Hórus em granodiorito, British Museum (Sketchfab) | CC BY (conferir) | Falcão em pedra |

Sketchfab pede login grátis (o usuário baixa). SMPL-X (registro, não comercial), CharMorph e MB-Lab (GPL/AGPL) só
duplicam o MPFB. Threedscans (CC0) não tem peças egípcias: serve de referência de corpo heroico greco-romano.

**Rosto de estátua a partir da cabeça planar:** `tools/blender_face.py` (ver `docs/pipeline.md`). Aprendido no Osíris:
nível 4 do Multires basta (planos intactos, 40 s); o pescoço do corpo MPFB fica na frente de um queixo mais baixo
(descartar `neck_01` além de `head`); `.blend` em `assets/external/` sem `.gdignore` trava o `--import` do Godot (ele
tenta abrir `.blend` e para sem gerar os `.import` dos glb novos); no `bx_sculpt`, `smooth` é método próprio, não pincel de `dab`.

**Relevo em geometria sem janela:** densificar (Subdivision/Remesh) → Displace com a textura de altura, limitado por
grupo de vértices, e aplicar (escala aplicada antes: o Displace ignora escala não aplicada); ou esculpir com
`bx_sculpt`. Evitar bake direto do Multires (resultados falhos conhecidos; displacement sai 0,5 chapado sem "Low
Resolution Mesh" e nível 0).
