---
name: regenerate
description: Regenerate changed 3D project assets, including Blender generators, Sculta, terrain and dependent outputs, before validation.
---

# Regenerar o que depende do que mudou

Use `asset-build` e a seção Regenerar do LEIAME. Confira `python tools/build.py <p> --dry-run`. Para as dependências da cena use `python tools/build.py <p> --changed --validate`. Se estiver iterando um único elemento selecione os alvos afetados com --target. Na forma e no entalhe adicione --clay e adie o bake. Execute `validate` com os shots da etapa e leia o resultado atual.

Sem manifesto, registre a cadeia local em build.json conforme `docs/workflows.md`. Inclua relevo antes da trilha, geradores antes dos .sculta, arquivos de seções antes de vestimentas, mapas e painéis antes dos imports. Faça dois imports após entradas novas. Use --bake só em cenas com suporte, --full para medir desempenho e `web-check` apenas em entregas web elegíveis. Registre comandos e métricas com `session-wrapup`. Gravação de vídeo é separada, oculta por padrão e só a pedido.
