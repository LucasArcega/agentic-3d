# Grava uma cena em vídeo MP4 pelo Movie Maker do Godot (quadro a quadro, tempo fixo) + ffmpeg.
# Uso: powershell -File tools/gravar_video.ps1 [-Cena projetos/draculas_castle/castelo.tscn] [-Segundos 60]
#      [-Fps 24] [-Largura 1920] [-Altura 1080] [-Saida build/video/castelo.mp4] [-ManterAvi]
# O Godot grava AVI (MJPEG + áudio PCM da cena); o ffmpeg converte para H.264 (CRF 18) + AAC.
param(
	[string]$Cena = "projetos/draculas_castle/castelo.tscn",
	[double]$Segundos = 60,
	[int]$Fps = 24,
	[int]$Largura = 1920,
	[int]$Altura = 1080,
	[string]$Saida = "build/video/castelo.mp4",
	[switch]$ManterAvi
)
$ErrorActionPreference = "Stop"
$raiz = Split-Path -Parent $PSScriptRoot
Set-Location $raiz

$godot = Join-Path $env:LOCALAPPDATA "Microsoft\WinGet\Packages\GodotEngine.GodotEngine_Microsoft.Winget.Source_8wekyb3d8bbwe\Godot_v4.7.2-stable_win64_console.exe"
$ffmpeg = (Get-Command ffmpeg -ErrorAction SilentlyContinue).Source
if (-not $ffmpeg) { $ffmpeg = "C:\ffmpeg\ffmpeg.exe" }
if (-not (Test-Path $ffmpeg)) { throw "ffmpeg não encontrado (PATH ou C:\ffmpeg)" }

$dir = Split-Path -Parent $Saida
New-Item -ItemType Directory -Force $dir | Out-Null
$avi = [IO.Path]::ChangeExtension($Saida, ".avi")
$quadros = [int][Math]::Round($Segundos * $Fps)

Write-Host "Gravando $quadros quadros ($Segundos s a $Fps fps, ${Largura}x$Altura) -> $avi"
# O Movie Maker grava o tamanho do viewport do projeto (1280x720) e ignora --resolution; override.cfg temporário
# fixa o viewport no tamanho pedido (stretch "viewport": renderiza nessa resolução mesmo com janela menor que a tela).
$override = Join-Path $raiz "override.cfg"
if (Test-Path $override) { throw "override.cfg já existe; remova antes de gravar" }
$cfg = "[display]`n`nwindow/size/viewport_width=$Largura`nwindow/size/viewport_height=$Altura`nwindow/stretch/mode=`"viewport`"`n"
[IO.File]::WriteAllText($override, $cfg)
try {
	& $godot --path . --write-movie $avi --fixed-fps $Fps --quit-after $quadros $Cena
} finally {
	Remove-Item $override
}
if (-not (Test-Path $avi)) { throw "Godot não gerou $avi" }

Write-Host "Convertendo -> $Saida"
& $ffmpeg -y -hide_banner -loglevel error -i $avi -c:v libx264 -preset slow -crf 18 -pix_fmt yuv420p -movflags +faststart -c:a aac -b:a 192k $Saida
if ($LASTEXITCODE -ne 0) { throw "ffmpeg falhou" }
if (-not $ManterAvi) { Remove-Item $avi }
Write-Host ("Pronto: {0} ({1:N1} MB)" -f $Saida, ((Get-Item $Saida).Length / 1MB))
