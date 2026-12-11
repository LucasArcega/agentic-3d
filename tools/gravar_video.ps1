# Records a scene to MP4 video via Godot's Movie Maker (frame by frame, fixed time step) + ffmpeg.
# Usage: powershell -File tools/gravar_video.ps1 [-Cena projetos/draculas_castle/castelo.tscn] [-Segundos 60]
#      [-Fps 24] [-Largura 1920] [-Altura 1080] [-Saida build/video/castelo.mp4] [-ManterAvi] [-Show]
# The Godot window is hidden by default (it still renders); -Show displays it.
# Parameter names (-Cena, -Segundos, -Largura, -Altura, -Saida, -ManterAvi) are the CLI: renamed in phase 2.
# Godot writes AVI (MJPEG + the scene's PCM audio); ffmpeg converts it to H.264 (CRF 18) + AAC.
param(
	[string]$Cena = "projetos/draculas_castle/castelo.tscn",
	[double]$Segundos = 60,
	[int]$Fps = 24,
	[int]$Largura = 1920,
	[int]$Altura = 1080,
	[string]$Saida = "build/video/castelo.mp4",
	[switch]$ManterAvi,
	[switch]$Show
)
$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
Set-Location $root

$godot = Join-Path $env:LOCALAPPDATA "Microsoft\WinGet\Packages\GodotEngine.GodotEngine_Microsoft.Winget.Source_8wekyb3d8bbwe\Godot_v4.7.2-stable_win64_console.exe"
$ffmpeg = (Get-Command ffmpeg -ErrorAction SilentlyContinue).Source
if (-not $ffmpeg) { $ffmpeg = "C:\ffmpeg\ffmpeg.exe" }
if (-not (Test-Path $ffmpeg)) { throw "ffmpeg not found (PATH or C:\ffmpeg)" }

$dir = Split-Path -Parent $Saida
New-Item -ItemType Directory -Force $dir | Out-Null
$avi = [IO.Path]::ChangeExtension($Saida, ".avi")
$frames = [int][Math]::Round($Segundos * $Fps)

Write-Host "Recording $frames frames ($Segundos s at $Fps fps, ${Largura}x$Altura) -> $avi"
# Movie Maker records at the project's viewport size (1280x720) and ignores --resolution; a temporary override.cfg
# pins the viewport to the requested size (stretch "viewport": renders at that resolution even if the window is smaller than the screen).
$override = Join-Path $root "override.cfg"
if (Test-Path $override) { throw "override.cfg already exists; remove it before recording" }
$cfg = "[display]`n`nwindow/size/viewport_width=$Largura`nwindow/size/viewport_height=$Altura`nwindow/stretch/mode=`"viewport`"`n"
[IO.File]::WriteAllText($override, $cfg)
try {
	$style = if ($Show) { "Normal" } else { "Hidden" }
	# The *_console.exe is a launcher whose child window ignores Hidden: start the GUI exe directly when hiding.
	$exe = if ($Show) { $godot } else { $godot -replace "_console\.exe$", ".exe" }
	$p = Start-Process -FilePath $exe -WorkingDirectory $root -WindowStyle $style -Wait -PassThru `
		-ArgumentList @("--path", ".", "--write-movie", $avi, "--fixed-fps", $Fps, "--quit-after", $frames, $Cena)
	if ($p.ExitCode -ne 0) { Write-Warning "Godot exit code $($p.ExitCode)" }
} finally {
	Remove-Item $override
}
if (-not (Test-Path $avi)) { throw "Godot did not produce $avi" }

Write-Host "Converting -> $Saida"
& $ffmpeg -y -hide_banner -loglevel error -i $avi -c:v libx264 -preset slow -crf 18 -pix_fmt yuv420p -movflags +faststart -c:a aac -b:a 192k $Saida
if ($LASTEXITCODE -ne 0) { throw "ffmpeg failed" }
if (-not $ManterAvi) { Remove-Item $avi }
$ffprobe = Join-Path (Split-Path -Parent $ffmpeg) "ffprobe.exe"
if (Test-Path $ffprobe) {
	$dur = [double](& $ffprobe -v error -show_entries format=duration -of csv=p=0 $Saida)
	$audio = & $ffprobe -v error -select_streams a -show_entries stream=codec_name -of csv=p=0 $Saida
	if ([Math]::Abs($dur - $Segundos) -gt 1) { Write-Warning "duration $dur s, expected $Segundos s" }
	if (-not $audio) { Write-Warning "no audio stream" }
	Write-Host ("Checked: {0:N1} s, audio: {1}" -f $dur, $(if ($audio) { $audio } else { "none" }))
}
Write-Host ("Done: {0} ({1:N1} MB)" -f $Saida, ((Get-Item $Saida).Length / 1MB))
