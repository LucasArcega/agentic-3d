---
name: image-to-plan
description: Use when the user gives a reference image (photo, render, concept art) of an object or building to turn into a 3D piece - asks the desired realism level (default ultra-realistic, Octane-render look), writes a detailed creation plan projetos/<p>/modelos/<piece>.plano.md and runs up to 5 verification loops with the plan-verifier agent until every visible detail is in the plan. Plans only; modeling comes after (sculta-part).
---

# Imagem → plano de criação da peça 3D

Sai daqui um `plano.md` detalhado o bastante para modelar a peça sem olhar a imagem. A skill **só planeja**: não
mexe em `.sculta`, cena nem materiais. O plano descreve o **alvo visual** completo; orçamento de triângulos/FPS não
corta nada aqui (isso fica para a modelagem e o agente `performance-meter`).

## 1. Entrada
- A imagem precisa estar num **arquivo** (o agente verificador não vê imagens coladas no chat). Se veio só colada,
  peça o caminho do arquivo. Várias imagens (vistas diferentes) são bem-vindas: todas viram referência.
- Pergunte numa mensagem só o que faltar, em menu numerado:
  - **Nível de realismo** (padrão **4**, se o usuário não escolher):
    1. Estilizado / low-poly · 2. Semi-realista · 3. Realista (jogo AAA) · 4. **Ultra-realista, look Octane render**
  - Projeto (`projetos/<p>/`; não existe → skill `new-project`) e nome da peça (minúsculas, sem espaço, em inglês
    para arquivos novos).
- Se a imagem não mostra escala, estime pelo tipo de objeto e registre a suposição no plano.

## 2. Preparar a referência
```
copiar a imagem para projetos/<p>/modelos/<peca>.ref.<ext>   (várias: <peca>.ref1.<ext>, <peca>.ref2.<ext>...)
python tools/image_tiles.py projetos/<p>/modelos/<peca>.ref.<ext> --out=build/tiles/<peca>
```
Gera `full.png`, recortes 2×2 e 3×3 ampliados com sobreposição e `index.md` (região de cada recorte). Para detalhe
muito pequeno, rode de novo com `--grids=4` ou `--grids=5`.

## 3. Escrever o plano
1. Leia `full.png` e **cada** recorte. Inventário por região antes de escrever.
2. Escreva `projetos/<p>/modelos/<peca>.plano.md` a partir de [template.md](template.md), em pt-BR, preenchendo todas
   as seções na profundidade do nível escolhido (o que cada nível exige está em `.claude/agents/plan-verifier.md`).
3. Convenções da pipeline que o plano já segue:
   - Coordenadas e medidas em **metros** no sistema do Sculta (Z-up, frente = `-y`, `at=` é o centro, `z0=` apoia a base).
   - Material pelo **tipo de superfície** com nome da biblioteca (`pedra`, `reboco`, `cantaria`, `telha`, `rocha`,
     `madeira`, `metal`, `janela`... ver `docs/materiais.md`). Sem equivalente: marcar **material novo** (skill
     `add-material`, textura só do Poly Haven ou gerada em `tools/`).
   - Peças que se tocam **sobrepõem** alguns cm (o Sculta não aceita só encostar).
   - Iluminação e céu do "look Octane" são **referência de aparência** (para avaliar o resultado), não luz da cena: no
     Godot a luz vem dos presets `shared/studio.tscn` / `shared/outdoor_<clima>.tscn`.

## 4. Loops de verificação (até 5)
Para `n` = 1..5:
1. Chame o agente `plan-verifier` (um agente **novo** a cada loop, sem o histórico) passando só: caminhos das
   imagens de referência, `build/tiles/<peca>/`, caminho do plano, nível e `n`. Não passe sua opinião nem o que
   você acha que falta. Se o tipo `plan-verifier` não existir na sessão (agente criado depois que ela abriu), use um
   agente `general-purpose` mandando-o ler `.claude/agents/plan-verifier.md` e segui-lo à risca, só lendo arquivos.
2. Leia a tabela. Item que contradiz um loop anterior (ex.: direção do sol) ou que muda escala/posição: confira você
   mesmo no recorte citado antes de aceitar. Para cada linha:
   - correta → incorpore no plano (seção certa + linha na tabela de cobertura);
   - discorda (o verificador errou ou é fora do escopo da peça) → registre em "Fora do plano (decidido)" com o porquê,
     para não voltar no próximo loop. Nada de descartar em silêncio.
   - No nível 4 incorpore também as lacunas **baixas** (micro-detalhe é o objetivo).
3. Acrescente ao "Histórico de verificação": loop `n`, veredito, quantas lacunas por severidade, o que entrou, o que
   foi decidido fora.
4. `VEREDITO: COMPLETO` → pare. Senão, próximo loop.

Depois do 5º loop ainda incompleto: pare mesmo assim e liste ao usuário as lacunas que sobraram.

## 5. Entrega
- Resumo curto ao usuário: caminho do plano, nível, quantos loops, lacunas por loop (ex.: 14 → 6 → 1 → 0), o que
  ficou em "Fora do plano" e suposições de escala.
- Próximo passo sugerido: modelar pela ordem de construção do plano (skill `sculta-part`; vaivém longo → agente
  `sculta-modeler` com o plano como especificação).
