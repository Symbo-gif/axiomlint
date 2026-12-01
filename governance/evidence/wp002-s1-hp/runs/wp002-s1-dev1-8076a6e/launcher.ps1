# AxiomLint WP-002 S1 HP verification runner (derived from hp-run.ps1, TOOL-003).
# Fresh clone of an exact pushed commit in a per-run scratch dir; raw outputs kept.
param([string]$Branch, [string]$Commit, [string]$RunId, [string]$Mode)
$ErrorActionPreference = 'Continue'
$base = Join-Path $env:TEMP "axiomlint-runs\$RunId"
if (Test-Path $base) { 'RUN_DIR_EXISTS' ; exit 3 }
$out = Join-Path $base 'out'
$scratch = Join-Path $base 'scratch'
New-Item -ItemType Directory -Force $out, $scratch | Out-Null
(Get-FileHash -Algorithm SHA256 $PSCommandPath).Hash.ToLower() | Out-File -Encoding ascii "$out\launcher.sha256.txt"
Copy-Item $PSCommandPath "$out\launcher.ps1"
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
Compress-Archive -Path "$out\*" -DestinationPath "$base\out.zip" -Force
'DONE' | Out-File -Encoding ascii "$base\DONE"
