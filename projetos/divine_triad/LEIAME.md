# Divine Triad (Tríade Divina no Templo do Deserto)

Templo egípcio em ruína no deserto: terraço com relevos, escadaria, três colossos de arenito (Hórus, busto de Osíris
sobre pedestal, Ísis-Hathor), avenida processional com estelas, dunas e mesas ao fundo. Alvo: ultra-realista.

## Arquivos

| Caminho | O quê |
|---|---|
| `modelos/divine_triad_temple.ref.png` | Imagem de referência |
| `modelos/divine_triad_temple.plano.md` | Plano de criação detalhado (skill `image-to-plan`): partes, medidas, materiais, imperfeições, ordem de construção |
| `modelos/divine_triad_temple.plano.json` | Câmera ajustada e caixas das peças principais (conferidas por `tools/plan_check.py`) |
| `modelos/<modelo>.plano.md` | Sub-plano por modelo Sculta (terrace, anubis_jackal, central_pedestal, osiris_bust, horus_colossus, isis_colossus, avenue, rocks), gerado; não editar |
| `gerado/` | (vazio) relevo das dunas, quando houver |
| `sessoes/` | Histórico |

## Regenerar

```
python tools/image_tiles.py projetos/divine_triad/modelos/divine_triad_temple.ref.png --out=build/tiles/divine_triad_temple
python tools/plan_check.py projetos/divine_triad/modelos/divine_triad_temple.plano.json --write --model-plans
```

## Estado

Só o plano. Falta: cena (`SceneBase` + preset novo `shared/outdoor_desert_noon.tscn`), materiais novos
(`sandstone`, `paving`, `sand`, `rock_desert`), modelos Sculta na ordem da seção 8 do plano, `validate.json`.
