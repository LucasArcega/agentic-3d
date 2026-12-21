# Sofá modular

Sofá de cotelê carvão com pufe, cortina azul e tapete de retalhos, em estúdio, a partir de uma foto. Nível 4, só desktop.

## Arquivos
- `sofa.tscn`, `sofa.gd`: cena (câmera da foto, modelos, tapete em ladrilhos)
- `modelos/make_spec.py`: medidas; gera `modular_sofa.soft.json`, `build.json`, `tag.png` e `gerado/rug_map.png`
- `modelos/modular_sofa.plano.*`: plano e câmera; `modular_sofa.regions.json`: caixas de comparação
- `gerado/*.glb`: saída do `tools/blender_soft_goods.py`

De `shared/`: `studio_softbox.tscn`, `corduroy`, `curtain_fabric`, `rug_pile`, `painted_steel`, `microcement`.

## Regenerar
```
python projetos/modular_sofa/modelos/make_spec.py
python tools/build.py modular_sofa
python tools/validate.py modular_sofa
```

## Controles
Arrastar = girar; roda = zoom.

## Estado
Ver a nota mais recente em `sessoes/`.
