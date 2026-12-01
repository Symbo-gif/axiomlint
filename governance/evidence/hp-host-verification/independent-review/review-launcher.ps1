# Exact PowerShell body the independent reviewer ran on the HP host (2026-12-01 ~03:37Z) for run id amd003-indep-20261201.
$ErrorActionPreference='Continue'
$base = "$env:TEMP\axiomlint-review\amd003-indep-20261201"; $out = Join-Path $base 'out'; $scr = Join-Path $base 'scratch'
New-Item -ItemType Directory -Force $out,$scr | Out-Null
Set-Location $scr
cmd /c "git -c http.sslBackend=openssl clone -q https://github.com/Symbo-gif/axiomlint ax > `"$out\clone.txt`" 2>&1"
"clone=$LASTEXITCODE" | Out-File -Append -Encoding ascii "$out\exitcodes.txt"
Set-Location (Join-Path $scr 'ax')
cmd /c "git checkout -q 5b820578af66f542c3468f9d68d7e228b6426c11 > `"$out\checkout.txt`" 2>&1"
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
# Afterwards: out\ was zipped (out.zip, 16879 bytes, SHA-256 37e7eb3c39776a008c785359511a9ec61c28eb3f6fbfe824ffd7d84e1b70c49d),
# returned as base64 over the file-system-access connection, unpacked byte-for-byte here, and
# the whole %TEMP%\axiomlint-review\amd003-indep-20261201 directory was deleted (Test-Path => False).
