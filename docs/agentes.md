# Usar o projeto com outros agentes

O repositório nasceu no Claude Code, mas o conhecimento é Markdown e as ferramentas são scripts de terminal. Este guia mostra
como cada agente entra no projeto e como adaptar as skills a uma ferramenta nova. Em inglês: `docs/en/agents.md`.

## Como as peças se encaixam

| Conteúdo | Fonte (edite aqui) | Para outros agentes |
|---|---|---|
| Restrições, fluxo, índice | `CLAUDE.md` | `AGENTS.md` manda ler |
| Skills | `.claude/skills/<nome>/SKILL.md` | `.agents/skills/<nome>/SKILL.md` (gerado) |
| Papéis (revisor, verificador, medidor) | `.claude/agents/<papel>.md` | `.opencode/agents/<papel>.md` (gerado) |
| Regras por tipo de arquivo | `.claude/rules/*.md` | tabela em `AGENTS.md` (gerada) |
| Servidor MCP do Sculta | `.mcp.json` | `opencode.json`, `.gemini/settings.json` |
| Conhecimento da pipeline | `docs/` | igual para todos |

Os adaptadores são ponteiros: nunca copiam o procedimento, então não envelhecem. `python tools/check_skills.py` acusa os que
divergirem da fonte.

## Começar

Instale as dependências (`docs/instalacao.md`), confira com `python tools/check_setup.py` e abra o agente na raiz.

| Agente | O que ele lê | Observação |
|---|---|---|
| OpenCode | `AGENTS.md`, `opencode.json` (inclui o `CLAUDE.md`), skills em `.claude/skills` e `.agents/skills`, `.opencode/agents` | Com o mesmo nome nas duas pastas vale a de `.agents`, que aponta para a fonte |
| Codex | `AGENTS.md`, `.agents/skills` | Não há subagentes configurados: siga "Sem subagentes" no `AGENTS.md` |
| Gemini CLI | `AGENTS.md` e `CLAUDE.md` (por `.gemini/settings.json`), `.agents/skills` | Sem subagentes configurados |
| Outro | aponte-o para `AGENTS.md` | Veja "Ferramenta nova" |

Primeiro pedido para conferir que tudo foi lido: "Quais regras preciso ler antes de editar `shared/materials/corduroy.tres`, e
qual skill uso para validar?". A resposta certa cita `materiais-e-assets.md`, `realismo-nivel-4.md` e a skill `validate`.

- **Modelo:** `image-to-plan`, `item-match` e os papéis `visual-reviewer` e `plan-verifier` precisam de um modelo com visão. Os
  agentes do OpenCode herdam o modelo da sessão; para fixar outro, configure-o no seu `opencode.json` global.
- **Sistema:** o comando do MCP usa `cmd /c` (Windows). Em Linux ou macOS, tire `cmd` e `/c`.
- **Sintaxe do OpenCode:** a documentação já descreve um formato novo (`permissions`, `mcp.servers`). Usamos o anterior
  (`permission`, `mcp.<nome>`), que o esquema oficial ainda aceita, marcado como obsoleto. Se uma versão futura recusar, mude
  `agent_adapter()` em `tools/check_skills.py` e o `opencode.json`.

## Adaptar uma skill do Claude

Roteiro para o agente que vai fazer a adaptação:

1. **Leia a fonte inteira**, com os arquivos que ela cita. O frontmatter `name` e `description` diz quando usá-la.
2. **Separe o que é procedimento do que é ferramenta.** Comandos `python tools/...`, portões numéricos, ordem das etapas e
   critérios de parada valem para todos e não mudam. Nomes de ferramentas, modelos e agentes são do Claude.
3. **Traduza só a segunda parte** pela tabela "Equivalências" do `AGENTS.md`. Falta uma linha? Acrescente-a lá, e não na skill.
4. **Decida o que fazer com o que não existe na sua ferramenta:** substitua por comando de terminal; se não der, declare a etapa
   pendente. Nunca pule um portão em silêncio nem chame de independente a revisão que você mesmo fez.
5. **Prefira o ponteiro à cópia.** Só escreva uma versão própria se a ferramenta não conseguir ler outro arquivo.
6. **Teste** com um pedido real e pequeno, e confira se a skill certa foi escolhida.

Exemplo, passo de revisão do `item-match`:

| Na skill | No OpenCode | Sem subagentes |
|---|---|---|
| `visual-reviewer` no modo `comparador`, só com o PNG do par | subagente `visual-reviewer`, com o mesmo PNG e a etapa | abra o PNG, siga `.claude/agents/visual-reviewer.md` e registre "revisão própria" |

### Skill nova ou alterada

1. Edite ou crie `.claude/skills/<nome>/SKILL.md`. Nome em minúsculas com hífens, igual ao da pasta, até 64 caracteres;
   `description` em uma linha, até 1024 caracteres, sem `<` nem `>`, dizendo quando usar.
2. Escreva ações ("rode", "leia", "compare"), não nomes de ferramentas de um agente. Assim não há o que adaptar.
3. Sincronize e confira:
   ```
   python tools/check_skills.py --sync
   python tools/check_skills.py
   python -m unittest discover -s tests
   ```
4. Reinicie o agente se a lista de skills estiver em cache.

Papéis em `.claude/agents` e regras em `.claude/rules` seguem o mesmo caminho. Skill de terceiro mantém `LICENSE`, `ORIGEM.md` e
`UPSTREAM.md`.

## Ferramenta nova

1. Descubra na documentação dela: arquivo de instruções, pasta de skills, formato de subagentes e de MCP.
2. Lê `AGENTS.md`? Nada a fazer. Se não, configure o nome do arquivo ou crie um de uma linha que mande ler `AGENTS.md`.
3. Lê `.agents/skills`? Nada a fazer. Se não, gere os ponteiros na pasta dela: acrescente o destino em `tools/check_skills.py`,
   reusando `adapter()`.
4. Tem subagentes? Escreva uma função como `agent_adapter()`, com as permissões tiradas do campo `tools`.
5. Registre o MCP `sculta`, ou use o terminal.
6. Acrescente a linha na tabela "Começar" daqui e na de `docs/en/agents.md`.

## O que não passa para outros agentes

- O hook que lembra de registrar cada rodada: siga a linha do `AGENTS.md`.
- A memória e as permissões pessoais do Claude (`settings.local.json`).
- O carregamento automático de regras por caminho: vale a tabela do `AGENTS.md`.
- A escolha de modelo por tarefa: ajuste à sua ferramenta.
