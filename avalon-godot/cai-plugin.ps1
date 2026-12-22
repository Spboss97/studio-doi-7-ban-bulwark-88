# cai-plugin.ps1 : puts the four RPG plugins into addons\, each at a fixed released version whose commit is checked
$ErrorActionPreference = 'Continue'; $here = $PSScriptRoot; $tmp = Join-Path $env:TEMP ('av-plugin-' + [guid]::NewGuid().ToString('N')); New-Item -ItemType Directory -Force "$here\addons", $tmp | Out-Null
$list = @(
  @('dialogic-godot/dialogic', '2.0-alpha-20', 'dialogic', 'e301e1bb5e62e6de22c6b7748c4372d0570bb4a7'),
  @('ramokz/phantom-camera', 'v0.12.1.1', 'phantom_camera', 'eca3b05b2124e6936b284b170eacd981b57da414'),
  @('bitbrain/beehave', 'v2.9.3', 'beehave', '773a5f6dd9b3433cdb8735ab35e9043d4cd60674'),
  @('peter-kish/gloot', 'v3.0.2', 'gloot', 'ce88b7adc7b952b4df8ebe4836339de334d0d0cc'))
foreach ($q in $list) {
  if (Test-Path "$here\addons\$($q[2])\plugin.cfg") { "co san $($q[2])"; continue }
  git -c advice.detachedHead=false -c core.autocrlf=false clone -q --depth 1 --branch $q[1] "https://github.com/$($q[0])" "$tmp\$($q[2])"
  if ((git -C "$tmp\$($q[2])" rev-parse HEAD) -ne $q[3]) { "SAI BAN $($q[2])"; exit 1 }
  Copy-Item -Recurse "$tmp\$($q[2])\addons\$($q[2])" "$here\addons\"; "da cai $($q[2]) $($q[1])"
}
