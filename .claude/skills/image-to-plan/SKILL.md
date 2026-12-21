---
name: image-to-plan
description: Use when the user gives a reference image (photo, render, concept art) of an object, building or scene to turn into 3D - asks the desired realism level (default ultra-realistic, Octane-render look), fixes the camera first, writes projetos/<p>/modelos/<piece>.plano.md + .plano.json, checks geometry and camera with tools/plan_check.py and passes the blockout gate (tools/plan_blockout.py: plan boxes drawn over the reference) and runs up to 5 verification loops with the plan-verifier agent. Ends with one sub-plan per Sculta model. Plans only; modeling comes after (plan-to-model skill).
---

# Imagem → plano de criação 3D

Sai daqui um plano detalhado o bastante para modelar sem olhar a imagem. A skill **só planeja**: não mexe em
`.sculta`, cena nem materiais. O plano descreve o **alvo visual** completo; orçamento de triângulos/FPS não corta nada
aqui (isso fica para a modelagem e o agente `performance-meter`).

Dois arquivos, cada um com seu papel:
- `<peca>.plano.json`: **fonte da verdade da geometria**: câmera, régua, caixas das partes (tamanho, centro, z0, apoio,
  material, chanfro, caixa na imagem em px). Conferido por `tools/plan_check.py` (sem custo de tokens).
- `<peca>.plano.md`: o texto: ficha, materiais PBR, imperfeições, aparência, ordem de construção, cobertura,
  histórico. As tabelas de partes entre `<!-- parts:begin -->` e `<!-- parts:end -->` são **geradas** do JSON
  (`--write`); não edite à mão, edite o JSON. Detalhe fino (relevos, joias, signos) vai em linhas extras na §3 com
  ID filho (`P6.5.a`), sem caixa obrigatória.

## 1. Entrada
- A imagem precisa estar num **arquivo** (o verificador não vê imagens coladas). Se veio só colada, peça o caminho.
  Várias vistas são bem-vindas.
- Pergunte numa mensagem só o que faltar, em menu numerado:
  - **Nível de realismo** (padrão **4**): 1. Estilizado / low-poly · 2. Semi-realista · 3. Realista (jogo AAA) ·
    4. **Ultra-realista, look Octane render** (só desktop; regras em `.claude/rules/realismo-nivel-4.md`)
  - Projeto (`projetos/<p>/`; não existe → skill `new-project`, pode ficar só com a estrutura até a modelagem) e nome
    da peça (minúsculas, sem espaço, em inglês).

## 2. Referência com régua
```
copiar a imagem para projetos/<p>/modelos/<peca>.ref.<ext>
python tools/image_tiles.py projetos/<p>/modelos/<peca>.ref.<ext> --out=build/tiles/<peca>
python tools/canny_lines.py edges projetos/<p>/modelos/<peca>.ref.<ext> --out=build/tiles/<peca>/canny.png
python tools/control_maps.py mlsd projetos/<p>/modelos/<peca>.ref.<ext> --out=build/tiles/<peca>/mlsd.png
```
O mapa Canny (linhas da referência: contornos, entalhes, juntas, degraus) mostra o que o plano precisa listar como
geometria: toda linha nítida ali é aresta ou relevo que o modelo tem que ter.
Cada recorte tem margem com régua em **px da imagem original**; `full_grid.png` tem grade. Toda medida (no plano e
pelos verificadores) é lida nas réguas, nunca em px do recorte. Detalhe muito pequeno: `--grids=4` ou `5`.

## 3. Câmera e escala primeiro
1. Escolha **uma régua** (objeto de tamanho conhecido ou estimável: degrau ≈ 0,18–0,21 m, porta ≈ 2 m, pessoa 1,7 m) e
   registre em `ruler` no JSON e na §1 do md. Todos usam a mesma.
2. Estime a câmera: horizonte e ponto de fuga (onde as linhas paralelas ao chão convergem) dão altura do olho e
   inclinação; a régua dá a distância. Registre `camera` (posição, alvo, `fov_v` vertical em graus).
3. Escreva no JSON as **caixas das partes principais** (todo bloco que define silhueta), cada uma com `image_box`
   medido na régua. Partes simétricas: `mirror_x` + `image_box_mirror`.
4. `python tools/plan_check.py <json> --fit-camera`: ajusta a câmera às caixas. IoU médio < 0,5 ou várias partes fora:
   escala ou posições erradas; corrija e repita. Com o resultado bom, `--write` grava a câmera e as tabelas.
   Foto de produto, em que nem câmera nem medidas são conhecidas: fixe só a régua e ajuste câmera **e** tamanhos juntos
   por mínimos quadrados sobre arestas medidas em px. No `modular_sofa` a base foi de IoU 0,82 (reprovada) para 0,90,
   com erro de até ~8 px por aresta.
5. **Figuras** (estátua, pessoa, animal): uma caixa **por massa** (coroa, cabeça, tronco, cada braço, saia/pernas),
   nunca uma caixa só. Meça as proporções na referência e registre na §3 do md (cabeça+coroa, pescoço e ombros como
   fração da altura): `python tools/figure_rows.py <ref> --box x0,y0,x1,y1` (figura contra o céu; `--bg` para fundo
   liso). Corpo humano de biblioteca não tem proporção de colosso: o número medido é que manda.
6. **Portão de blockout** (obrigatório antes dos loops e de novo antes da entrega):
   `python tools/plan_blockout.py <json>` desenha as caixas pela câmera do plano sobre a referência
   (`build/blockout/<peca>/blockout.png`) e mede por modelo: IoU ≥ 0,85, topo contra o céu a ≤ 4% da altura, aviso de
   caixa grossa. **Abra o overlay**: caixa fora da figura, deslocada ou maior que ela se vê ali. Falhou → corrija
   posição/tamanho/câmera no JSON e repita; não siga para a escrita do plano com `GATE: FAIL`.

## 4. Escrever o plano
Copie [template.md](template.md) para `<peca>.plano.md` e preencha todas as seções na profundidade do nível (o que
cada nível exige está em `.claude/agents/plan-verifier.md`). Convenções:
- Metros, sistema do Sculta (Z-up, frente = `-y`, `at=` é o centro, `z0=` apoia a base). Todo apoio declarado
  (`rests_on`); peças que se tocam **sobrepõem** alguns cm (o Sculta não aceita só encostar).
- Material pelo **tipo de superfície** com nome da biblioteca (`docs/materiais.md`); sem equivalente: **material
  novo** (skill `add-material`).
- Luz e céu do "look" são referência de aparência; no Godot vêm dos presets `shared/`.
- Cena inteira (vários objetos): campo `model` em cada parte = um `.sculta` por modelo.

## 5. Loops de verificação (até 5)
Antes de **cada** loop: `python tools/plan_check.py <json>` sem erros (sobreposição, apoio, materiais) e
`python tools/plan_blockout.py <json>` com `GATE: PASS`. O agente fica só com o visual; passe a ele também
`build/blockout/<peca>/blockout.png`.

Para `n` = 1..5:
1. Chame o agente `plan-verifier` (**novo** a cada loop), passando só: imagens, `build/tiles/<peca>/`, os dois
   arquivos do plano, nível, `n` e o **modo**:
   - loop 1: `completo` (inventário inteiro);
   - loops 2+: `focado`, com a lista dos IDs e regiões (px) que mudaram desde o loop anterior. O agente confere a
     fundo só essas regiões e faz uma passada rápida no resto (só lacunas altas).
   Modelo: loop 1 herda o da sessão (inventário visual fino); loops focados com `model: "sonnet"`. Nunca Haiku
   (visão fina). Não passe sua opinião nem o que você acha que falta. Se o tipo `plan-verifier` não existir na sessão (agente
   criado depois que ela abriu), use `general-purpose` mandando-o ler `.claude/agents/plan-verifier.md` e segui-lo à
   risca, só lendo arquivos.
2. Para cada lacuna: item que contradiz um loop anterior ou que muda escala/posição → confira você mesmo na régua e
   rode o `plan_check` (a medida decide, não o agente). Correta → JSON e/ou md + linha na cobertura. Discorda →
   "Fora do plano (decidido)" com o porquê. No nível 4 incorpore também as **baixas**.
3. Histórico: loop, modo, veredito, lacunas por severidade, o que entrou, o que ficou fora.
4. `VEREDITO: COMPLETO` → pare.

Depois do 5º loop ainda incompleto: pare e liste ao usuário o que sobrou.

## 6. Entrega
```
python tools/plan_blockout.py <json>          # GATE: PASS, senão o plano não está pronto
python tools/plan_check.py <json> --write --model-plans
```
- No plano geral, marque a **peça-herói** (o item com mais entalhe e forma orgânica no quadro): é o primeiro a ser
  levado até o fim (`.claude/rules/staged-match.md`, regra 2). Liste também os **painéis de relevo** (superfícies com
  glifos, frisos, relevos): cada um com os 4 cantos em px da referência, para `tools/relief_panel.py`.
- Próximo passo: skill `plan-to-model` (orquestra a modelagem inteira a partir do plano).
- Gera `modelos/<model>.plano.md` por modelo (`<model>.model.plano.md` quando o modelo tem o nome da peça, para não sobrescrever o plano geral) (partes do JSON + linhas da §3 e imperfeições do mesmo grupo): é a
  especificação para `sculta-part` / agente `sculta-modeler`, um modelo por vez (Sonnet; `model: "opus"` para modelo
  orgânico: estátua, rosto, mãos, animal).
- Copie o shot `reference` que o `plan_check` imprime para o `validate.json` do projeto quando a cena existir:
  `validate.py` grava `reference_<renderer>_vs_ref.png` (referência | render | mistura) para o `visual-reviewer` no
  modo `referência`.
- Resumo ao usuário: caminhos, nível, câmera, lacunas por loop, avisos restantes do `plan_check`, "Fora do plano".
