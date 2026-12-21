# Installation (guide for agents and people)

**English** · [Português](../instalacao.md)

This guide is written to be **followed by an agent** (Claude Code or another) on a fresh machine, step by step, with
no guessing. A person can follow it too: every step has the command and how to check it.

## For the user: paste this into your agent

Open the repository folder in [Claude Code](https://claude.com/claude-code) (or another agent with a terminal) and
paste:

> Install this repository's dependencies following `docs/en/installation.md`. Start by running
> `python tools/check_setup.py`, install only what shows up as MISSING using the command it prints, ask me before
> each install or large download, and rerun the check until it ends with "ready". Finally, run
> `python tools/validate.py draculas_castle` and show me the contact sheet.

## For the agent: rules of this guide

1. **Check before installing.** `python tools/check_setup.py` lists every dependency as `OK`, `MISSING` (required)
   or `OPTIONAL`, with the command that fixes it. Do not reinstall what is already `OK`.
2. **Ask the user** before installing programs and before large downloads (the Godot export templates are ~1 GB).
3. **After a `winget` install, open a new terminal** (PATH only refreshes in new processes) and run the check again.
4. **Never open Godot with a window from the terminal.** Use `--headless` to import and `tools/validate.py` for
   screenshots (hidden window).
5. No Python yet? The check needs it: install Python first (step 1), then run it.

## Dependency table

| Dependency | Version | What for | Required | Install (Windows) |
|---|---|---|---|---|
| Git | any | clone the repository | yes | `winget install -e --id Git.Git` |
| Python | 3.10+ | `tools/*.py` (validation, terrain, textures, checks) | yes | `winget install -e --id Python.Python.3.12` |
| numpy, Pillow, scipy, PyYAML | recent | generators and checks in `tools/` | yes | `python -m pip install numpy Pillow scipy PyYAML` |
| Node.js | 18+ (LTS) | Sculta (`npx -y sculta-3d`) and the MCP servers | yes | `winget install -e --id OpenJS.NodeJS.LTS` |
| Godot | **4.7.2** exactly | engine, scene, screenshots, export | yes | `winget install -e --id GodotEngine.GodotEngine --version 4.7.2` |
| Godot 4.7.2 export templates | 4.7.2 | web build (`--export-release "Web"`) | web only | see step 5 |
| ffmpeg | any | record the film (`tools/gravar_video.ps1`) | no | `winget install -e --id Gyan.FFmpeg` |
| Claude Code | current | drive the pipeline through skills and agents | recommended | <https://claude.com/claude-code> |

Sculta **does not need installing**: `npx -y sculta-3d` downloads and runs the version published on npm.

The pipeline is developed and tested on **Windows 11**. On macOS and Linux, install the same versions with the
system package manager and point the `GODOT` variable at the executable (see step 4); `tools/gravar_video.ps1` is
Windows only.

## Step by step

### 1. Python and packages

```powershell
winget install -e --id Python.Python.3.12
```

Open a new terminal, then:

```powershell
python -m pip install numpy Pillow scipy PyYAML
```

Check: `python --version` prints 3.10 or later. If `python` opens the Microsoft Store, use `py` instead of `python`
or turn the alias off in *Settings → Apps → App execution aliases*.

### 2. Clone the repository

```powershell
winget install -e --id Git.Git
git clone https://github.com/LucasArcega/agentic-3d.git
cd agentic-3d
python tools/check_setup.py
```

From here on, the check output says what is missing.

### 3. Node.js (Sculta)

```powershell
winget install -e --id OpenJS.NodeJS.LTS
```

New terminal, then check that Sculta compiles (downloads `sculta-3d` once):

```powershell
python tools/check_setup.py --sculta
```

### 4. Godot 4.7.2

```powershell
winget install -e --id GodotEngine.GodotEngine --version 4.7.2
```

The version must be **exactly 4.7.2** (scenes and the GI cache depend on it). The scripts look for the executable in
this order: the `GODOT` environment variable, the winget default path
(`%LOCALAPPDATA%\Microsoft\WinGet\Packages\GodotEngine.GodotEngine_Microsoft.Winget.Source_8wekyb3d8bbwe\Godot_v4.7.2-stable_win64_console.exe`)
and PATH. If you installed it another way (zip, Steam, macOS/Linux), set the variable:

```powershell
setx GODOT "C:\path\to\Godot_v4.7.2-stable_win64_console.exe"
```

First import of the project (creates `.godot/`, no window; run it **twice**, the second pass resolves dependencies
between resources):

```powershell
& $env:GODOT --headless --path . --import
```

Without the `GODOT` variable, use the winget path above instead of `$env:GODOT`.

### 5. Export templates (web build only)

Only needed for `--export-release "Web"` and the `web-check` skill. ~1 GB download: confirm with the user.

```powershell
$v = "4.7.2"
$zip = "$env:TEMP\godot_templates_$v.zip"
Invoke-WebRequest "https://github.com/godotengine/godot/releases/download/$v-stable/Godot_v$v-stable_export_templates.tpz" -OutFile $zip
Expand-Archive $zip "$env:TEMP\godot_templates_$v" -Force
$dst = "$env:APPDATA\Godot\export_templates\$v.stable"
New-Item -ItemType Directory -Force $dst | Out-Null
Copy-Item "$env:TEMP\godot_templates_$v\templates\*" $dst -Force
```

Manual alternative: open the Godot editor → *Editor → Manage Export Templates → Download and Install*.

### 6. ffmpeg (optional, video only)

```powershell
winget install -e --id Gyan.FFmpeg
```

`tools/gravar_video.ps1` looks for `ffmpeg` on PATH and, failing that, at `C:\ffmpeg\ffmpeg.exe`.

### 7. The agent's MCP servers

`.mcp.json` already declares the servers; Claude Code asks whether to enable them the first time it opens the folder.

| Server | What for | Requires |
|---|---|---|
| `sculta` | compile and inspect `.sculta` straight from the agent (`mcp__sculta__eval`, `inspect`) | Node.js |
| `hullyeah` | companion 3D tool through npx | Node.js |
| `elevenlabs` | audio/voice (optional) | your own account; authorize with `/mcp` |

None of these is required to run the scene: without MCP, the agent uses `npx -y sculta-3d` from the terminal.

### 8. Check that everything works

```powershell
python tools/check_setup.py --sculta
python tools/validate.py draculas_castle
```

The second line renders the cameras on desktop and web with the window hidden and writes
`build/validate/draculas_castle/contact.png`. Finishing with no engine errors = installation done.

## Common problems

| Symptom | Cause | Fix |
|---|---|---|
| `python`/`node`/`winget` "not recognized" right after installing | stale PATH in the terminal | open a new terminal |
| `python` opens the Microsoft Store | Windows alias | use `py` or turn the alias off |
| `Godot 4.7.2` MISSING with Godot installed | other version or non-default path | install 4.7.2 and/or `setx GODOT "<exe>"` |
| Black/pink screenshots or missing resources on the first validation | project not imported yet | `--headless --import` twice (step 4) |
| `No export template found` | templates missing or another version | step 5 (folder `4.7.2.stable`) |
| `npx` hangs or fails | network/proxy blocking npmjs.org | allow access to the npm registry |
| Web runs at low FPS | normal on first load; the browser uses the integrated GPU | see `docs/desempenho.md` (Portuguese) |

Next: [pipeline overview](pipeline.md), [modeling in Sculta](sculta.md),
[validation and export](../validacao-e-exportacao.md) (Portuguese).
