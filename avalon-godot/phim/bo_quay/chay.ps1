param([string]$viec, [Parameter(ValueFromRemainingArguments = $true)][string[]]$phim)
. "$PSScriptRoot\chung.ps1"
if (-not $phim) { $phim = @((Read-Host 'Phim nao (vi du 9a)')) }
$them = @(); if ($viec -eq 'quay') { $them = 'gpu=1', 's=48' }
& $PY "$PSScriptRoot\bo_quay.py" $viec @phim @them
