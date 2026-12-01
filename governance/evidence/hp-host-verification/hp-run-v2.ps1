# AxiomLint HP verification runner v2: fresh clone of an exact pushed commit in a per-call scratch dir.
# v2 (review F-6): -Commit is mandatory and must be a full 40-hex id; the commit itself is checked
# out detached, and nothing runs unless HEAD equals it. -Branch is recorded for context only.
param(
  [Parameter(Mandatory=$true)][ValidatePattern('^[A-Za-z0-9._/-]+$')][string]$Branch,
  [Parameter(Mandatory=$true)][ValidatePattern('^[0-9a-f]{40}$')][string]$Commit,
  [Parameter(Mandatory=$true)][ValidatePattern('^[A-Za-z0-9._-]+$')][string]$RunId,
  [Parameter(Mandatory=$true)][ValidateSet('tests','gate')][string]$Mode
)
$ErrorActionPreference = 'Continue'
$base = Join-Path $env:TEMP "axiomlint-runs\$RunId"
$out = Join-Path $base 'out'
$scratch = Join-Path $base 'scratch'
New-Item -ItemType Directory -Force $out, $scratch | Out-Null
function Step($name, $cmdline) {
  cmd /c "$cmdline > `"$out\$name.stdout.txt`" 2> `"$out\$name.stderr.txt`""
  "$name=$LASTEXITCODE" | Out-File -Append -Encoding ascii "$out\exitcodes.txt"
}
Set-Location $scratch
cmd /c "git -c http.sslBackend=openssl clone -q https://github.com/Symbo-gif/axiomlint ax > `"$out\clone.txt`" 2>&1"
Set-Location (Join-Path $scratch 'ax')
cmd /c "git checkout -q --detach $Commit > `"$out\checkout.txt`" 2>&1"
cmd /c "git rev-parse origin/$Branch > `"$out\branch_head.txt`" 2>&1"
cmd /c "git rev-parse HEAD > `"$out\head.txt`""
$head = (Get-Content "$out\head.txt").Trim()
if ($head -ne $Commit) { "HEAD_MISMATCH expected=$Commit actual=$head" | Out-File -Encoding ascii "$out\error.txt" }
else {
  cmd /c "python --version > `"$out\env.txt`" 2>&1 & git --version >> `"$out\env.txt`" 2>&1 & ver >> `"$out\env.txt`""
  $PSVersionTable.PSVersion.ToString() | Out-File -Append -Encoding ascii "$out\env.txt"
  if ($Mode -eq 'tests') {
    $env:PYTHONPATH = (Join-Path (Get-Location) 'src')
    Step 'tests' 'python tools/run_tests.py'
  } else {
    Step 'gate' 'python tools/local_check.py'
    Step 'gate_clean' 'python tools/local_check.py --require-clean'
    $rd = (Select-String -Path "$out\gate_clean.stdout.txt" -Pattern '^RUN_DIRECTORY=(.*)$' | Select-Object -Last 1)
    if ($rd) { $dir = $rd.Matches[0].Groups[1].Value.Trim(); Step 'verify' "python tools/verify_local_run.py `"$dir`" --check-current-source" }
    cmd /c "git status --porcelain=v1 --untracked-files=all > `"$out\status_after.txt`""
    if (Test-Path artifacts\gates) { Copy-Item -Recurse artifacts\gates (Join-Path $out 'gates') }
  }
}
Set-Location $env:TEMP
Remove-Item -Recurse -Force $scratch
Compress-Archive -Path "$out\*" -DestinationPath "$base\out.zip" -Force
'DONE' | Out-File -Encoding ascii "$base\DONE"
