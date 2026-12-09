# 2026-12-09: realismo do castelo (análise crítica, 7 itens)

Snapshot antes: `shared/presets/topo_bran/` (+ `modelos/castelo_topo_bran.glb.bak`).

## Feito
1. **Base:** afloramentos de rocha irregulares (gerados por script) abraçando o pé das paredes; taludes passaram para
   `pedra` (soco de pedra sob o reboco); 3 contrafortes nos fundos; degraus no portão.
2. **Envelhecimento** (shader `triplanar_relevo`): reboco descascado mostrando a alvenaria, escorridos sob janelas
   (máscara por vértice no `ArchDetail`), faixa de fuligem sob beirais, sujeira/escuro nos cantos.
3. **Janelas:** molduras de cantaria (arco + ombreiras), venezianas abertas e fechadas, grades no térreo, seteiras no
   donjon, 8 janelas novas nos fundos com tamanhos/alturas irregulares (a parede dos fundos era lisa).
4. **Telhados:** testeiras sob a borda das águas, guarda-pós nas empenas, espigões no mirante.
5. **Quinas/oclusão:** `shared/ao_volume.gd` (textura 3D por raios, cache `gerado/castelo_ao.res`).
6. **Vida:** trilha de terra até a vila (`tools/gen_path.py`), fumaça em duas chaminés, lenha no portão, carroça.
7. **Luz:** poças de luz no chão vindas das janelas do térreo, algumas tremulando; 4 na web.

## Aprendizados
- `FilmFinish` cobre a passada transparente: `render_priority = 127` (FilmFinish agora 126). Alpha hash vira opaco na web.
- `CPUParticles3D` criado por código só emite após `restart()`.
- A* com custo `1 + 400·inclinação²` dá trilha em curvas de nível; argumentos negativos: `--to=-125,-80`.
- Carroça no caminho da câmera da cinemática: conferir quadros (`--cine-t`) ao pôr adereços perto do portão.

## Medições
Desktop 1080p: 24,1 FPS (1% lento ~22,5) em t=22/34/50, GPU 30 ms no pior trecho. Web: 581 mil tris, console limpo.
Abertura sem recálculo ~4 s (headless).

## Pendências
- Regerar o vídeo com o castelo novo.
- FPS da web numa GPU integrada com o painel visível.
