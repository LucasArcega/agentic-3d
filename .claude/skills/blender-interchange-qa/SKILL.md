---
name: blender-interchange-qa
description: Verify round-trip fidelity of a delivered GLB, FBX or USDZ by re-importing and comparing with its source.
license: MIT
metadata:
  author: blender-agent-skills
  version: "2.0.0"
---

# blender-interchange-qa

Use `check_export` em processo limpo. Para GLB de cena confira também os dois imports e o render Godot, com escala, eixos, UVs e materiais corretos.

Consulte [o guia técnico](UPSTREAM.md) nesta pasta para o procedimento. Siga as escolhas locais de versão, escopo, janelas e ferramentas de `blender-director` antes das sugestões externas. Se a ponte MCP não estiver disponível, use CLI quando equivalente. Não abra nem altere outra sessão.
