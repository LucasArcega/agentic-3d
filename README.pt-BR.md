# Agentic 3D

[English](README.md) · **Português** · 🤖 **Instalando com um agente? → [Guia de instalação para agentes](docs/instalacao.md)**

<p align="center">
  <img src="docs/media/hero.gif" alt="Castelo do Drácula: a câmera atravessa o entardecer roxo em direção a um castelo gótico num morro com floresta" width="800">
</p>

<p align="center">
  <b>Um castelo gótico, uma floresta de pinheiros e um filme de 60 segundos em tomada única,<br>
  modelados como código por um agente de IA, renderizados no Godot, rodando no navegador.</b>
</p>

<p align="center">
  Sem escultura. Sem asset pago.<br>
  Todo modelo é um arquivo de texto, toda textura é CC0 ou gerada por script, e um comando reconstrói tudo.
</p>

---

## O que você está vendo

O **Castelo do Drácula** é a cena principal: um castelo com topo no estilo de Bran num morro erodido, 2.200
pinheiros instanciados, vegetação rasteira, hera, lampiões com chama tremulando, janelas acesas com interiores falsos
e um entardecer roxo que escurece enquanto a câmera se move num único plano contínuo.

<p align="center">
  <img src="docs/media/still_15.jpg" width="32%" alt="Fachada do castelo com janelas acesas e hera">
  <img src="docs/media/still_40.jpg" width="32%" alt="Torres em contraluz com o sol se pondo">
  <img src="docs/media/still_58.jpg" width="32%" alt="Plano aberto do castelo acima da floresta ao entardecer">
</p>

| | |
|---|---|
| **279 linhas** | de código [Sculta](https://www.npmjs.com/package/sculta-3d) descrevem o castelo inteiro: muralhas, torre de menagem, telhados, molduras, sacada, galeria |
| **2 renderizadores** | a mesma cena roda no desktop (Forward+, com GI e névoa volumétrica) e no navegador (WebGL 2) |
| **100% regenerável** | relevo, erosão, trilha, cache de GI, galhos de pinheiro, texturas de grama e hera saem de scripts em `tools/` |
| **30 skills, 5 agentes** | o Claude Code conduz a pipeline de ponta a ponta e confere os próprios prints |

## O castelo é código

A geometria é escrita, não esculpida. Este é o começo do corpo principal rebocado:

```python
# Plastered volumes (light plaster with stone showing through, like Bran): main body, wing, round towers, gate
muralha = box(14, 9, 11, z0=0)
  | add(box(8, 7, 9, at=(9, 3, 0), z0=0))
  | add(cyl(2.4, 15, segs=28, at=(7, -4, 0), z0=0))
  | add(cyl(1.6, 12, segs=20, at=(-9, 4, 0), z0=0))
  | cut(cyl(1.1, 2, segs=16, axis=y, at=(13.5, -5, 2.5)))     # the arched gate
  | mat("reboco", color=(0.86, 0.82, 0.74), roughness=0.9)
```

`mat("reboco")` nomeia um *tipo de superfície*, não uma textura. No Godot, a `MaterialLibrary` troca o nome por um
material PBR de verdade (Poly Haven, CC0), então o modelo continua legível e o visual fica coerente entre projetos.
Por ser texto, um agente consegue ler, comparar, corrigir e explicar. Fonte completa:
[`castelo.sculta`](projetos/draculas_castle/modelos/castelo.sculta).

## O agente confere o próprio trabalho

A maioria das demos de "IA faz 3D" para em gerar alguma coisa. Aqui o agente fecha o ciclo:

```mermaid
flowchart LR
    A[Imagem de referência] --> B[Plano<br/>câmera, escala, caixas das peças]
    B --> C[Código Sculta]
    C --> D[.glb]
    D --> E[Cena no Godot<br/>presets + biblioteca de materiais]
    E --> F[Prints<br/>desktop + web, janela oculta]
    F --> G{Agente revisor<br/>+ orçamento de FPS / triângulos}
    G -- corrige --> C
    G -- ok --> H[Build web + filme de 60 s]
```

- **Ele enxerga.** `tools/validate.py` renderiza cada câmera nos dois renderizadores com a janela do Godot oculta,
  monta uma folha de contato, lista os erros do motor e, com `--full`, mede FPS e triângulos.
- **Ele é revisado sem viés.** Um agente `visual-reviewer` separado recebe só as imagens, nunca o código, e aponta
  defeitos e diferenças entre desktop e web, ou compara o render com a imagem de referência.
- **Ele planeja antes de modelar.** `image-to-plan` transforma uma imagem de referência em câmera, régua e uma caixa
  por peça; `tools/plan_check.py` confere se as caixas caem sobre a imagem, e um agente `plan-verifier` caça detalhes
  faltando em até cinco loops.
- **Ele orquestra.** `plan-to-model` manda cada sub-plano para o seu próprio agente `sculta-modeler` e só aceita o
  modelo quando as caixas batem com o plano.
- **Ele gasta com critério.** O Opus planeja, cria e revisa os renders; o Sonnet pesquisa e roda o vaivém de modelagem; o Haiku
  só executa cadeias de comandos. Nunca Haiku para ler imagens.
- **Ele lembra.** Cada sessão deixa uma nota em `projetos/<p>/sessoes/` e leva o que aprendeu para `docs/` e
  `.claude/rules/`, então a próxima sessão já começa sabendo mais.

## A mesma cena, no navegador

<p align="center">
  <img src="docs/media/desktop_vs_web.jpg" alt="O portão do castelo no desktop (esquerda) e no renderizador do navegador (direita)" width="800">
  <br><sub>Desktop, Forward+ (esquerda) · Navegador, WebGL 2 em placa integrada (direita)</sub>
</p>

O que só existe no desktop (VoxelGI, névoa volumétrica, TAA) é criado por script com checagem de renderizador, e um
perfil `WEB` enxuga a cena para ela rodar liso na GPU integrada que o navegador de fato usa.

## Experimente

Requisitos: [Godot 4.7.2](https://godotengine.org), Node.js 18+ (para o Sculta), Python 3.10+ com `numpy` e
`Pillow`. Opcionais: templates de exportação do Godot (build web), ffmpeg (vídeo).

> **Deixe o seu agente instalar.** Clone o repositório, abra no [Claude Code](https://claude.com/claude-code) e cole:
> *"Instale as dependências deste repositório seguindo `docs/instalacao.md`. Comece com
> `python tools/check_setup.py`, me peça confirmação antes de cada instalação e repita a checagem até dar ready."*
>
> 📦 **[Guia de instalação para agentes](docs/instalacao.md)** ([English](docs/en/installation.md)) ·
> `python tools/check_setup.py` confere cada dependência e mostra o comando que corrige o que falta.

```powershell
git clone https://github.com/LucasArcega/agentic-3d.git
cd agentic-3d
godot --path .            # abre o Castelo do Drácula; C reinicia o filme, arrastar/rodinha assume a câmera, M liga/desliga a música
```

Depois abra a pasta no [Claude Code](https://claude.com/claude-code) e peça alguma coisa, por exemplo
*"adicione uma ponte de pedra na frente do portão"* ou *"crie um clima de noite com neblina"*. As skills em
`.claude/skills/` sabem o resto.

<details>
<summary><b>Mais comandos</b>: reconstruir um modelo, prints, build web</summary>

```powershell
# reconstruir um modelo
npx -y sculta-3d eval --scene --out projetos/draculas_castle/modelos/castelo.glb projetos/draculas_castle/modelos/castelo.sculta
# validar: prints desktop + web, folha de contato, erros (--full mede FPS e triângulos)
python tools/validate.py draculas_castle
# exportar e servir a versão web (http://localhost:8060)
godot --headless --path . --export-release "Web" build/web/index.html
python -m http.server 8060 --bind 127.0.0.1 --directory build/web
# gravar o filme de 60 s (1080p, com trilha) em build/video/castelo.mp4
powershell -ExecutionPolicy Bypass -File tools/gravar_video.ps1
```

Cada ferramenta se documenta: `python tools/<ferramenta>.py --help`. Um print com `"ref"` no `validate.json` também
gera a comparação referência | render | mistura.
</details>

## Projetos

| Projeto | O que é |
|---|---|
| [`draculas_castle`](projetos/draculas_castle/LEIAME.md) | Cena principal (desktop e web): castelo, relevo, floresta e cinemática |
| [`divine_triad`](projetos/divine_triad/LEIAME.md) | Templo egípcio no deserto com três colossos; por ora o plano de criação feito a partir de uma imagem de referência |
| `teste_flange` | Teste de física com o preset de estúdio |
| `fractal_core` | Capa de disco abstrata como espaço explorável (nível 4, só desktop, em andamento) |
| `modular_sofa` | Sofá modular de cotelê em estúdio de foto, a partir de imagem (nível 4, só desktop) |
| `print_parts` | Peças funcionais para impressão 3D (sem cena Godot; `.3mf` para uma Bambu Lab A1) |

## Estrutura

```
projetos/<nome>/   uma pasta por projeto: cena, script, modelos/ (.sculta + .glb), gerado/ (dados gerados), sessoes/
shared/            presets, materiais, shaders e scripts reutilizáveis (ArchDetail, MaterialLibrary, TerrainData, PineBuilder...)
tools/             geradores e checagens (relevo, trilhas, texturas de vegetação, Poly Haven, gravador de vídeo,
                   validate.py, image_tiles.py, plan_check.py, check_setup.py)
.claude/           skills e agentes que conduzem a pipeline com o Claude Code
assets/            assets CC0 do Poly Haven e texturas geradas
docs/              conhecimento da pipeline em português; docs/en/ em inglês
```

Nomes de pastas e materiais ainda estão em português (`projetos`, `gerado`, `pedra`, `reboco`...); renomeá-los é a
fase 2 de [`docs/en/translation-plan.md`](docs/en/translation-plan.md).

<details>
<summary><b>Todas as skills e agentes</b></summary>

- **Imagem → plano:** `image-to-plan` pergunta o nível de realismo (padrão: ultrarrealista, visual de render
  Octane), fixa câmera e escala primeiro e escreve `modelos/<peca>.plano.md` mais um `.plano.json` com câmera, régua
  e caixas das peças, terminando com um sub-plano por modelo Sculta.
- **Plano → cena:** `plan-to-model` (orquestrada no Opus) cria o que o plano precisa (preset de clima, materiais,
  cena), despacha um `sculta-modeler` por sub-plano, posiciona a câmera do plano, regenera e valida contra a
  referência, devolvendo as correções ao mesmo modelador.
- **Impressão 3D:** `print-part` faz peças funcionais para uma Bambu Lab A1 (PLA/PETG): pergunta toda medida que
  precisa encaixar em algo real, escreve um `<peca>.spec.json` com ajustes e tolerâncias, modela em milímetros a
  partir dos alvos calculados e repete o `tools/print_check.py` (mede a malha exportada) até zerar os erros; exporta
  `.3mf`/`.stl` e um cupom de teste de encaixe para calibrar a impressora.
- **Modelo → cena:** `sculta-part` / `sculta-modeler` (vaivém de compilar e corrigir), `regenerate` (eval, import,
  GI/AO, validação, web), `validate`, `web-check`, `debug-render`, `add-material`, `polyhaven-asset`,
  `new-climate-preset`, `new-project`.
- **Figuras e anatomia (de terceiros, MIT):** `scenario-blender-sculpting` (pincéis por numpy sem janela: músculo
  e planos como geometria), `blender-sculpting` / `blender-core`, `blender-character-rigging`,
  `blender-retopology-uv`, `blender-texture-baking`, `blender-asset-qa`, `blender-interchange-qa`,
  `character-artist`, `sculpting`; ver [docs/anatomia.md](docs/anatomia.md).
- **Revisar e registrar:** `visual-reviewer`, `performance-meter`, `reference-scout`, `plan-verifier`, `snapshot`,
  `record-video`, `session-wrapup`, `translation-phase2`.
</details>

## Documentação

| Assunto | English | Português |
|---|---|---|
| **Instalação (para agentes e pessoas)** | [docs/en/installation.md](docs/en/installation.md) | [docs/instalacao.md](docs/instalacao.md) |
| Visão geral, arquivos e ferramentas | [docs/en/pipeline.md](docs/en/pipeline.md) | [docs/pipeline.md](docs/pipeline.md) |
| Modelagem no Sculta | [docs/en/sculta.md](docs/en/sculta.md) | [docs/sculta.md](docs/sculta.md) |
| Usar outros agentes (OpenCode, Codex, Gemini) e adaptar as skills | [docs/en/agents.md](docs/en/agents.md) | [docs/agentes.md](docs/agentes.md) |
| Anatomia de figuras: cânone egípcio, marcos humanos, skills de escultura, fontes | [docs/en/anatomy.md](docs/en/anatomy.md) | [docs/anatomia.md](docs/anatomia.md) |
| Impressão 3D | [docs/en/3d-printing.md](docs/en/3d-printing.md) | [docs/impressao-3d.md](docs/impressao-3d.md) |
| Materiais e shaders | pendente | [docs/materiais.md](docs/materiais.md) |
| Presets de ambiente, céu, luz, GI | pendente | [docs/ambiente-e-luz.md](docs/ambiente-e-luz.md) |
| Cenário externo | pendente | [docs/cenario-externo.md](docs/cenario-externo.md) |
| Prints, flags, exportação web | pendente | [docs/validacao-e-exportacao.md](docs/validacao-e-exportacao.md) |
| Desempenho | pendente | [docs/desempenho.md](docs/desempenho.md) |
| Plano de tradução | [docs/en/translation-plan.md](docs/en/translation-plan.md) | — |

## Regras da casa

A pipeline se mantém honesta porque algumas regras não se negociam (lista completa em [`CLAUDE.md`](CLAUDE.md)):

- Toda mudança visual é validada por print no desktop **e** no renderizador web.
- Luz e céu só por presets compartilhados; superfícies só pela biblioteca de materiais.
- Assets: evite serviço em nuvem e pago. Gerado por script em `tools/`, CC0 do Poly Haven ou qualquer download
  gratuito (malha, textura, pacote de assets; licença não comercial vale, fora do git em `assets/external/`), com fonte e licença registradas ao lado (`ORIGEM.md`).
- Tudo se regenera por um comando documentado.
- Código, identificadores e comentários em **inglês**; docs em pt-BR em `docs/` e em inglês em `docs/en/`.
