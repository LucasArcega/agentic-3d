---
name: plan-to-model
description: Use when a creation plan from image-to-plan (projetos/<p>/modelos/<piece>.plano.json + sub-plans) is ready to become 3D - Opus orchestrates - checks what is missing (scene, climate preset, materials), builds it, dispatches one sculta-modeler per sub-plan (Sonnet, Opus for organic models), checks each model against the plan boxes, assembles the scene with the plan camera, regenerates, validates against the reference and loops fixes. Also when the user asks to "model the plan" or "start modeling" a planned project.
model: opus
---

# Plano → modelo e cena

A skill **orquestra**: quem modela é o agente `sculta-modeler`; quem decide é a sessão, no **Opus** (campo `model`
acima). Decisões de ordem, de aceite e de correção nunca vão para um subagente. O plano é a especificação:
`<peca>.plano.json` manda na geometria (caixas, câmera), `<peca>.plano.md` na aparência, e cada
`<model>.plano.md` é o pedido de um `.sculta`.

Modelo por tarefa (regra do `CLAUDE.md`):

| Trabalho | Quem | Modelo |
|---|---|---|
| Orquestrar, aceitar, decidir correções, montar a cena | sessão | Opus |
| Modelo de arquitetura/rocha/pavimento | `sculta-modeler` | Sonnet |
| Modelo orgânico (estátua, rosto, mãos, animal) | `sculta-modeler` | `model: "opus"` |
| Cadeia de regeneração (eval, import, GI/AO) | `general-purpose` (skill `regenerate`) | Haiku |
| Revisão dos prints contra a referência | `visual-reviewer`, modo `referência` | Sonnet |
| FPS e triângulos, propor cortes | `performance-meter` | Sonnet |

## 0. Entrada e conferência do plano
1. Caminho do `<peca>.plano.json`. Rode `python tools/plan_check.py <json>`: **erro** (apoio, sobreposição,
   material sem definição) → volte à skill `image-to-plan`; avisos ficam listados para o fim.
2. Sub-planos desatualizados ou ausentes (`modelos/<model>.plano.md` mais velho que o JSON) →
   `python tools/plan_check.py <json> --write --model-plans`.

## 1. Inventário (mostre ao usuário em uma tabela, depois siga)
- **Cena**: `projetos/<p>/<cena>.tscn/.gd` e `validate.json` existem?
- **Clima**: o "look" do plano (§ aparência e luz) tem preset em `shared/outdoor_<clima>.tscn`?
- **Materiais**: cada chave de `materials` e `terrain` do JSON tem `shared/materials/<nome>.tres`?
- **Modelos**: para cada `model` do JSON, `.sculta` e `.glb` existem e compilam?
- **Relevo**: o plano pede terreno gerado (`terrain`)? Já existe em `projetos/<p>/gerado/`?

## 2. Base (sequencial, na sessão)
Ordem: `snapshot` (só se a cena já tem visual a preservar) → `new-project` (cena, `validate.json`, LEIAME) →
`new-climate-preset` → `add-material` para cada material faltante → relevo (`tools/gen_terrain.py`) se pedido.
Essas skills mexem em arquivos compartilhados (`MaterialLibrary`, listas de materiais): não paralelize.

## 3. Modelagem (despacho)
1. **Ordem**: pelo `rests_on` (quem apoia vem antes) e pela "ordem de construção" do plano geral. Modelos sem
   dependência entre si podem ir **juntos**, até 4 agentes por mensagem (cada um escreve só o seu `.sculta`).
2. **Orgânico?** Se alguma parte do modelo tem forma ou chanfro `orgânico`, ou o modelo é figura/animal →
   `model: "opus"`; senão o padrão do agente (Sonnet).
3. **Pedido ao `sculta-modeler`** (só isto, sem sua opinião sobre como modelar):
   - sub-plano `modelos/<model>.plano.md` e plano geral `<peca>.plano.md` (materiais, imperfeições, aparência);
   - saída `modelos/<model>.sculta` → `modelos/<model>.glb`, compilando sem `ERR`;
   - coordenadas do plano (globais, Sculta Z-up, frente `-y`): o modelo fica na posição do plano, a cena instancia na
     origem;
   - devolver: caixa (AABB) de cada parte medida no `.glb` (`sculta inspect`), triângulos, o que ficou simplificado.
4. **Aceite (Opus)**: compare cada AABB com `size`/`at`/`z0` do JSON. Tolerância: 5% no tamanho, 0,1 m na posição,
   apoio sem vão. Fora disso ou detalhe da §3 faltando → `SendMessage` ao **mesmo** agente com a lista exata (ele tem o
   contexto). Até 3 voltas por modelo; depois, decida (simplificar e anotar em "Fora do plano" ou modelar você mesmo).

## 4. Montar a cena
- No `_build()` do script: cada `.glb` instanciado na origem, `ArchDetail.process(no)` e `MaterialLibrary.apply(no)`;
  preset de clima instanciado; nada de luz, céu ou chão na cena.
- Câmera: o `plan_check` imprime o shot `reference` (`--cam=yaw,pitch,dist,fx,fy,fz`, `--fov=`, `resolution`, `ref`);
  copie para o `validate.json`, mais um enquadramento de perto do elemento principal.

## 5. Regenerar, validar, corrigir (até 3 rodadas)
1. Skill `regenerate` (cadeia no Haiku): eval de todos os modelos, import 2×, GI/AO.
2. Skill `validate`: lê `reference_<renderer>_vs_ref.png` (referência | render | mistura) do desktop e da web.
3. `visual-reviewer` no modo `referência` só com os PNGs e o "look" do plano: devolve divergências separando
   **modelo** (silhueta, proporção, posição) de **luz/material**.
4. Opus classifica cada divergência: modelo → `SendMessage` ao `sculta-modeler` daquele modelo; material → ajuste na
   biblioteca (`add-material`/`.tres`); luz → preset de clima; câmera → `plan_check --fit-camera` só se o plano
   errou. Volte ao passo 1 só com o que mudou.

## 6. Desempenho
O plano não tem orçamento; o corte acontece aqui. `performance-meter` com `--full` (desktop 24 FPS, web 24+ em GPU
integrada). Cortes vão para o perfil `WEB` da cena antes de simplificar o modelo do desktop.

## 7. Entrega
- `LEIAME.md` do projeto: arquivos, comandos de regeneração exatos, estado; `CLAUDE.md` ("Projetos hoje") se mudou.
- Skill `session-wrapup`: o que foi modelado, voltas de aceite por modelo, divergências que ficaram, avisos do
  `plan_check`.
- Resumo ao usuário: modelos (com modelo de IA usado e voltas), prints desktop/web com a comparação à referência, FPS,
  o que ficou fora do plano.
