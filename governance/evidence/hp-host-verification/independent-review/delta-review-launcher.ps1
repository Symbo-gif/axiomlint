# Exact PowerShell body the independent reviewer ran on the HP host (2026-12-01 ~03:55Z) for delta run id amd003-delta-20261201.
$ErrorActionPreference='Continue'
$base = "$env:TEMP\axiomlint-review\amd003-delta-20261201"; $out = Join-Path $base 'out'; $scr = Join-Path $base 'scratch'
New-Item -ItemType Directory -Force $out,$scr | Out-Null
Set-Location $scr
cmd /c "git -c http.sslBackend=openssl clone -q https://github.com/Symbo-gif/axiomlint ax > `"$out\clone.txt`" 2>&1"
"clone=$LASTEXITCODE" | Out-File -Append -Encoding ascii "$out\exitcodes.txt"
Set-Location (Join-Path $scr 'ax')
cmd /c "git checkout -q 9b6f0a92858fecc37216f8f82a5badb485bb0974 > `"$out\checkout.txt`" 2>&1"
"checkout=$LASTEXITCODE" | Out-File -Append -Encoding ascii "$out\exitcodes.txt"
cmd /c "git rev-parse HEAD > `"$out\head.txt`""
cmd /c "git config --show-origin --get-all core.autocrlf > `"$out\gitconfig.txt`" 2>&1 & git config --show-origin core.fileMode >> `"$out\gitconfig.txt`" 2>&1"
cmd /c "python --version > `"$out\env.txt`" 2>&1 & git --version >> `"$out\env.txt`" 2>&1 & ver >> `"$out\env.txt`" & hostname >> `"$out\env.txt`""
$PSVersionTable.PSVersion.ToString() | Out-File -Append -Encoding ascii "$out\env.txt"
cmd /c "python tools/local_check.py --require-clean > `"$out\gate_clean.stdout.txt`" 2> `"$out\gate_clean.stderr.txt`""
"gate_clean=$LASTEXITCODE" | Out-File -Append -Encoding ascii "$out\exitcodes.txt"
$rd = (Select-String -Path "$out\gate_clean.stdout.txt" -Pattern '^RUN_DIRECTORY=(.*)$' | Select-Object -Last 1)
if ($rd) { $dir = $rd.Matches[0].Groups[1].Value.Trim()
 cmd /c "python tools/verify_local_run.py `"$dir`" --check-current-source > `"$out\verify.stdout.txt`" 2> `"$out\verify.stderr.txt`""
 "verify=$LASTEXITCODE" | Out-File -Append -Encoding ascii "$out\exitcodes.txt" }
cmd /c "git status --porcelain=v1 --untracked-files=all > `"$out\status_after.txt`""
if (Test-Path artifacts\gates) { Copy-Item -Recurse artifacts\gates (Join-Path $out 'gates') }
Set-Location $env:TEMP
Remove-Item -Recurse -Force $scr
"scratch_exists_after_delete=" + (Test-Path $scr) | Out-File -Append -Encoding ascii "$out\exitcodes.txt"
# Invocation: the body above was written to %TEMP%\axl-delta-launch.ps1 and started detached with
#   Start-Process powershell -ArgumentList "-NoProfile","-ExecutionPolicy","Bypass","-File",<that file> -WindowStyle Hidden
# (process-scope policy only; no persistent host setting changed). Afterwards out\ was zipped
# (SHA-256 bc20ba896f5dc43b53b781bf524b83b88a5861eada2d40b5821f93f9cf1ca99c), returned as base64, unpacked
# byte-for-byte here, and both %TEMP%\axiomlint-review\amd003-delta-20261201 and the launcher file were
# deleted (Test-Path => False for both).
