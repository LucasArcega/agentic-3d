# ORIGEM

- **O quê:** Z-Anatomy, atlas anatômico em Blender (`Z-Anatomy/Startup.blend`, 307 MB, ~7 mil objetos): sistema
  esquelético (2218), **sistema muscular (894 músculos individuais)**, inserções musculares (705), articulações e
  regiões do corpo, com nomes da Terminologia Anatomica. Derivado do BodyParts3D.
- **Fonte:** https://github.com/Z-Anatomy/Models-of-human-anatomy (`Z-Anatomy.zip`, 86,7 MB, sem conta).
  Baixado em 2026-12-13, extraído aqui e o `.zip` apagado.
- **Licença:** CC BY-SA 4.0 (termos em https://docs.google.com/document/d/1peWW_7IiVgTTAwcI_auv38YSJ6qGWRuTMxzzhkRpXIk ;
  BodyParts3D CC BY-SA 2.1 JP; partes do ouvido interno e do rim NC). Crédito obrigatório; malha derivada que entrar
  no git herda CC BY-SA. Por isso fica fora do git, só este arquivo é versionado.
- **Atenção:** o `.zip` é um template de aplicativo do Blender (`__init__.py`, `Anatomy-shortcuts.py`): **não**
  instalar nem rodar esses scripts. Abrir o `.blend` com `--factory-startup --disable-autoexec`.
- **Refazer:** manter o `.gdignore` desta pasta (sem ele o `--import` do Godot tenta abrir o `.blend` e trava); baixar `https://github.com/Z-Anatomy/Models-of-human-anatomy/raw/master/Z-Anatomy.zip` e extrair aqui.
- **Uso:** referência de volume e encaixe dos músculos (deltoide, bíceps, peitoral, reto abdominal...) para esculpir
  sobre o corpo MPFB com `bx_sculpt` ou projetar (Shrinkwrap); a média é um adulto comum, não heroico. Ver
  `docs/anatomia.md`.
