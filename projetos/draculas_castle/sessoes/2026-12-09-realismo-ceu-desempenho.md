# Sessão 2026-12-09: realismo, castelo, céu roxo, cinemática e desempenho

Resumo do que foi feito, do que se aprendeu e do que ficou pendente. O detalhe técnico está nos docs temáticos
(`docs/*.md`); aqui fica o histórico e o porquê das decisões.

## O que foi feito (em ordem)

1. **Pinheiros e rocha:** pinheiros em verticilos de cartões + miolo escuro (`PineBuilder`); rocha com relevo por
   parallax (`triplanar_relevo.gdshader`, mapa `_disp_` do Poly Haven).
2. **Realismo ("caminho 1"):** visual anterior salvo em `shared/presets/estilizado/`; depois relevo com erosão
   hidráulica (`tools/gen_terrain.py`), shader de terreno com mapa de escoamento, AgX + SDFGI + VoxelGI em cache,
   envelhecimento (musgo, sujeira, variação), vegetação rasteira, `FilmFinish`.
3. **Castelo (itens 1–3):** telhado da torre quadrada virou pirâmide de 4 águas (o cone redondo estava errado),
   beirais curvos, janelas fundas com interior falso (`janela.gdshader`), talude, cantaria, imperfeição por
   `ArchDetail`.
4. **Detalhes de vida (item 4):** portão de tábuas com ferragens, lampiões com chama tremulando, bandeira ao vento,
   hera nas torres, calha e condutor.
5. **Céu roxo de anoitecer:** preset novo `shared/outdoor_dusk_purple.tscn` (céu procedural com sol amarelado e
   nuvens animadas).
6. **Cinemática:** aproximação do vale até o portão (Catmull-Rom, 22 s; C reinicia; clique/rodinha assume).
7. **Consolidação:** `CLAUDE.md` virou restrições + fluxo + índice; detalhes em `docs/`; regras por tipo de arquivo em
   `.claude/rules/`.
8. **Desempenho:** 24 FPS travados; web de 1,8 → 24 FPS na GPU integrada com o perfil `WEB`.

## Aprendizados principais

### Visual
- O maior salto de realismo veio de **forma** (telhado certo, paredes grossas, beirais) e **imperfeição**
  (ondulação, sujeira, musgo), mais do que de iluminação.
- Torre quadrada leva pirâmide; cone redondo sobre base quadrada "parece errado" mesmo sem saber por quê.
- Janela emissiva chapada denuncia CG: interior falso (cômodo raso, lâmpada forte) resolve barato.
- Contra o sol, `fog_sun_scatter` e anisotropia volumétrica altos lavam a cena de laranja.
- Textura escura de folhagem precisa de ganho diferente por renderizador (desktop 2,6×, web 1×).

### Sculta
- `at=` é o centro; `z0=` apoia a base. Peças que só encostam/faces coplanares → "non-manifold" e a operação é desfeita.
- Bisseção linha a linha acha o `add`/`cut` culpado.

### Godot / pipeline
- `lerp`/`clamp` com `:=` não inferem tipo: `lerpf`/`clampf`. `Array(...)` de argumentos vira Variant: tipar `Array[String]`.
- VoxelGI leva ~20 s: cache em recurso + `--bake-gi`. LightmapGI não calcula por script.
- `export_filter="all_resources"`: materiais carregados por nome não são dependência.
- PowerShell 5.1 `Set-Content -Encoding utf8` grava BOM e quebra `export_presets.cfg`.
- Céu com `TIME` precisa `process_mode` tempo real; na web basta calcular o reflexo uma vez.

### Desempenho (o mais importante desta rodada)
- **Navegador em notebook usa a GPU integrada** (Intel) mesmo com RTX; "desktop liso, web lenta" é isso.
- **Meça antes de adivinhar:** `-- --tris` mostrou que 220 pedrinhas do Poly Haven somavam 3,6 M triângulos
  (16,5 mil cada). Os LODs automáticos do import não estavam agindo.
- **`scaling_3d_scale` não funciona no Compatibility.** Reduzir a janela (`content_scale_mode = VIEWPORT`, 70%) foi o
  maior ganho na web (15 → 30 FPS).
- Cartões de vegetação com recorte por alfa custam por sobreposição de pixels, não por triângulos.
- Cada luz com sombra redesenha a cena; cascatas do sol multiplicam a geometria.
- Ao medir na web: vsync de 60 Hz quantiza (60/30/20/15); desligar recursos em tempo real recompila shaders
  (esperar ~20 s); `Performance.TIME_PROCESS` é o quadro inteiro.
- Sombra do sol com alcance curto (120 m) deixou encostas distantes claras como neve; 220 m resolveu.

## Ferramentas novas desta sessão

| Ferramenta | Uso |
|---|---|
| `tools/gen_terrain.py`, `gen_pine_frond.py`, `gen_ground_cover.py` | Relevo e texturas de vegetação |
| `tools/gen_rock_lods.gd` | Pedras simplificadas (`rocks_mid/low.res`) |
| `-- --cam=`, `--cine-t=`, `--bake-gi` | Enquadramento, quadro da cinemática, recálculo de GI |
| `-- --tris`, `--bench=N`, `--no=...` | Medição de triângulos, FPS, isolamento de recursos |
| Web `?t=`, `?fps=0`, `?no=`; `window.godotFps/godotPerf` | Medição no navegador |

## Pendências / próxima rodada

- **Música noir:** escolher entre ElevenLabs (o usuário gera e traz o arquivo; exceção à regra de assets) ou síntese
  por script em `tools/`. Integração planejada: `shared/music.gd` com loop e fade-in junto da cinemática, C reinicia;
  na web o áudio só começa após o primeiro clique/tecla.
- Engasgos curtos na web quando objetos/luzes entram em cena pela primeira vez (compilação de shader): pré-aquecer
  materiais na abertura.
- Árvores ao longe na web ficam um pouco claras (sem auto-sombra).
- Perfil `WEB` está dentro de `castelo.gd`; se surgir outra cena externa, extrair para uma peça em `shared/`.
- Renderizador mobile nunca foi validado.

## Adendo (mesma sessão)
- Projeto movido para `projetos/draculas_castle/` (padrão de projetos; ver `CLAUDE.md`).
- Limite de 24 FPS desligado só na web: com a tela a 165 Hz o limitador derrubava para 4–6 FPS.
