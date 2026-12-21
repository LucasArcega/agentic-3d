# Dracula's Castle

Castelo gótico no alto de um morro, ao anoitecer roxo com sol amarelado e nuvens, cercado por floresta de
pinheiros; câmera cinematográfica que se aproxima do vale até o portão. Cena principal do repositório. **Nível de realismo 4 (só desktop)** desde 2026-12-10: a versão web fica congelada na última exportação.

## Build incremental

Na raiz, confira a sequência com `python tools/build.py draculas_castle --dry-run`.
Exemplo de execução pelo manifesto `build.json` — `python tools/build.py draculas_castle --changed --validate`.
Na primeira execução os alvos selecionados são gerados. Veja [dependências e recuperação](../../docs/workflows.md).

## Arquivos

| Caminho | O quê |
|---|---|
| `castelo.tscn` / `castelo.gd` | Cena: relevo, castelo, vida (bandeira, lampiões, hera), floresta, rochas, vegetação, holofotes, GI, cinemática, perfil `WEB` |
| `modelos/castelo.sculta` → `castelo.glb` | Modelo do castelo (topo inspirado no Castelo de Bran; backup anterior em `castelo_antes_bran.*.bak`) |
| `gerado/terrain.bin`, `terrain_flow.png` | Relevo com erosão e mapa de escoamento |
| `gerado/castelo_gi.res` | Cache do VoxelGI (só desktop; fora da exportação web) |
| `audio/tema_gotico_v1.mp3` | Trilha em loop (ElevenLabs Music, 60 s, −6 dB); v2 é alternativa fora da web. Origem/prompt em `audio/ORIGEM.md` |
| `sessoes/` | Histórico de decisões, aprendizados e pendências |

Usa de `shared/`: `outdoor_dusk_purple.tscn` (céu/sol/névoa), `MaterialLibrary`, `ArchDetail`, `TerrainData`,
`PineBuilder`, `GroundCover`, `FilmFinish`; pedras simplificadas em `assets/generated/rocks_*.res`.

## Regenerar

```
npx -y sculta-3d eval --scene --out projetos/draculas_castle/modelos/castelo.glb projetos/draculas_castle/modelos/castelo.sculta
python tools/gen_terrain.py --out projetos/draculas_castle/gerado
python tools/validate.py draculas_castle [--full] [--bake]   # nível 4: prints só do desktop, orçamento de imagem, FPS
python tools/validate.py draculas_castle --bake   # depois de mudar modelo ou relevo (GI + oclusão castelo_ao.res; janela oculta)
python tools/gen_path.py --dir projetos/draculas_castle/gerado --from=13.5,7.9 --to=-125,-80 --avoid=-13,-11,21,6.8
godot_console --headless --path . --export-release "Web" build/web/index.html
powershell -ExecutionPolicy Bypass -File tools/gravar_video.ps1   # build/video/castelo.mp4 (60 s, 1080p, com trilha)
```

## Controles

C reinicia a cinemática; clique/rodinha assume a câmera (arrastar gira, rodinha aproxima). M liga/desliga a música
(na web o som só começa depois do primeiro clique ou tecla, regra do navegador).
Prints: `-- --cine-t=29` (segundos do ciclo de 60 s), `-- --cam=yaw,pitch,dist[,fx,fy,fz]`, `-- --mute` (abre sem música).

## Estado

Desktop 24 FPS (RTX 3060); web 30 FPS na Intel Iris Xe com o perfil `WEB`. Trilha gótica com
violino (v1) tocando em loop desde 2026-12-09. Cinemática de 60 s em tomada única (aproximação → grua em contraluz →
varredura do horizonte nas torres → recuo enquanto anoitece), no compasso do loop da trilha; C reinicia os dois.
