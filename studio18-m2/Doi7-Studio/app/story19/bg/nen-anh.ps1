# Shrink the painted backgrounds: every mNNN.png here becomes mNNN.jpg, 1280 wide, quality 86 (Windows System.Drawing, nothing to install).
Add-Type -AssemblyName System.Drawing
$dir = Split-Path -Parent $MyInvocation.MyCommand.Path
$codec = [System.Drawing.Imaging.ImageCodecInfo]::GetImageEncoders() | Where-Object { $_.MimeType -eq 'image/jpeg' }
$par = New-Object System.Drawing.Imaging.EncoderParameters 1
$par.Param[0] = New-Object System.Drawing.Imaging.EncoderParameter ([System.Drawing.Imaging.Encoder]::Quality, [long]86)
# The painter sometimes leaves a light one-colour frame round the scene: find how deep it goes and keep what is inside.
function Test-Line($im, $x0, $y0, $dx, $dy) {
  $r = @(); $gr = @(); $bl = @()
  for ($i = 1; $i -lt 40; $i++) { $c = $im.GetPixel([int]($x0 + $dx * $i / 40), [int]($y0 + $dy * $i / 40)); $r += [int]$c.R; $gr += [int]$c.G; $bl += [int]$c.B }
  $mr = ($r | Sort-Object)[19]; $mg = ($gr | Sort-Object)[19]; $mb = ($bl | Sort-Object)[19]
  if (($mr + $mg + $mb) / 3 -lt 130) { return $false }
  $same = 0; for ($i = 0; $i -lt 39; $i++) { if ([Math]::Abs($r[$i] - $mr) + [Math]::Abs($gr[$i] - $mg) + [Math]::Abs($bl[$i] - $mb) -lt 60) { $same++ } }
  return $same -ge 35
}
function Get-Frame($im) {
  $W = $im.Width - 1; $H = $im.Height - 1; $max = [int]($H * 0.06); $d = @(0, 0, 0, 0)
  for ($s = 0; $s -lt 4; $s++) {
    for ($k = 1; $k -le $max; $k += 2) {
      $hit = switch ($s) { 0 { Test-Line $im 0 $k $W 0 } 1 { Test-Line $im 0 ($H - $k) $W 0 } 2 { Test-Line $im $k 0 0 $H } 3 { Test-Line $im ($W - $k) 0 0 $H } }
      if ($hit) { $d[$s] = $k + 4 } elseif ($k -gt $d[$s] + 4) { break }
    }
  }
  if (@($d | Where-Object { $_ -gt 0 -and $_ -lt $max }).Count -lt 3) { $d = @(0, 0, 0, 0) }   # a frame goes round, a tree may cover one side; snow or sky along one or two is not one
  elseif ($name) { "   $name frame cut: $($d -join ' ')" | Out-Host }
  return New-Object System.Drawing.Rectangle $d[2], $d[0], ($im.Width - $d[2] - $d[3]), ($im.Height - $d[0] - $d[1])
}
Get-ChildItem $dir -Filter 'm???.png' | ForEach-Object {
  $name = $_.Name; $src = [System.Drawing.Bitmap]::FromFile($_.FullName)
  $w = [Math]::Min(1280, $src.Width); $h = [int]($src.Height * $w / $src.Width)
  $bmp = New-Object System.Drawing.Bitmap $w, $h
  $g = [System.Drawing.Graphics]::FromImage($bmp); $g.InterpolationMode = 'HighQualityBicubic'; $cut = Get-Frame $src; $g.DrawImage($src, (New-Object System.Drawing.Rectangle 0, 0, $w, $h), $cut, [System.Drawing.GraphicsUnit]::Pixel); $g.Dispose()
  $out = [IO.Path]::ChangeExtension($_.FullName, '.jpg'); $bmp.Save($out, $codec, $par); $bmp.Dispose(); $src.Dispose()
  '{0} -> {1} KB' -f $_.Name, [int]((Get-Item $out).Length / 1024)
}
