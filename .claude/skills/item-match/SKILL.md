---
name: item-match
description: Use when a scene built from a reference image has to get closer to it, one piece at a time - after the blockout gate, for the hero piece first and then each item - or when the user asks to "match", "detail", "carve" or "fix" a specific piece (pedestal, statue, stela, frieze) against the reference. Runs the fixed stage order (primary form, secondary form, carving, material, light) with one numeric gate per stage, clay renders for the form stages, crop-pair review, the relief panel channel for carving and measured proportions for figures. Stops at a plateau instead of trying parameter variations.
model: opus
---

# Item contra a referência, por etapas

Regra-mãe: `.claude/rules/staged-match.md` (etapas, portões, platô). Esta skill é a ordem dos passos para **um
item**. Pré-requisitos: plano com portão de blockout aprovado (`tools/plan_blockout.py`, skill `image-to-plan`), cena
com um shot de referência (`reference` na cena ou o nome da vista na prancha) e arquivo `match` contendo o item em `items` (caixa em px da referência; figura
contra o céu também em `figures`).

## 0. Escolher o item e a etapa
- Primeira vez no projeto: a **peça-herói** (regra 2). Depois: maior área no quadro × pior número.
- Etapa = a primeira da tabela cujo portão o item não passa. Diga ao usuário: item, etapa, número atual, meta.
- Anote no `LEIAME.md` do projeto a tabela de métricas e metas (regra 4), se ainda não houver.

## 1. Rodada (repita até o portão da etapa passar)
1. **Uma mudança, um item.** Onde mexer, por etapa:
   | Etapa | Onde |
   |---|---|
   | 1. Forma primária | caixas do `plano.json` e gerador `modelos/<model>_gen.py`; figura: `joints`/`pose_scale` do `<figura>.body.json` pelos números do `figure_rows.py` |
   | 2. Forma secundária | gerador indicado por production; em figuras use `blender-director` e `anatomy-match` |
   | 3. Entalhe | `modelos/<painel>.relief.json` → `tools/relief_panel.py` (primeiro `source` do recorte da referência, depois `shapes`); vista ortogonal ≥ 150 px/m: `<painel>.trace.json` → `tools/relief_trace.py`; figura: `reliefs` do `blender_figure.py` |
   | 4. Material e cor | `shared/materials/<nome>.tres` (skill `add-material`), tint por `tools/match_color.py` |
   | 5. Luz e atmosfera | preset de clima (skill `new-climate-preset`) |
2. **Regenerar só o que mudou** (skill `regenerate`, sem `--bake` de GI antes da etapa 5) e renderizar:
   - etapas 1–3: `python tools/validate.py <p> --shots=<vista> --args="--clay" --tag=clay`
   - etapas 4–5: `python tools/validate.py <p> --shots=<vista>`
   Passe --config=<arquivo> para cenas alternativas. Com build --validate --clay --shots=<vista> aproveite a execução correspondente, sem repetir. Em segundo plano; nunca dois ao mesmo tempo. FPS só no fecho.
3. **Ler o número da etapa** na linha do item em `report.md` (tabelas "Match" e "Items"). Figura: também
   `python tools/figure_rows.py <ref> <render> --box <caixa de figures>`.
4. **Onde está a diferença:** `visual-reviewer` no modo `comparador` com **só** o PNG indicado em `artifacts.pairs[shot][item]` do result.json desta execução (em clay padrão, `build/validate/<p>/clay/reference_pairs/<item>_pair.png`),
   o nome do item e a etapa. Ele devolve diferenças por célula (A1–C3), sem nota. Confira no recorte antes de aceitar
   cada uma; diferença de outra etapa vai para a lista da etapa dela, não se corrige agora.
5. Registre a rodada numa linha na nota de sessão: mudança → número antes → depois (o hook do `validate.py` lembra).
   Aprendizado reutilizável vai para regra, skill e `docs/` antes da próxima mudança (regra 8 do `staged-match`).
6. Etapa 2 em clay sobre fundo liso (prancha de vistas): o match spec leva `"lines": "inner"` (sem contorno, limiar
   por item). Em cena externa, se a coluna do render no `<item>_pair.png` só tem contorno, o F1 não está medindo a
   forma interna (regra 4): não varie a forma de novo, leve ao usuário.
7. Antes de escrever geometria, leia a peça em **todas** as vistas (massas, inclinação, o que cobre o quê). Uma vista
   só engana (coroa do Hórus).
8. Platô na etapa 2 com silhueta do item boa (IoU ≥ 0,85) e F1 interno parado: em corpo MPFB use escultura direta e preserve anatomia. Em ornamentos elegíveis use relevo projetado
   (`tools/project_relief.py`, config `validate.<peca>_relief.json` com `--relief`), não outra rodada de forma.

## 2. Saídas
- **Portão passou** → próxima etapa do mesmo item (volte ao passo 0). Item com as etapas 1–4 passadas → próximo item.
- **Platô** (2 rodadas sem subir o número da etapa) → troque de alavanca pela lista da regra 5; 3ª sem ganho → pare e
  leve ao usuário o `<item>_pair.png`, os números e o que falta na pipeline. Na peça-herói isso vale antes de tocar
  no resto da cena.
- **Erro de etapa anterior apareceu** → volte a ela; os portões seguintes são refeitos.

## 3. Painel de relevo (etapa 3)
```
modelos/<painel>.relief.json     size, at, yaw, tilt, depth, source.quad (4 cantos do painel na referência, px)
python tools/relief_panel.py projetos/<p>/modelos/<painel>.relief.json --preview-only   # confere <out>.height.png
python tools/relief_panel.py projetos/<p>/modelos/<painel>.relief.json                  # -> gerado/<painel>_relief.glb
```
- A parede atrás continua no `.sculta` (lisa naquela face); o painel fica `offset` à frente.
- Cena: instanciar o `.glb` de `gerado/` na origem com `MaterialLibrary.apply`, **sem** `ArchDetail`.
- Registrar o comando em "Regenerar" do `LEIAME.md` (restrição 6).
- `quad` errado = entalhe deslocado: o "best move" do item no `report.md` diz quanto.

## 3b. Relevo projetado em superfície curva (etapa 3, figura com prancha de vistas)
```
modelos/<peca>.project.json      parts (in/out), context, views (image, turn), ppm, focus, pitch, depth, cell
python tools/project_relief.py projetos/<p>/modelos/<peca>.project.json --maps-only   # confere build/project_relief/<peca>/<vista>.height.png
python tools/project_relief.py projetos/<p>/modelos/<peca>.project.json               # -> gerado/<parte>_relief.glb (~1,5 min)
```
- Só com a etapa 2 do item aprovada: relevo sobre forma errada não sobe o número e suja a superfície.
- Cada vista imprime quantos vértices viu e a parcela que cai dentro da figura da referência: < 0,85 = a peça não
  está onde aquela vista mostra (volte à forma).
- Comece com `depth` 0,04–0,06 m; mais fundo que ~0,1 m deforma. Cena: carregar o `_relief.glb` no lugar da parte,
  sem `ArchDetail`; medir com e sem (no Hórus: flag `--relief`).

## 4. Fecho do item ou da sessão
`--bake` e `--full` uma vez, com textura; tabela de itens sem queda nos outros; skill `session-wrapup` com a linha de
cada rodada e o que ficou em platô.

## Evidência e recuperação

Use o caminho impresso por validate.py, inclusive com --config e --tag. Em pranchas use o nome real do shot. Salve o estado inicial e cada tentativa com `tools/iterations.py save` conforme `docs/workflows.md`. Compare uma métrica fixa por item, etapa, vista e câmera. Mantenha as demais vistas como controle. Regressão confirmada → simule a restauração da melhor versão, confira o escopo e aplique antes de regenerar. Preserve a regra de platô.
