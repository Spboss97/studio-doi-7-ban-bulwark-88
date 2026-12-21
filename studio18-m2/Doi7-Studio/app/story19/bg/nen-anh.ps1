# Shrink ChatGPT backgrounds: every mNNN.png here becomes mNNN.jpg, 1280 wide, quality 86 (Windows System.Drawing, nothing to install).
Add-Type -AssemblyName System.Drawing
$dir = Split-Path -Parent $MyInvocation.MyCommand.Path
$codec = [System.Drawing.Imaging.ImageCodecInfo]::GetImageEncoders() | Where-Object { $_.MimeType -eq 'image/jpeg' }
$par = New-Object System.Drawing.Imaging.EncoderParameters 1
$par.Param[0] = New-Object System.Drawing.Imaging.EncoderParameter ([System.Drawing.Imaging.Encoder]::Quality, [long]86)
Get-ChildItem $dir -Filter 'm???.png' | ForEach-Object {
  $src = [System.Drawing.Image]::FromFile($_.FullName)
  $w = [Math]::Min(1280, $src.Width); $h = [int]($src.Height * $w / $src.Width)
  $bmp = New-Object System.Drawing.Bitmap $w, $h
  $g = [System.Drawing.Graphics]::FromImage($bmp); $g.InterpolationMode = 'HighQualityBicubic'; $g.DrawImage($src, 0, 0, $w, $h); $g.Dispose()
  $out = [IO.Path]::ChangeExtension($_.FullName, '.jpg'); $bmp.Save($out, $codec, $par); $bmp.Dispose(); $src.Dispose()
  '{0} -> {1} KB' -f $_.Name, [int]((Get-Item $out).Length / 1024)
}
