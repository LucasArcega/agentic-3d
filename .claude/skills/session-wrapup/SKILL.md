---
name: session-wrapup
description: Record the current project session, measured iterations, decisions and reusable lessons at wrap-up.
---

# Fechar a sessão

Passo 5 do fluxo do `CLAUDE.md`. O conhecimento mora em `docs/` (fonte única), as regras curtas em `.claude/rules/`,
o estado do projeto no `LEIAME.md`; a nota de sessão é o histórico.

## 1. Nota de sessão
`projetos/<p>/sessoes/AAAA-MM-DD-<tema>.md` (data absoluta; tema curto, minúsculas, hífens). Modelo:

```markdown
# AAAA-MM-DD: <tema>

Pedido: <o que o usuário pediu, nas palavras dele, curto>
Snapshot antes: `shared/presets/<nome>/` (se houve)

## Feito
1. ...

## Aprendizados
- <armadilha ou valor calibrado, com a causa>

## Medições
Desktop 1080p: <fps> FPS (1% lento <x>), GPU <ms>. Web: <tris> tris, console <limpo|erros>.
(copiar de build/validate/<p>/report.md)

## Pendências
- ...
```
Pendência antiga resolvida: marcar como feita na nota nova; não editar notas antigas.

## 2. Espalhar cada aprendizado
| Tipo | Destino |
|---|---|
| armadilha (sintoma → causa → correção) | tabela "Solução de problemas" de `docs/validacao-e-exportacao.md`, ou `docs/sculta.md` se for de modelagem |
| valor calibrado (cor, energia, escala, orçamento) | doc temático: `materiais`, `ambiente-e-luz`, `cenario-externo`, `desempenho` |
| regra curta que vale sempre | `.claude/rules/<tipo>.md` (uma linha, sem repetir o doc) |
| ferramenta ou flag nova | tabela de `docs/pipeline.md` + "Regenerar" do LEIAME |
| estado do projeto | seção "Estado" de `projetos/<p>/LEIAME.md` |
| preferência do usuário | memória (não docs) |

## 3. Inglês
Para cada doc de `docs/` alterado: atualizar o par em `docs/en/`, ou acrescentar o arquivo em "Pending English docs"
de `docs/en/translation-plan.md` (regra `.claude/rules/idioma.md`).

## 4. Fechar
Conferir com `git status` o que entrou. Commit e push só se o usuário pedir.

Use `python tools/session_report.py <projeto> --last 1` para obter as rodadas mais recentes a partir dos históricos de build e validação. Selecione só as da sessão atual. Confira o run_id, comando, artefatos, duração e erros antes de incorporar. Complete com decisões, comparação dos números, fontes, pendências e próximos passos. Não reproduza argumentos privados.
