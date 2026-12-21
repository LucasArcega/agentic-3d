---
name: plan-to-model
description: Build a verified 3D plan with per-model Sculta or Blender backends, assemble the Godot scene and match the hero item before the remaining pieces.
model: opus
---

# Plano → modelo e cena

A sessão decide a ordem e o aceite. Leia as caixas e a câmera no JSON, a aparência no plano geral e o contrato nos sub-planos. Em planos antigos sem production, confirme a técnica pelos arquivos reais antes de assumir Sculta. Use `blender-director` para atualizar o plano quando necessário.

A ordem e os portões vêm de `.claude/rules/staged-match.md`: blockout → forma primária → forma secundária → entalhe →
material e cor → luz → quadro inteiro. Esta skill leva a **cena inteira até a forma primária** e a **peça-herói até o
fim**; o resto item a item pela skill `item-match`.

## 0. Entrada e conferência do plano
0. `python tools/plan_blockout.py <json>` com `GATE: PASS` e sem aviso de caixa grossa. Falhou → skill
   `image-to-plan` (§3): não se modela sobre plano que não cai na referência.
1. Caminho do `<peca>.plano.json`. Rode `python tools/plan_check.py <json>`: **erro** (apoio, sobreposição,
   material sem definição) → volte à skill `image-to-plan`; avisos ficam listados para o fim.
2. Sub-planos desatualizados ou ausentes (`modelos/<model>.plano.md` mais velho que o JSON) →
   `python tools/plan_check.py <json> --write --model-plans`.

## 1. Inventário (mostre ao usuário em uma tabela, depois siga)
- **Cena**: `projetos/<p>/<cena>.tscn/.gd` e `validate.json` existem?
- **Clima**: o "look" do plano (§ aparência e luz) tem preset em `shared/outdoor_<clima>.tscn`?
- **Materiais**: cada chave de `materials` e `terrain` do JSON tem `shared/materials/<nome>.tres`?
- **Modelos**: para cada modelo confira fonte, dependências e saída pela tabela de produção e pelo manifesto.
- **Relevo**: o plano pede terreno gerado (`terrain`)? Já existe em `projetos/<p>/gerado/`?

## 2. Base (sequencial, na sessão)
Ordem: `snapshot` (só se a cena já tem visual a preservar) → `new-project` (cena, `validate.json`, LEIAME) →
`new-climate-preset` → `add-material` para cada material faltante → relevo (`tools/gen_terrain.py`) se pedido.
Essas skills mexem em arquivos compartilhados (`MaterialLibrary`, listas de materiais): não paralelize.

## 3. Modelagem (despacho)
Nesta passada cada modelo sai na **forma primária**: massas, silhueta, proporção. Nada de glifo, lasca, prega fina ou
relevo: isso é das etapas 2–3, um item por vez, e peça CSG de entalhe feita agora é jogada fora depois.
1. Siga depends_on (dados) e rests_on (apoio). Crie ou atualize o alvo no build.json. Só paralelize fontes independentes com autorização e arquivos distintos.
2. Para Sculta use `sculta-part` ou `sculta-modeler` com o sub-plano e o plano geral. Guarde geradores em modelos/. Exija compilação sem ERR.
3. Para figuras use `blender-director` e `anatomy-match`. Verifique a procedência das bases. Gere corpo antes das roupas, cabeça antes do ajuste dos acessórios. Para todos os caminhos registre AABB, triângulos e simplificações. Preserve coordenadas globais em metros, Z acima, frente −Y.
4. **Aceite**: compare cada AABB com `size`/`at`/`z0` do JSON. Tolerância: 5% no tamanho, 0,1 m na posição,
   apoio sem vão. Fora disso ou detalhe da §3 faltando → `SendMessage` ao **mesmo** agente com a lista exata (ele tem o
   contexto). Até 3 voltas por modelo; depois, decida (simplificar e anotar em "Fora do plano" ou modelar você mesmo).
   Caixa certa não basta: confira também no shot `reference` (câmera baixa esconde o que fica atrás, como um rosto
   1 m atrás do peito).

## 4. Montar a cena
- No `_build()` do script: cada `.glb` instanciado na origem, `ArchDetail.process(no)` e `MaterialLibrary.apply(no)`;
  preset de clima instanciado; nada de luz, céu ou chão na cena.
- Câmera: o `plan_check` imprime o shot `reference` (`--cam=yaw,pitch,dist,fx,fy,fz`, `--fov=`, `resolution`, `ref`);
  copie para o `validate.json`, mais um enquadramento de perto do elemento principal.

## 5. Portão da forma primária (cena inteira, em clay)
1. Skill `asset-build` para os alvos da cena, import 2×; **sem** `--bake` de GI ainda.
2. `<peca>.regions.json` com `figures`, `regions` e `items` (uma caixa por peça, px da referência).
3. `python tools/validate.py <p> --shots=reference --args="--clay" --tag=clay`. Portão por item: figura IoU ≥ 0,85
   e razões do `tools/figure_rows.py` entre 0,9 e 1,1; demais itens "best move" ≤ 3 px. Corrija **no plano e no
   gerador** (não com escala na cena), um item por vez, até 3 rodadas por item.

## 5b. Peça-herói, depois o resto
1. Skill `item-match` na peça-herói marcada no plano: etapas 2 → 3 → 4, sozinha. Os outros itens ficam como estão.
2. Passou → mostre ao usuário o PNG de `artifacts.pairs[shot][heroi]` no result.json atual e os números, e siga com `item-match` nos demais
   itens por área × erro. Platô na peça-herói → **pare**: é o teto da pipeline, decide-se antes do resto.
3. Com todos os itens na etapa 4: etapa 5 (preset de clima, `--bake` onde suportado) e etapa 6 (quadro inteiro).
4. `visual-reviewer`: modo `comparador` por item durante as etapas; o portão do nível 4 (3 revisores, maioria por
   item) só na etapa 6 de projeto `photo`.

## 6. Desempenho
No nível 4 meça apenas desktop e omita a web também na entrega. Nos demais perfis aplique a regra web abaixo.
O plano não tem orçamento; o corte acontece aqui. `performance-meter` com `--full` (desktop 24 FPS, web 24+ em GPU
integrada). Cortes vão para o perfil `WEB` da cena antes de simplificar o modelo do desktop.

## 7. Entrega
- `LEIAME.md` do projeto: arquivos, comandos de regeneração exatos, estado; `CLAUDE.md` ("Projetos hoje") se mudou.
- Skill `session-wrapup`: o que foi modelado, voltas de aceite por modelo, etapa e número de cada item, o que ficou
  em platô, avisos do `plan_check`.
- Resumo ao usuário: modelos (com modelo de IA usado e voltas), prints dos renderizadores aplicáveis com a comparação à referência, FPS,
  o que ficou fora do plano.
