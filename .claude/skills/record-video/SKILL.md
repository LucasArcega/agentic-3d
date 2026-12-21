---
name: record-video
description: Use when the user asks for a video, MP4, trailer or recording of a scene - runs tools/gravar_video.ps1 (Godot Movie Maker, hidden window, + ffmpeg) in the background and checks duration and audio of the result.
---

# Gravar vídeo

Referência: seção "Vídeo MP4" de `docs/validacao-e-exportacao.md`.

## Passos
1. Só a pedido do usuário: 60 s de castelo no Forward+ levam ~9 min e ocupam a GPU (não rodar validação junto).
2. Comando (janela oculta por padrão; `-Show` mostra):
   `powershell -ExecutionPolicy Bypass -File tools/gravar_video.ps1 [-Cena <tscn>] [-Segundos 60] [-Fps 24]
   [-Largura 1920] [-Altura 1080] [-Saida build/video/<nome>.mp4] [-ManterAvi]`
   Rodar em segundo plano (`run_in_background`) e esperar a notificação.
3. O script já confere com ffprobe: duração ±1 s do pedido e existência de faixa de áudio (aviso `WARNING` se não).
   Já aconteceu de parar em 44 s sem erro: se houver aviso de duração, ler o log e repetir.
4. Calcule o ponto médio pelo ffprobe. Para conferir o conteúdo extraia um quadro:
   `python tools/video_frame.py <mp4> <novo_quadro.png>` e olhar o PNG.
5. Entregar pelo mecanismo de anexos disponível ou link local (o arquivo fica em `build/video/`, fora do git).
6. Parâmetros em português (`-Cena`, `-Segundos`...) são contrato até a fase 2 da tradução.
