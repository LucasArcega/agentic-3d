---
name: realism-audit
description: Use when the user wants the "next level" of realism for a project, asks whether an external tool (Blender, another renderer) is needed, or after a big milestone - takes fresh screenshots (desktop only at realism level 4) with image metrics, gets an unbiased critique plus the level-4 gate (and reference comparison if there is a real reference), sorts every gap by which lever fixes it (Sculta shape, material library, climate preset, GI/AO, scene life, or a Blender bake step) and ends with a numbered menu by impact/cost. Diagnosis only; changes come after the user picks.
---

# Auditoria de realismo: onde está a distância e qual alavanca resolve

Objetivo: decidir **com prints**, não por intuição, o que fazer para subir o realismo, e se alguma lacuna só se
resolve fora da pipeline atual (ex.: Blender). Não muda nada no projeto.

## Passos
0. **Alvo:** o nível 4 (ultra-realista, look Octane) é **só desktop**; com `"realism_level": 4` no `validate.json`
   o `validate.py` pula a web e cobra o orçamento de imagem. Regras: `.claude/rules/realismo-nivel-4.md`.
1. **Prints novos** (skill `validate`): `python tools/validate.py <p>` em segundo plano. Leia a tabela
   "Image (desktop)" do `report.md` (preto esmagado, estouro, dominante de cor): é a parte medida da auditoria. Precisa haver enquadramento de
   perto **e** de longe; se o `validate.json` só tiver um tipo, rode `--shots=` extras com `--cam=` antes de concluir.
   Print antigo não serve (o relatório tem que ser desta rodada, sem timeout).
2. **Referência real** (opcional, recomendado): se o projeto imita algo real e não há `"ref"` nos shots, peça ao agente
   `reference-scout` fotos/proporções; com uma imagem de mesma câmera, use `"ref"` no `validate.json`.
3. **Crítica sem viés:** agente `visual-reviewer` (Opus) em modo `crítica` + **portão do nível 4** (e `referência` se houver `*_vs_ref.png`),
   só com os PNGs e a intenção. Peça que cada problema venha com: elemento, perto/longe, desktop/web/ambos (nível 4: só desktop), severidade.
   Não passe sua hipótese (ex.: "acho que falta Blender").
   **Portão = 3 revisores em paralelo** com o mesmo pedido; cada item decide por maioria (um só oscila ~2 itens entre
   rodadas iguais). Respeite o `"realism_mode"` do `validate.json`: em `photo` (padrão) a referência só fixa câmera e
   composição; em `match` o aceite é a tabela "Match (reference)" do `report.md` (silhueta, cor por região, SSIM, com o
   overlay `<shot>_match.png`) e os revisores só apontam onde corrigir
   (`.claude/rules/realismo-nivel-4.md`, "Dois modos").
4. **Classificar cada lacuna** pela tabela abaixo. Uma lacuna pode ter mais de uma alavanca: fique com a mais barata
   que resolve.
5. **Responder ao usuário** com um menu numerado (impacto × custo), cada item com: lacuna, alavanca, custo estimado,
   efeito nos 24 FPS do desktop (e na web, se o projeto for de nível < 4). Marque explicitamente quais itens exigem Blender e por quê.
6. O resultado e a escolha do usuário entram na nota de sessão (`session-wrapup`). Lacuna nova que se repete vira
   regra em `.claude/rules/realismo-nivel-4.md` (e item do portão no `visual-reviewer`).

## Lacuna → alavanca

| Lacuna vista no print | Alavanca na pipeline | Onde |
|---|---|---|
| Silhueta/proporção errada, arestas perfeitas demais, parede fina | Geometria no `.sculta` | skill `sculta-part`, `docs/sculta.md` |
| Superfície chapada, repetição de textura, sem sujeira/musgo | Biblioteca de materiais (triplanar, variação, envelhecimento) e `ArchDetail` | `docs/materiais.md`, skill `add-material` |
| Exposição, céu, névoa, cor geral "de CG" | Preset de clima | skill `new-climate-preset`, `docs/ambiente-e-luz.md` |
| Preto esmagado, dominante de cor, sombra dura de luz pequena | Preset de clima (exposição, AgX, ambiente) e luzes da cena (`light_size`, glow) | `docs/ambiente-e-luz.md` |
| Cantos sem sombra de contato, luz indireta fraca | VoxelGI/SDFGI/`AOVolume` (recalcular `--bake-gi`) | `docs/ambiente-e-luz.md`, `docs/cenario-externo.md` |
| Cenário vazio, sem escala, sem vida | Vegetação, props, detalhes de vida | `docs/cenario-externo.md` |
| Entalhe único de uma superfície plana ou quase (glifos, friso, painel, inscrição) | Painel de relevo: `<painel>.relief.json` → `tools/relief_panel.py` (recorte da referência ou formas) | skill `item-match` §3 |
| Figura com proporção errada (cabeça pequena, ombro estreito) apesar de "musculosa" | Proporção medida: `tools/figure_rows.py` → `joints`/`pose_scale` do `.body.json` | `.claude/rules/staged-match.md`, regra 7 |
| **Detalhe fino de perto** (pedra saliente, entalhe, juntas fundas) que parallax/normal da biblioteca não dá e geometria real estoura triângulos | **Candidato Blender:** bake de malha densa → normal/AO de uma malha simples | ver "Etapa Blender" |
| **Forma orgânica** (estátua, rosto, rocha esculpida) que o Sculta não chega nem com o `sculta-modeler` no Opus | **Candidato Blender:** escultura/remesh por script | ver "Etapa Blender" |
| Textura esticando em peça curva/irregular onde triplanar não serve | **Candidato Blender:** desdobrar UV (Smart UV Project) por script | ver "Etapa Blender" |

## Regra de decisão para o Blender
Só recomende integrar se houver **pelo menos uma lacuna de severidade alta** cuja única alavanca é "Candidato Blender".
Se as lacunas altas se resolvem com Sculta, materiais ou preset, faça isso antes: é mais barato e já é regenerável.

## Etapa Blender (quando a regra acima passar)
- Instalado: `C:\Program Files\Blender Foundation\Blender 4.5\blender.exe` (LTS, via winget; extensão MPFB para corpo humano base). Sempre `-b` (sem janela, mesma regra do
  Godot oculto) e `--python tools/<script>.py -- <args>`; nada de abrir a interface.
- Entra como **etapa opcional** entre o `.glb` do Sculta e o import do Godot, gravando em `projetos/<p>/gerado/`
  (restrição 6: regenerável por comando; registrar na skill `regenerate` e em `docs/pipeline.md`).
- Saída para o Godot: `.glb` com UV2/normal map ou textura de lightmap; materiais continuam vindo da
  `MaterialLibrary` (restrição 3), o Blender só fornece mapas.
- Medir antes de aceitar: `--full` (FPS do desktop) e prints. Bônus: render do mesmo `.glb` e câmera no Cycles como
  gabarito de luz (o que um traçador de caminhos faria) para comparar com o Godot.
