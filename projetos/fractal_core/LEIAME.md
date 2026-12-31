# Fractal Core

A capa "Fractal Core – Post Mortem" como espaço 3D para explorar. Nível 4, só desktop.

## Arquivos
- `fractal_core.tscn`, `fractal_core.gd`: cena, câmera da capa, esferas em fluxo, voo
- `modelos/fractal_core_gen.py`: contornos medidos na capa → `gerado/*.glb`; `fractal_core.plano.md`: plano
- `modelos/fractal_core.regions.json`: caixas de comparação por peça; `fractal_core.material.json`: caixas de cor do núcleo;
  `fractal_core.frame.json`: caixas do quadro inteiro
- `gerado/veil.png`, `veil_far.png`: luz das folhas de vidro e do véu distante, tiradas da capa
- `validate.look.json`: os mesmos shots sem mapas de linhas (segundos em vez de minutos), para calibrar
- `modelos/fractal_core.movimento.md`: plano de movimento (articulações, ritmo, etapas; nada implementado);
  `fractal_core_clearance.py`: folga entre as peças do núcleo ao girar
- Capa fora do git, necessária para regenerar: `assets/external/fractal_core/cover.png` (ver `ORIGEM.md`)

De `shared/`: `void_cold.tscn`, materiais `fibre_skin`, `fibre_dark`, `pearl` e `mantle` (`fibre.gdshader`), `glass_shard`,
`glass_blade` e `veil_back` (`veil_glass.gdshader`), `light_flare` e `light_mist` (`light_flare.gdshader`), `bead`.

## Regenerar
```
python tools/build.py fractal_core
python tools/validate.py fractal_core
```
Mais rápido, em paralelo depois de uma rodada com importação: `--skip-import --shots=form --tag=a` e
`--skip-import --shots=reference,core_quarter,side --tag=b`. Um modelo só: `python projetos/fractal_core/modelos/fractal_core_gen.py shards`.

## Controles
Arrastar = girar; roda = zoom; WASD e Q/E = voar; 1 = capa, 2 = núcleo, 3 = lado.

## Métricas (congeladas)
F1 de linhas por item no shot `form` (`--clay`, sem brilho nem bruma); ΔE por região a partir da etapa 4.

## Estado
Quadro inteiro com material e luz, ΔE dentro da meta nas 13 caixas, 24 FPS; portão de linhas em argila ainda aberto. As costas
do núcleo e o acabamento das lâminas faltam. Ver a nota mais recente em `sessoes/`.
