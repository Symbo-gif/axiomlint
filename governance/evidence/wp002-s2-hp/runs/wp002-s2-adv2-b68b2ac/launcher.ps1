# WP-002 S2 adversarial-probe launcher (independent auditor). Same host-exclusivity
# guard as TOOL-004 v2; fresh clone of the reviewed commit; harness runs on copies only.
param([string]$Commit, [string]$RunId, [string]$Harness, [string]$RetainedRun)
$ErrorActionPreference = 'Continue'
$base = Join-Path $env:TEMP "axiomlint-review\$RunId"
if (Test-Path $base) { 'RUN_DIR_EXISTS' ; exit 3 }
$out = Join-Path $base 'out'
$scratch = Join-Path $base 'scratch'
New-Item -ItemType Directory -Force $out | Out-Null
$now = Get-Date
$busy = @(); $stale = @()
foreach ($root in @((Join-Path $env:TEMP 'axiomlint-runs'), (Join-Path $env:TEMP 'axiomlint-review'))) {
  if (-not (Test-Path $root)) { continue }
  foreach ($d in Get-ChildItem -Directory $root) {
    if ($d.FullName -eq $base -or $d.Name -eq 'launchers') { continue }
    if (Test-Path (Join-Path $d.FullName 'DONE')) { continue }
    $last = (@($d) + @(Get-ChildItem -Recurse -Force $d.FullName -ErrorAction SilentlyContinue) | Sort-Object LastWriteTime -Descending | Select-Object -First 1).LastWriteTime
    $age = [math]::Round(($now - $last).TotalMinutes, 1)
    $line = "$($d.FullName) last_write=$($last.ToUniversalTime().ToString('o')) age_min=$age"
    if ($age -lt 30) { $busy += $line } else { $stale += $line }
  }
}
"checked_utc=$($now.ToUniversalTime().ToString('o'))" | Out-File -Encoding ascii "$out\exclusivity.txt"
foreach ($l in $stale) { "STALE_NOT_DELETED $l" | Out-File -Append -Encoding ascii "$out\exclusivity.txt" }
foreach ($l in $busy) { "ACTIVE $l" | Out-File -Append -Encoding ascii "$out\exclusivity.txt" }
(Get-FileHash -Algorithm SHA256 $PSCommandPath).Hash.ToLower() | Out-File -Encoding ascii "$out\launcher.sha256.txt"
Copy-Item $PSCommandPath "$out\launcher.ps1"
if ($busy.Count -gt 0) {
  'HOST_NOT_EXCLUSIVE' | Out-File -Encoding ascii "$out\error.txt"
  Compress-Archive -Path "$out\*" -DestinationPath "$base\out.zip" -Force
  'DONE' | Out-File -Encoding ascii "$base\DONE"
  exit 4
}
'exclusive=True' | Out-File -Append -Encoding ascii "$out\exclusivity.txt"
New-Item -ItemType Directory -Force $scratch | Out-Null
(Get-FileHash -Algorithm SHA256 $Harness).Hash.ToLower() | Out-File -Encoding ascii "$out\harness.sha256.txt"
Copy-Item $Harness "$out\adv_wp002_s2.py"
Set-Location $scratch
cmd /c "git -c http.sslBackend=openssl clone -q https://github.com/Symbo-gif/axiomlint ax > `"$out\clone.txt`" 2>&1"
Set-Location (Join-Path $scratch 'ax')
cmd /c "git checkout -q $Commit > `"$out\checkout.txt`" 2>&1"
cmd /c "git rev-parse HEAD > `"$out\head.txt`""
$head = (Get-Content "$out\head.txt").Trim()
if ($head -ne $Commit) { "HEAD_MISMATCH expected=$Commit actual=$head" | Out-File -Encoding ascii "$out\error.txt" }
else {
  cmd /c "python --version > `"$out\env.txt`" 2>&1 & git --version >> `"$out\env.txt`" 2>&1"
  $t0 = Get-Date
  cmd /c "python `"$out\adv_wp002_s2.py`" `"$((Get-Location).Path)`" `"$RetainedRun`" `"$out\adv_results.json`" > `"$out\adv.stdout.txt`" 2> `"$out\adv.stderr.txt`""
  "adv=$LASTEXITCODE seconds=$([math]::Round(((Get-Date)-$t0).TotalSeconds,1))" | Out-File -Encoding ascii "$out\exitcodes.txt"
  cmd /c "git status --porcelain=v1 --untracked-files=all > `"$out\status_after.txt`""
}
Set-Location $env:TEMP
Remove-Item -Recurse -Force $scratch
if (Test-Path $scratch) { 'SCRATCH_NOT_DELETED' | Out-File -Encoding ascii "$out\error.txt" } else { 'scratch_deleted=True' | Out-File -Encoding ascii "$out\cleanup.txt" }
"end_utc=$((Get-Date).ToUniversalTime().ToString('o'))" | Out-File -Append -Encoding ascii "$out\exclusivity.txt"
Compress-Archive -Path "$out\*" -DestinationPath "$base\out.zip" -Force
'DONE' | Out-File -Encoding ascii "$base\DONE"
