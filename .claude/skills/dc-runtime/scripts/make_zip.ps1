<#
  Build a spec download zip from a manifest (keep this file ASCII-only: Windows PowerShell 5.1
  reads BOM-less scripts in the system code page).

  Manifest: UTF-8 text, one "source<TAB>entry" per line, '#' starts a comment.
    source = file path, relative to the current directory (run from the repo root) or absolute
    entry  = path inside the zip; '\' is converted to '/'
  Usage (repo root):
    powershell -NoProfile -ExecutionPolicy Bypass -File .claude/skills/dc-runtime/scripts/make_zip.ps1 `
      -Manifest <list.txt> -Out <x.zip> [-Verify]
  -Verify extracts the new zip to a temp folder and prints that folder, so the pages can be opened offline.
#>
param(
  [Parameter(Mandatory = $true)][string]$Manifest,
  [Parameter(Mandatory = $true)][string]$Out,
  [switch]$Verify
)
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.IO.Compression, System.IO.Compression.FileSystem

$cwd = (Get-Location).Path
$items = New-Object System.Collections.ArrayList
$seen = @{}
$lineNo = 0
foreach ($line in [IO.File]::ReadAllLines([IO.Path]::Combine($cwd, $Manifest), [Text.Encoding]::UTF8)) {
  $lineNo++
  $t = $line.Trim()
  if ($t -eq '' -or $t.StartsWith('#')) { continue }
  $parts = $line.Split("`t")
  if ($parts.Count -ne 2) { throw "manifest line ${lineNo}: expected 'source<TAB>entry'" }
  $src = [IO.Path]::Combine($cwd, $parts[0].Trim())
  $entry = $parts[1].Trim().Replace('\', '/').TrimStart('/')
  if (-not (Test-Path -LiteralPath $src -PathType Leaf)) { throw "manifest line ${lineNo}: file not found: $src" }
  if ($seen.ContainsKey($entry)) { throw "manifest line ${lineNo}: duplicate entry: $entry" }
  $seen[$entry] = $true
  [void]$items.Add(@($src, $entry))
}
if ($items.Count -eq 0) { throw 'manifest is empty' }

$outFull = [IO.Path]::GetFullPath([IO.Path]::Combine($cwd, $Out))
if (Test-Path -LiteralPath $outFull) { Remove-Item -LiteralPath $outFull -Force }
$zip = [IO.Compression.ZipFile]::Open($outFull, 'Create')
try {
  foreach ($it in $items) {
    [void][IO.Compression.ZipFileExtensions]::CreateEntryFromFile($zip, $it[0], $it[1], 'Optimal')
  }
} finally {
  $zip.Dispose()
}
$kb = [math]::Round((Get-Item -LiteralPath $outFull).Length / 1KB)
"OK`t$($items.Count) files`t$kb KB`t$outFull"

if ($Verify) {
  $dir = Join-Path ([IO.Path]::GetTempPath()) ('zipcheck-' + [IO.Path]::GetFileNameWithoutExtension($outFull) + '-' + (Get-Date -Format 'HHmmss'))
  [IO.Compression.ZipFile]::ExtractToDirectory($outFull, $dir)
  "EXTRACTED`t$dir"
}
