---
name: validate
description: Use after any visual change (scene, .gd, .sculta, material, shader, preset, terrain) to validate a project on desktop (Forward+) and web (Compatibility) with tools/validate.py, read the report and contact sheet, and decide on --bake/--full/--export. Also use whenever a screenshot, benchmark or triangle count is needed.
---

# Validar um projeto

Referência completa: `docs/validacao-e-exportacao.md` (seção "Validação em um comando"). Esta skill só guarda a
ordem dos passos e os "não faça".

## Nunca
- Chamar o Godot com janela direto pelo terminal (prints, `--bench`, `--tris`, `--bake-gi`): abre na frente do
  usuário, o que ele considera inaceitável. Só `tools/validate.py` (janela oculta) ou `--headless` (sem imagem).
- Usar `--window-minimized`/`--position`: o Godot ignora; minimizar por código trava o print.
- Rodar dois `validate.py` ao mesmo tempo, nem durante um `--full` (o benchmark mede errado).

## Passos
1. Escolher as flags pelo que mudou:
   | Mudou | Comando |
   |---|---|
   | só script/material/shader, iteração rápida | `python tools/validate.py <p> --shots=<a,b>` (nomes em `projetos/<p>/validate.json`) |
   | qualquer mudança visual, antes de entregar | `python tools/validate.py <p>` |
   | `.sculta`/relevo/geometria | primeiro a skill `regenerate` (ela roda `--bake`) |
   | algo possivelmente pesado (instâncias, luz com sombra, modelo do Poly Haven, shader novo) | `--full` |
   | entrega para a web | `--export` |
   `--skip-import` só quando nada novo entrou desde o último import.
2. Rodar com `run_in_background` (só prints ~2 min no castelo; `--full` ~3,5 min; `--export` +1 min) e esperar a
   notificação, sem ficar consultando.
3. Ler `build/validate/<p>/report.md`. Código de saída 1 = erro de script/shader ou orçamento estourado
   (`budget.fps_min`, `budget.web_tris_max` do `validate.json`).
4. Abrir `build/validate/<p>/contact.png` (linhas = enquadramentos, colunas = desktop | web) e comparar desktop × web na
   mesma linha, de perto e de longe. Para uma leitura sem viés, passar os PNGs ao agente `visual-reviewer`
   (Sonnet).
5. Timeout na primeira rodada logo depois de um import: o script já tenta de novo uma vez; se repetir, investigar.
6. Erro novo e inofensivo só entra em `ignore_errors` com a justificativa registrada na nota de sessão.
7. Relatar ao usuário: o que passou, números (FPS, 1% lento, triângulos da web) e o que falhou, com o print.

## Projeto sem `validate.json`
Criar a partir de `projetos/draculas_castle/validate.json` ou `projetos/teste_flange/validate.json`: enquadramentos de
perto e de longe (`--cam=` ou `--cine-t=`), `budget` com `fps_min: 23`, `ignore_errors: ["leaked"]`. Cena com sorteio
fixa a semente quando houver `--shot` nos argumentos.
