# AxiomLint WP-002 S1 HP verification runner v2 (TOOL-004; v1 plus the DEC-010 addendum host-exclusivity guard).
# Fresh clone of an exact pushed commit in a per-run scratch dir; raw outputs kept.
param([string]$Branch, [string]$Commit, [string]$RunId, [string]$Mode)
$ErrorActionPreference = 'Continue'
$base = Join-Path $env:TEMP "axiomlint-runs\$RunId"
if (Test-Path $base) { 'RUN_DIR_EXISTS' ; exit 3 }
$out = Join-Path $base 'out'
$scratch = Join-Path $base 'scratch'
New-Item -ItemType Directory -Force $out | Out-Null
# Host-exclusivity guard (DEC-010 addendum). Every other run directory under
# %TEMP%\axiomlint-runs or %TEMP%\axiomlint-review must carry a DONE marker.
# A directory without one whose newest write is younger than 30 minutes is an
# active run: refuse. Older ones are stale: record them, never delete them.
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
function Step($name, $cmdline) {
  cmd /c "$cmdline > `"$out\$name.stdout.txt`" 2> `"$out\$name.stderr.txt`""
  "$name=$LASTEXITCODE" | Out-File -Append -Encoding ascii "$out\exitcodes.txt"
}
Set-Location $scratch
cmd /c "git -c http.sslBackend=openssl clone -q https://github.com/Symbo-gif/axiomlint ax > `"$out\clone.txt`" 2>&1"
Set-Location (Join-Path $scratch 'ax')
cmd /c "git checkout -q $Branch > `"$out\checkout.txt`" 2>&1"
cmd /c "git rev-parse HEAD > `"$out\head.txt`""
$head = (Get-Content "$out\head.txt").Trim()
if ($Commit -and $head -ne $Commit) { "HEAD_MISMATCH expected=$Commit actual=$head" | Out-File -Encoding ascii "$out\error.txt" }
else {
  cmd /c "python --version > `"$out\env.txt`" 2>&1 & git --version >> `"$out\env.txt`" 2>&1 & ver >> `"$out\env.txt`""
  $PSVersionTable.PSVersion.ToString() | Out-File -Append -Encoding ascii "$out\env.txt"
  Step 'briefs' 'python tools/check_session_briefs.py'
  Step 'wptests' 'python tools/run_wp_tests.py WP-002'
  if ($Mode -eq 'clean') {
    Step 'gate_clean' 'python tools/local_check.py --require-clean'
    $rd = (Select-String -Path "$out\gate_clean.stdout.txt" -Pattern '^RUN_DIRECTORY=(.*)$' | Select-Object -Last 1)
    if ($rd) { $dir = $rd.Matches[0].Groups[1].Value.Trim(); Step 'verify' "python tools/verify_local_run.py `"$dir`" --check-current-source" }
  } else {
    Step 'gate' 'python tools/local_check.py'
  }
  cmd /c "git status --porcelain=v1 --untracked-files=all > `"$out\status_after.txt`""
  if (Test-Path artifacts\gates) { Copy-Item -Recurse artifacts\gates (Join-Path $out 'gates') }
}
Set-Location $env:TEMP
Remove-Item -Recurse -Force $scratch
if (Test-Path $scratch) { 'SCRATCH_NOT_DELETED' | Out-File -Encoding ascii "$out\error.txt" } else { 'scratch_deleted=True' | Out-File -Encoding ascii "$out\cleanup.txt" }
# End-of-run re-check: any other run directory written during this run means overlap.
$overlap = @()
foreach ($root in @((Join-Path $env:TEMP 'axiomlint-runs'), (Join-Path $env:TEMP 'axiomlint-review'))) {
  if (-not (Test-Path $root)) { continue }
  foreach ($d in Get-ChildItem -Directory $root) {
    if ($d.FullName -eq $base -or $d.Name -eq 'launchers') { continue }
    $last = (@($d) + @(Get-ChildItem -Recurse -Force $d.FullName -ErrorAction SilentlyContinue) | Sort-Object LastWriteTime -Descending | Select-Object -First 1).LastWriteTime
    if ($last -gt $now) { $overlap += "$($d.FullName) last_write=$($last.ToUniversalTime().ToString('o'))" }
  }
}
"end_checked_utc=$((Get-Date).ToUniversalTime().ToString('o'))" | Out-File -Append -Encoding ascii "$out\exclusivity.txt"
foreach ($l in $overlap) { "OVERLAP_DURING_RUN $l" | Out-File -Append -Encoding ascii "$out\exclusivity.txt" }
if ($overlap.Count -eq 0) { 'overlap_during_run=False' | Out-File -Append -Encoding ascii "$out\exclusivity.txt" }
Compress-Archive -Path "$out\*" -DestinationPath "$base\out.zip" -Force
'DONE' | Out-File -Encoding ascii "$base\DONE"
