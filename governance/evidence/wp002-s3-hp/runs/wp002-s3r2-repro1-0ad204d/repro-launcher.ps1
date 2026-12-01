param([string]$New, [string]$Old, [string]$RunId)
$ErrorActionPreference='Continue'
$d="$env:TEMP\axiomlint-runs\$RunId"; New-Item -ItemType Directory -Force "$d\out" | Out-Null
$o="$d\out"
Copy-Item $PSCommandPath "$o\repro-launcher.ps1"
"start_utc=$((Get-Date).ToUniversalTime().ToString('o'))" | Out-File "$o\env.txt"
"other_python_before=" + ((Get-Process python* -ErrorAction SilentlyContinue | Measure-Object).Count) | Out-File -Append "$o\env.txt"
git -c http.sslBackend=openssl clone -q https://github.com/Symbo-gif/axiomlint.git "$d\new" *> "$o\clone.txt"
Push-Location "$d\new"
git checkout -q -B repro-new $New *> "$o\checkout.txt"
git branch -f repro-old $Old *>> "$o\checkout.txt"
git rev-parse HEAD | Out-File "$o\head.txt"
git worktree add -q "$d\old" $Old *>> "$o\checkout.txt"
git -C "$d\old" rev-parse HEAD | Out-File -Append "$o\head.txt"
Pop-Location
python --version *>> "$o\env.txt"
python "$d\new\governance\evidence\wp002-s3-hp\prefix_repro_round2.py" "$d\old" "$d\new" "$o\repro.json" > "$o\repro.stdout.txt" 2> "$o\repro.stderr.txt"
"repro=$LASTEXITCODE" | Out-File "$o\exitcodes.txt"
"end_utc=$((Get-Date).ToUniversalTime().ToString('o'))" | Out-File -Append "$o\env.txt"
git -C "$d\new" status --porcelain | Out-File "$o\status_after.txt"
Compress-Archive -Path "$o\*" -DestinationPath "$d\out.zip" -Force
"done" | Out-File "$d\DONE"
