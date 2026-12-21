# Teste Flange

Cena de teste de física com o estúdio: flanges modeladas no Sculta caem sobre o chão do `shared/studio.tscn`, com
câmera orbitando devagar. Serve para conferir modelo Sculta → Godot, materiais metálicos e física.

## Build incremental

Na raiz, confira a sequência com `python tools/build.py teste_flange --dry-run`.
Exemplo de execução pelo manifesto `build.json` — `python tools/build.py teste_flange --changed --validate`.
Na primeira execução os alvos selecionados são gerados. Veja [dependências e recuperação](../../docs/workflows.md).

## Arquivos

| Caminho | O quê |
|---|---|
| `main.tscn` / `main.gd` | Cena (`extends SceneBase`): instancia o estúdio, solta 6 flanges com `RigidBody3D` e caixa de colisão |
| `modelos/flange.sculta` → `flange.glb` | Flange 4×2×0,4 com furo central e 4 furos de parafuso, material `brushed_steel` (cor do Sculta) |
| `validate.json` | Enquadramento "settled" (flanges já assentadas), orçamento 23 FPS / 200 mil tris na web |
| `sessoes/` | Histórico |

Usa de `shared/`: `studio.tscn` (céu, sol, chão), `SceneBase`.

## Regenerar

```
npx -y sculta-3d eval --scene --out projetos/teste_flange/modelos/flange.glb projetos/teste_flange/modelos/flange.sculta
python tools/validate.py teste_flange [--full]   # prints desktop+web (semente fixa nos prints)
```

## Controles

Espaço = soltar mais flanges · R = recomeçar · arrastar = orbitar (para a rotação automática) · roda = zoom ·
M = música (sem trilha aqui).

## Estado

Funciona no desktop e na web. Sem `FilmFinish` (`film_finish = false`) e resolução web cheia.
`brushed_steel` não existe na biblioteca: a peça usa a cor do Sculta (para textura, skill `add-material`).
