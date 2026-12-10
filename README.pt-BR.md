# Agentic 3D

[English](README.md) · **Português**

Pipeline 3D guiado por agente: os modelos são escritos como código no **[Sculta](https://www.npmjs.com/package/sculta-3d)**
(`npx -y sculta-3d`), montados no **Godot 4.7.2** (cena, materiais, luz, física) e publicados para **desktop
(Forward+)** e **web (Compatibility / WebGL 2)**. O objetivo é evoluir *esta* pipeline com peças reutilizáveis em
`shared/` e `tools/`, em vez de trocar por ferramentas externas.

A cena principal é o **Castelo do Drácula** (`projetos/draculas_castle/`): um castelo gótico num morro ao entardecer
roxo, relevo procedural erodido, floresta de pinheiros, vegetação rasteira, hera, janelas acesas com interiores falsos
e uma cinemática de 60 s em tomada única, rodando a 24 FPS no desktop e em GPU integrada no navegador.

## Projetos

| Projeto | O que é |
|---|---|
| [`draculas_castle`](projetos/draculas_castle/LEIAME.md) | Cena principal (desktop e web): castelo, relevo, floresta e cinemática |
| [`divine_triad`](projetos/divine_triad/LEIAME.md) | Templo egípcio no deserto com três colossos; por ora só o plano de criação feito a partir de uma imagem de referência |
| `teste_flange` | Teste de física com o preset de estúdio |
| `print_parts` | Peças funcionais para impressão 3D (sem cena Godot; `.3mf` para uma Bambu Lab A1) |

## Estrutura

```
projetos/<nome>/   uma pasta por projeto: cena, script, modelos/ (.sculta + .glb), gerado/ (dados gerados), sessoes/
shared/            presets, materiais, shaders e scripts reutilizáveis (ArchDetail, MaterialLibrary, TerrainData, ...)
tools/             geradores e conferências (relevo, trilhas, texturas de vegetação, download do Poly Haven, gravação
                   de vídeo, validate.py, image_tiles.py, plan_check.py)
.claude/           skills e agentes que conduzem a pipeline com o Claude Code
assets/            assets CC0 do Poly Haven e texturas geradas
docs/              conhecimento da pipeline em português; docs/en/ em inglês
```

Código, identificadores e comentários são em inglês; alguns nomes de pasta e de material ainda estão em português
(`projetos`, `gerado`, `pedra`, `reboco`...) e serão renomeados pela fase 2 de
[`docs/en/translation-plan.md`](docs/en/translation-plan.md).

## Como rodar

Requisitos: Godot 4.7.2, Node.js (para o Sculta), Python 3 com `numpy` e `Pillow`.

```powershell
# abrir a cena principal no desktop
godot --path .
# print no desktop e com o renderizador da web
godot --path . -- --mute --shot=build/shots/desktop.png --shot-delay=6
godot --path . --rendering-method gl_compatibility -- --mute --shot=build/shots/web.png --shot-delay=4
# recompilar um modelo
npx -y sculta-3d eval --scene --out projetos/draculas_castle/modelos/castelo.glb projetos/draculas_castle/modelos/castelo.sculta
# exportar e servir a versão web (http://localhost:8060)
godot --headless --path . --export-release "Web" build/web/index.html
python -m http.server 8060 --bind 127.0.0.1 --directory build/web
```

Cada ferramenta se documenta: `python tools/<ferramenta>.py --help`. Para conferir, prefira
`python tools/validate.py <projeto>`: tira prints do desktop e da web com a janela do Godot oculta, monta uma folha de
contato, lista erros e, com `--full`, mede FPS e triângulos. Um shot com `"ref"` no `validate.json` grava também a
comparação referência | render | mistura.

## Fluxo com agentes

A pipeline foi feita para ser conduzida pelo [Claude Code](https://claude.com/claude-code) com as skills de
`.claude/skills/` e os agentes de `.claude/agents/`, que apontam para `docs/` em vez de copiar o conteúdo.

- **Da imagem ao plano:** a skill `image-to-plan` recebe uma imagem de referência, pergunta o nível de realismo
  (padrão: ultra-realista, look Octane render), fixa câmera e escala primeiro e escreve `modelos/<peca>.plano.md` mais
  um `.plano.json` com câmera, régua e caixas das partes. O `tools/plan_check.py` confere apoio, sobreposições e como a
  câmera projeta cada parte sobre a imagem; até 5 loops com o agente `plan-verifier` apontam o que falta. Termina com
  um sub-plano por modelo do Sculta.
- **Do plano à cena:** a skill `plan-to-model` roda no Opus como orquestradora. Cria o que o plano pede (preset de
  clima, materiais, cena), manda cada sub-plano para um agente `sculta-modeler` (Sonnet, ou Opus para modelos
  orgânicos), só aceita cada modelo quando as caixas batem com o JSON do plano, posiciona a câmera do plano, regenera e
  valida contra a imagem de referência, devolvendo as correções ao mesmo modelador.
- **Impressão 3D:** a skill `print-part` faz peças funcionais para uma Bambu Lab A1 (PLA/PETG). Pergunta toda medida
  que precisa encaixar em algo real, escreve um `<peca>.spec.json` com ajustes e tolerâncias, modela em milímetros a
  partir dos alvos calculados (nominal + folga + compensação de furo) e repete o `tools/print_check.py`, que mede a
  malha exportada (diâmetro inscrito dos furos, paredes, balanços, alturas de camada, mesa), até zerar os erros.
  Exporta `.3mf`/`.stl` e um cupom de teste de encaixe para calibrar o perfil da impressora.
- **Modelo → cena:** `sculta-part` / `sculta-modeler` (vaivém de compilar e corrigir), `regenerate` (eval, import,
  GI/AO, validar, web), `validate`, `web-check`, `debug-render`, `add-material`, `polyhaven-asset`,
  `new-climate-preset`.
- **Revisar e registrar:** `visual-reviewer` (olhar sem viés sobre os prints, também contra uma referência),
  `performance-meter`, `reference-scout`, `snapshot`, `record-video`, `session-wrapup`.
- **Modelo por tarefa:** a sessão (Opus) planeja e faz o trabalho criativo; o Sonnet faz revisão visual, pesquisa, o
  vaivém do Sculta, desempenho e os loops focados do plano; o Opus também modela formas orgânicas (estátuas, rostos,
  animais); o Haiku só roda cadeias de comandos, medição pura e buscas no código, nunca leitura de imagens.

## Documentação

| Assunto | Português | English |
|---|---|---|
| Visão geral, arquivos e ferramentas | [docs/pipeline.md](docs/pipeline.md) | [docs/en/pipeline.md](docs/en/pipeline.md) |
| Modelagem no Sculta | [docs/sculta.md](docs/sculta.md) | [docs/en/sculta.md](docs/en/sculta.md) |
| Impressão 3D | [docs/impressao-3d.md](docs/impressao-3d.md) | [docs/en/3d-printing.md](docs/en/3d-printing.md) |
| Materiais e shaders | [docs/materiais.md](docs/materiais.md) | pendente |
| Presets de ambiente, céu, luz, GI | [docs/ambiente-e-luz.md](docs/ambiente-e-luz.md) | pendente |
| Cenário externo | [docs/cenario-externo.md](docs/cenario-externo.md) | pendente |
| Prints, flags, exportação web | [docs/validacao-e-exportacao.md](docs/validacao-e-exportacao.md) | pendente |
| Desempenho | [docs/desempenho.md](docs/desempenho.md) | pendente |
| Plano de tradução | — | [docs/en/translation-plan.md](docs/en/translation-plan.md) |

## Convenções

- Código, identificadores e comentários em **inglês**; docs em pt-BR em `docs/` e em inglês em `docs/en/`.
- Toda mudança visual é validada por print no desktop **e** com `--rendering-method gl_compatibility`.
- Luz e céu só por presets compartilhados; superfícies pela biblioteca de materiais; assets só CC0 do Poly Haven ou
  gerados por scripts em `tools/`. Regras completas no [`CLAUDE.md`](CLAUDE.md).
