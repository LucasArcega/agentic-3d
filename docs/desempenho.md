# Desempenho

Meta: **24 FPS** travados no desktop (`application/run/max_fps=24`, visual de cinema) e 24+ na web, inclusive em GPU
integrada. Notebooks com duas placas entregam a **Intel** ao navegador por padrão (o desktop usa a NVIDIA): a web
precisa caber nela. Para o navegador usar a dedicada: Windows → Sistema → Tela → Gráficos → navegador → Alto desempenho.

Na web o limite fica desligado (`run/max_fps.web=0`): com a tela a 165 Hz o limitador de quadros do Godot web derruba
para 4–6 FPS (sem ele, 30 estáveis na Intel). A cinemática anda por tempo, então a velocidade não muda.

**Peça isolada** (estátua ou objeto sozinho, `validate.<peca>.json`) não tem meta de FPS: sem `bench` nem `fps_min` no arquivo e sem
`--full`. Meça quando a peça entrar na cena do projeto.

## Medir

| Onde | Como |
|---|---|
| Triângulos por objeto | `G --path . [--rendering-method gl_compatibility] -- --tris` (lista os maiores) |
| Desktop | `G --path . --disable-vsync --resolution 1920x1080 -- --bench=6 --cine-t=22 [--no=sdfgi,trees,...]` (FPS, 1% lento, GPU ms, prims). Sem `--disable-vsync`, com a tela apagada, toda cena fica em ~6,5 FPS |
| Web | `http://localhost:8060/?t=9&fps=0` e ler `window.godotFps` / `window.godotPerf` no console (`t` congela a cinemática em segundos do ciclo de 60 s, `fps=0` tira o limite, `no=` desliga recursos) |

Chaves de `no=` / `--no=` (`shared/screenshot.gd`): `sdfgi ssao ssil volfog glow sky msaa taa dof voxelgi fogvol relief
grass trees treeshadow shadows sun spots omni film half scale60 lowres lowres50`.

Cuidados ao medir: desligar recurso com a cena rodando recompila shaders (engasga alguns segundos; espere ~20 s);
na web com vsync de 60 Hz o FPS cai em degraus (60/30/20/15): quadro de 45 ms aparece como 15.
No desktop, `--bench` com a janela oculta e sincronia vertical pode marcar 6–7 FPS com a GPU quase parada (quadro muito maior que
`gpu` + `cpu_render`). Meça no mesmo momento uma cena de FPS conhecido e repita com `--disable-vsync` antes de cortar algo.
`Performance.TIME_PROCESS` é o tempo do quadro inteiro, não só dos scripts.

## Perfil WEB (`var WEB` em `projetos/draculas_castle/castelo.gd` + `shared/outdoor_preset.gd`)

| Corte | Desktop | Web | Por quê |
|---|---|---|---|
| Resolução | nativa | **70% da janela** (`content_scale_mode = VIEWPORT`) | `scaling_3d_scale` **não tem efeito** no Compatibility; foi o maior ganho (15 → 30 FPS) |
| Pinheiros | 2200, 15 verticilos | 550, 9 verticilos, sem sombra, tom ×0,55 | cartões com recorte por alfa = muita sobreposição de pixels |
| Capim/samambaia | raio 170 m | raio 90 m, densidade ×0,3 | idem |
| Pedras grandes | glTF original | `rocks_mid.res` (2 mil tris) | |
| Pedrinhas | `rocks_low.res` (400 tris) | idem | o glTF tem até 16,5 mil tris por pedra: 220 pedrinhas = 3,6 M tris |
| Relevo | 513² (524 mil tris) | `build_mesh(2)` (131 mil) | |
| Castelo (`ArchDetail.edge_scale`) | 1 | 2 (~1/4 dos tris) | |
| Luzes das janelas | OmniLight por janela | nenhuma (só o emissivo) | |
| Sombras de spot/omni | sim | não | cada sombra redesenha a cena |
| Sombra do sol | 4 cascatas, 250 m | 2 cascatas, 220 m (abaixo de ~200 m as encostas distantes ficam claras) | |
| Relevo (parallax) | 14 passos | 6 | |
| Terreno | anti-repetição | `lite` (1 amostra) | |
| Céu | 6 oitavas, radiance em tempo real | 3 oitavas, radiance calculada 1× | |
| MSAA | 4x | desligado (`msaa_3d.web=0`) | |

Resultado (Intel Iris Xe, 1117×838): 1,8 → **24 FPS** estáveis na cinemática; engasgos curtos quando objetos/luzes novos
entram em cena pela primeira vez (compilação de shader).

## Regras práticas

- Modelo do Poly Haven: conferir triângulos (`--tris`) e usar versão simplificada para instâncias repetidas
  (`tools/gen_rock_lods.gd` como modelo). Os LODs automáticos do import não estavam reduzindo nada nesta cena.
- Muitas instâncias = MultiMesh; vegetação rasteira com `visibility_range_end`.
- Luz com sombra custa um passe da cena inteira (omni = até 6): use só onde aparece.
- Ao adicionar algo pesado: medir desktop e web antes/depois e, se preciso, um corte no perfil WEB.
