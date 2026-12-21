# Print Parts

Peças funcionais para impressão 3D (Bambu Lab A1, PLA/PETG), feitas no Sculta em milímetros e conferidas medida a
medida por `tools/print_check.py`. Não há cena Godot: a saída é `.3mf`/`.stl`. Fluxo: skill `print-part`;
conhecimento: `docs/impressao-3d.md`.

## Build incremental

Na raiz, confira a sequência com `python tools/build.py print_parts --dry-run`.
Exemplo de execução pelo manifesto `build.json` — `python tools/build.py print_parts --target shaft_bracket`.
Na primeira execução os alvos selecionados são gerados. Veja [dependências e recuperação](../../docs/workflows.md).

## Peças

| Peça | Material | O quê | Estado |
|---|---|---|---|
| `modelos/shaft_bracket` | PETG | Suporte para eixo de 8 mm (desliza) preso por 2 parafusos M4 a 38 mm | Exemplo; 0 erros, não impresso |

Cada peça: `modelos/<peca>.spec.json` (medidas), `modelos/<peca>.sculta` (modelo), `modelos/print/` (gerado:
`.3mf`, `.stl`, `.svg`, `.png`, `.report.md`, cupom).

Usa de `shared/`: `print_profiles/bambu_a1.json` (folgas e compensação por material), `print_profiles/hardware_iso.json`.

## Regenerar

```
python tools/print_check.py projetos/print_parts/modelos/<peca>.spec.json --targets   # diâmetros a modelar
python tools/print_check.py projetos/print_parts/modelos/<peca>.spec.json             # conferir e exportar
python tools/print_check.py projetos/print_parts/modelos/<peca>.spec.json --coupon    # cupom de ajuste
```

## Estado

Perfil da A1 com valores típicos, **não calibrado** (`calibrated: false`): imprimir um cupom em PLA e um em PETG.
