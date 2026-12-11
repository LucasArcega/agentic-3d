# Cenário externo (referência: `projetos/draculas_castle/castelo.gd`)

## Relevo

- `python tools/gen_terrain.py` gera uma grade 513×513 sobre 420 m (0,82 m por ponto): morro gaussiano com domínio
  distorcido + serras (ruído Perlin girado por oitava; ruído de valor dá padrão quadriculado) + **erosão hidráulica**
  por gotas (lotes vetorizados em numpy, ~5 s) + platô achatado no topo (raio 21 m).
- Saídas: `terrain.bin` (cabeçalho `[N, tamanho, topo_y, platô]` + alturas float32) e `terrain_flow.png`
  (R = escoamento/ravinas, G = sedimento), usado pelo shader `terreno`.
- Deserto: `python tools/gen_dunes.py` grava o mesmo `terrain.bin` com dunas transversais (perfil serrote: barlavento
  75 %, face de escorregamento 25 %) que crescem com a distância de um retângulo-núcleo plano (`--core`, `--ramp`), dunas
  pequenas perto dele (`--small-height`) e uma faixa achatada para avenida (`--flat`). Comando exato no docstring.
- No Godot: `TerrainData.load_file()`, `height(x, z)` (bilinear), `build_mesh()` (malha indexada, normais suaves).
- O `.bin` não é recurso: entra na web pelo `include_filter="assets/generated/*.bin"`.

## Floresta e vegetação

- **Pinheiros:** `PineBuilder.build(seed, altura, verticilos, material_miolo)`: ~15 verticilos de cartões de galho que
  caem e encurtam até a ponta + **miolo escuro em cone** (sem ele a floresta "esvazia" de longe). MultiMesh com tronco
  (`casca`) e tom por árvore. ~2200 árvores, mais esparsas e menores perto do castelo.
- **Vegetação rasteira:** `GroundCover.grass_mesh()` / `fern_mesh()`, espalhadas em blocos de 32 m com
  `visibility_range_end` (capim 120 m, samambaia 160 m), sem sombra, evitando encostas íngremes e a área do castelo
  (`castle_box`).
- **Rochas:** `rock_moss_set_01` do Poly Haven: grandes na borda do platô (meio enterradas) + ~220 pequenas espalhadas.
- **Hera:** cartões `hera` na superfície das torres redondas (raio acompanha o talude), mais densa embaixo, altura
  máxima variando com o ângulo, evitando a faixa das janelas.

## Construção

- Instanciar: `ArchDetail.process(c)` → `MaterialLibrary.apply(c)` → luzes nas janelas acesas que `process` devolve.
- `ArchDetail.WOBBLE` (amplitude m, frequência 1/m, aresta máx. m): pedra 0,045/0,35/0,6; cantaria 0,02; telha
  0,08/0,16/0,7; rocha 0,12. O deslocamento é ruído 3D só da posição (peças vizinhas continuam encaixadas); normais
  suavizadas dentro da face, quinas vivas. Custo: ~1 s a mais na abertura.
- Escorridos: `ArchDetail` processa as janelas primeiro e grava, nas paredes `reboco`/`pedra`, `COLOR.r = 1 - escorrido`
  até 3,2 m abaixo de cada vidro; o shader (`drip_amount`) escurece com estrias verticais.
- Oclusão: `AOVolume.bake()` (grade 0,5 m, 14 raios de 3 m + 1 para cima, ~24 s) → `gerado/castelo_ao.res`, recalculado
  junto com o GI (`-- --bake-gi`); `AOVolume.apply()` liga nos materiais (`ao_strength`). Vai para a web (~0,5 MB).
- Base que "nasce" do morro: afloramentos `rocha` irregulares sobrepostos ao pé das paredes, soco de pedra (taludes em
  `pedra` sob o reboco), contrafortes nos fundos, degraus no portão.

## Trilha, fumaça e luz das janelas

- Trilha: `tools/gen_path.py` (portão → vila a oeste) → `gerado/terrain_path.png`; `on_path(x, z)` na cena. Árvores
  saem num raio de ~3,5 m da trilha (filtradas **depois** do sorteio, para as outras não mudarem de lugar).
- Fumaça: `CPUParticles3D` em duas chaminés, textura radial por `GradientTexture2D`. Criado por código precisa de
  `restart()` para emitir. Transparente some atrás do `FilmFinish` (ver `docs/validacao-e-exportacao.md`): usar
  `render_priority = 127` (o FilmFinish usa 126).
- Luz das janelas: omni por janela acesa (térreo com alcance 6 m = poça no chão); 1 em cada 3 tremula como vela.
  Web: só as 4 mais baixas, sem sombra.

## Detalhes de vida (`_build_castle_life`)

- Bandeira: `PlaneMesh` 2,2×1,3 subdividido, shader `bandeira`, presa no mastro (Sculta (-5, -1, ~30)).
- Lampiões: `OmniLight3D` com sombra nas posições dos lampiões do Sculta, chama tremulando no `_process`.
- Hera: ver acima. Portão, ferragens, calhas: no `.sculta` (ver `docs/sculta.md`).

## Câmera

- Orbital: arrastar = girar, rodinha = zoom (8–220 m).
- **Cinemática** (padrão ao abrir): **tomada única** de 60 s (= um loop da trilha), sem cortes. `CINE_KEYS` mistura
  chaves de órbita `[t, yaw, pitch, distância, foco, fov]` e de olhar `[t, câmera, giro a partir do sol, inclinação, fov]`;
  todas viram posição da câmera + ponto olhado em mundo (`_cine_build`) e são interpoladas por Catmull-Rom no tempo real
  (velocidade contínua; só a partida sai do repouso). Trajeto: vale → portão com lampiões (22 s) → grua pela torre até
  o sol atrás das ameias (34 s; pitch −0,12, sol em yaw ≈ 0,66 e ~7°) → na altura das torres (30 m acima do topo)
  varre o horizonte passando pela torre e pelo sol (40–46 s) → recua até a silhueta e segue recuando enquanto anoitece
  (`CINE_DUSK` 44–60 s chama `set_dusk()` do preset). Câmera alta demais perde o castelo (fica íngreme); baixa demais na
  floresta fica preta. Balanço leve de câmera na mão; desfoque acompanha o castelo e zera à noite (apagava as estrelas).
  `--cine-t=` / `?t=` em segundos reais (0–60). **C** reinicia cinemática e trilha juntas; clique ou rodinha assume a
  câmera de onde ela estiver (o estado orbital é derivado da trajetória, sem salto).

## Outros

- Luzes de vilarejo ao longe: MultiMesh de esferas emissivas.
- Holofotes: 5 `SpotLight3D` quentes de baixo para cima (ver `docs/ambiente-e-luz.md`).
