# The trailer: the four films recorded by the shot harness and joined in order into trailer.mp4 (1920x1080, 30 a second),
# with every voiced line of dialogue at the moment it appears and the song under it all (take 2 of docs/music/trailer, chosen
# by the user; -Music names another, -Music "" none).
#   powershell -File tools/ShotHarness/films/make-trailer.ps1 [-Out <dir>] [-Music <song.wav>] [-MusicVolume 0.5] [-SkipFilms]
# -SkipFilms joins the films already in the out dir again (another song, another volume) without recording them.
# Needs ffmpeg on the PATH (winget install Gyan.FFmpeg) and the voice pack in voice/en. Run from the repository's root.
param([string]$Out = "$env:TEMP\pokemon-trailer", [string]$Music = "docs/music/trailer/take2.ogg", [double]$MusicVolume = 0.5, [switch]$SkipFilms)

$ErrorActionPreference = "Stop"
$films = "tools/ShotHarness/films"
$order = @(
    @{ Scenario = "twinleaf";     Clips = @("twinleaf/twinleaf_evening.mp4") },
    @{ Scenario = "battle";       Clips = @("battle/battle.mp4") },
    @{ Scenario = "legendaries";  Clips = @("legendaries/dialga.mp4", "legendaries/palkia.mp4") },
    @{ Scenario = "spear_pillar"; Clips = @("spear_pillar/spear_pillar.mp4") }
)

New-Item -ItemType Directory -Force $Out | Out-Null
if (-not $SkipFilms) {
dotnet build tools/ShotHarness -c Release | Out-Null
$scenarios = $order | ForEach-Object { "$films/$($_.Scenario).scn" }
dotnet run --project tools/ShotHarness -c Release --no-build -- $Out run @scenarios
if ($LASTEXITCODE -ne 0) { throw "a film failed: see the lines above" }
}

# The clips one after another, each faded in and out over a third of a second
$list = Join-Path $Out "trailer-clips.txt"
$faded = @()
$i = 0
foreach ($clip in ($order | ForEach-Object { $_.Clips })) {
    $src = Join-Path $Out $clip
    $length = [double](ffprobe -v error -show_entries format=duration -of csv=p=0 $src)
    $dst = Join-Path $Out ("part{0:00}.mp4" -f $i++)
    ffmpeg -loglevel error -y -i $src -vf "fade=t=in:st=0:d=0.33,fade=t=out:st=$($length - 0.33):d=0.33" -af "afade=t=in:st=0:d=0.2,afade=t=out:st=$($length - 0.2):d=0.2" -c:v libx264 -preset slow -crf 16 -pix_fmt yuv420p -c:a aac -b:a 192k -ar 48000 $dst
    $faded += "file '$($dst -replace '\\', '/')'"
}
Set-Content -Encoding ascii $list $faded
$joined = Join-Path $Out "trailer-voices.mp4"
ffmpeg -loglevel error -y -f concat -safe 0 -i $list -c copy $joined
$trailer = Join-Path $Out "trailer.mp4"
if ($Music -eq "") {
    Copy-Item $joined $trailer -Force
} else {
    # The song under the voices, cut to the trailer's length and faded out over its last two seconds
    $total = [double](ffprobe -v error -show_entries format=duration -of csv=p=0 $joined)
    $inv = [Globalization.CultureInfo]::InvariantCulture
    $fadeAt = ($total - 2).ToString($inv)
    $vol = $MusicVolume.ToString($inv)
    ffmpeg -loglevel error -y -i $joined -i $Music -filter_complex "[1:a]aresample=48000,volume=$vol,afade=t=out:st=$($fadeAt):d=2[m];[0:a][m]amix=inputs=2:duration=first:normalize=0[a]" -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k $trailer
}
Write-Host "wrote $trailer"
