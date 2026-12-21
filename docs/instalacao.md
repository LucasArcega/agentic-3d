# Instalação (guia para agentes e pessoas)

[English](en/installation.md) · **Português**

Este guia é escrito para ser **seguido por um agente** (Claude Code ou outro) numa máquina nova, passo a passo, sem
adivinhar. Uma pessoa também consegue seguir: cada passo tem o comando e como conferir.

## Para o usuário: cole isto no seu agente

Abra a pasta do repositório no [Claude Code](https://claude.com/claude-code) (ou outro agente com terminal) e cole:

> Instale as dependências deste repositório seguindo `docs/instalacao.md`. Comece rodando
> `python tools/check_setup.py`, instale só o que aparecer como MISSING com o comando indicado, me peça
> confirmação antes de cada instalação ou download grande, e repita a checagem até terminar com "ready".
> No fim, rode `python tools/validate.py draculas_castle` e me mostre a folha de contato.

## Para o agente: regras deste guia

1. **Cheque antes de instalar.** `python tools/check_setup.py` lista cada dependência como `OK`, `MISSING`
   (obrigatória) ou `OPTIONAL`, com o comando de correção. Não reinstale o que já está `OK`.
2. **Peça confirmação** ao usuário antes de instalar programas e antes de downloads grandes (os templates de
   exportação do Godot têm ~1 GB).
3. **Depois de instalar com `winget`, abra um terminal novo** (o PATH só atualiza em processos novos) e rode a
   checagem de novo.
4. **Nunca abra o Godot com janela pelo terminal.** Use `--headless` para importar e `tools/validate.py` para prints
   (janela oculta).
5. Sem Python ainda? A checagem precisa dele: instale o Python primeiro (passo 1) e depois rode-a.

## Tabela de dependências

| Dependência | Versão | Para quê | Obrigatória | Instalação (Windows) |
|---|---|---|---|---|
| Git | qualquer | clonar o repositório | sim | `winget install -e --id Git.Git` |
| Python | 3.10+ | `tools/*.py` (validação, relevo, texturas, checagens) | sim | `winget install -e --id Python.Python.3.12` |
| numpy, Pillow, scipy, PyYAML | recentes | geradores e checagens em `tools/` | sim | `python -m pip install numpy Pillow scipy PyYAML` |
| Node.js | 18+ (LTS) | Sculta (`npx -y sculta-3d`) e os servidores MCP | sim | `winget install -e --id OpenJS.NodeJS.LTS` |
| Godot | **4.7.2** exatamente | motor, cena, prints, exportação | sim | `winget install -e --id GodotEngine.GodotEngine --version 4.7.2` |
| Templates de exportação do Godot 4.7.2 | 4.7.2 | build web (`--export-release "Web"`) | só para web | ver passo 5 |
| ffmpeg | qualquer | gravar o filme (`tools/gravar_video.ps1`) | não | `winget install -e --id Gyan.FFmpeg` |
| Claude Code | atual | conduzir a pipeline pelas skills e agentes | recomendada | <https://claude.com/claude-code> |

O Sculta **não precisa ser instalado**: `npx -y sculta-3d` baixa e roda a versão publicada no npm.

A pipeline é desenvolvida e testada no **Windows 11**. No macOS e no Linux, instale as mesmas versões pelo gerenciador
de pacotes do sistema e aponte a variável `GODOT` para o executável (ver passo 4); `tools/gravar_video.ps1` é só
Windows.

## Passo a passo

### 1. Python e pacotes

```powershell
winget install -e --id Python.Python.3.12
```

Abra um terminal novo e:

```powershell
python -m pip install numpy Pillow scipy PyYAML
```

Conferir: `python --version` mostra 3.10 ou mais. Se `python` abrir a Microsoft Store, use `py` no lugar de `python`
ou desligue o alias em *Configurações → Aplicativos → Aliases de execução de aplicativo*.

### 2. Clonar o repositório

```powershell
winget install -e --id Git.Git
git clone https://github.com/LucasArcega/agentic-3d.git
cd agentic-3d
python tools/check_setup.py
```

A partir daqui, a saída da checagem diz o que falta.

### 3. Node.js (Sculta)

```powershell
winget install -e --id OpenJS.NodeJS.LTS
```

Terminal novo, depois confira que o Sculta compila (baixa o `sculta-3d` uma vez):

```powershell
python tools/check_setup.py --sculta
```

### 4. Godot 4.7.2

```powershell
winget install -e --id GodotEngine.GodotEngine --version 4.7.2
```

A versão precisa ser **exatamente 4.7.2** (cenas e cache de GI dependem dela). Os scripts procuram o executável
nesta ordem: variável de ambiente `GODOT`, caminho padrão do winget
(`%LOCALAPPDATA%\Microsoft\WinGet\Packages\GodotEngine.GodotEngine_Microsoft.Winget.Source_8wekyb3d8bbwe\Godot_v4.7.2-stable_win64_console.exe`)
e o PATH. Se instalou de outro jeito (zip, Steam, macOS/Linux), aponte a variável:

```powershell
setx GODOT "C:\caminho\para\Godot_v4.7.2-stable_win64_console.exe"
```

Primeira importação do projeto (gera `.godot/`, sem janela; rode **duas vezes**, a segunda resolve dependências entre
recursos):

```powershell
& $env:GODOT --headless --path . --import
```

Sem a variável `GODOT`, use o caminho do winget acima no lugar de `$env:GODOT`.

### 5. Templates de exportação (só para a versão web)

Necessários apenas para `--export-release "Web"` e para a skill `web-check`. Download de ~1 GB: confirme com o usuário.

```powershell
$v = "4.7.2"
$zip = "$env:TEMP\godot_templates_$v.zip"
Invoke-WebRequest "https://github.com/godotengine/godot/releases/download/$v-stable/Godot_v$v-stable_export_templates.tpz" -OutFile $zip
Expand-Archive $zip "$env:TEMP\godot_templates_$v" -Force
$dst = "$env:APPDATA\Godot\export_templates\$v.stable"
New-Item -ItemType Directory -Force $dst | Out-Null
Copy-Item "$env:TEMP\godot_templates_$v\templates\*" $dst -Force
```

Alternativa manual: abrir o editor do Godot → *Editor → Gerenciar modelos de exportação → Baixar e instalar*.

### 6. ffmpeg (opcional, só para vídeo)

```powershell
winget install -e --id Gyan.FFmpeg
```

`tools/gravar_video.ps1` procura `ffmpeg` no PATH e, se não achar, em `C:\ffmpeg\ffmpeg.exe`.

### 7. Servidores MCP do agente

`.mcp.json` já declara os servidores; o Claude Code pergunta se pode ativá-los na primeira vez que abre a pasta.

| Servidor | Para quê | Requisito |
|---|---|---|
| `sculta` | compilar e inspecionar `.sculta` direto pelo agente (`mcp__sculta__eval`, `inspect`) | Node.js |
| `hullyeah` | ferramenta 3D complementar via npx | Node.js |
| `elevenlabs` | áudio/voz (opcional) | conta própria; autorizar com `/mcp` |

Nada aqui é obrigatório para rodar a cena: sem MCP, o agente usa `npx -y sculta-3d` pelo terminal.

### 8. Conferir que tudo funciona

```powershell
python tools/check_setup.py --sculta
python tools/validate.py draculas_castle
```

A segunda linha renderiza as câmeras no desktop e na web com a janela oculta e escreve
`build/validate/draculas_castle/contact.png`. Terminar sem erros do motor = instalação pronta.

## Problemas comuns

| Sintoma | Causa | Correção |
|---|---|---|
| `python`/`node`/`winget` "não reconhecido" logo após instalar | PATH antigo no terminal | abrir terminal novo |
| `python` abre a Microsoft Store | alias do Windows | usar `py` ou desligar o alias |
| `Godot 4.7.2` MISSING com Godot instalado | outra versão ou caminho fora do padrão | instalar 4.7.2 e/ou `setx GODOT "<exe>"` |
| Prints pretos/rosas ou recursos faltando na primeira validação | projeto ainda não importado | `--headless --import` duas vezes (passo 4) |
| `No export template found` | templates ausentes ou de outra versão | passo 5 (pasta `4.7.2.stable`) |
| `npx` trava ou falha | rede/proxy bloqueando o npmjs.org | liberar acesso ao registro do npm |
| Web roda a poucos FPS | normal na primeira carga; o navegador usa a GPU integrada | ver `docs/desempenho.md` |

Próximos passos: [visão geral da pipeline](pipeline.md), [modelagem no Sculta](sculta.md),
[validação e exportação](validacao-e-exportacao.md).
