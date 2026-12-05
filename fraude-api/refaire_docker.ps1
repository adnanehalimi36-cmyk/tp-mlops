# TP 9, partie Docker refaite (etapes 1, 6, 7, 8, 9 bon ordre, 10). Sorties : ..\reports\tp9_docker_refait.txt
Set-Location $PSScriptRoot
$log = "..\reports\tp9_docker_refait.txt"
"TP 9, partie Docker refaite le $(Get-Date -Format 'dd/MM/yyyy HH:mm')" | Set-Content $log -Encoding utf8
function Lancer($titre, [scriptblock]$cmd) {
  "`n`$ $titre" | Tee-Object -FilePath $log -Append
  & $cmd 2>&1 | ForEach-Object { "$_" } | Tee-Object -FilePath $log -Append
}
function Titre($t) { "`n===== $t =====" | Tee-Object -FilePath $log -Append }
function Libre { "(disque C: libre : {0:N1} Go)" -f ((Get-PSDrive C).Free/1GB) | Tee-Object -FilePath $log -Append }

Titre "Etape 1 : premiers conteneurs"
Lancer "docker run --rm python:3.12-slim python --version" { docker run --rm python:3.12-slim python --version }
Lancer "docker run --rm python:3.12-slim python -c `"print('Bonjour depuis un conteneur')`"" { docker run --rm python:3.12-slim python -c "print('Bonjour depuis un conteneur')" }
Lancer "docker run --name essai python:3.12-slim python --version" { docker run --name essai python:3.12-slim python --version }
Lancer "docker ps" { docker ps }
Lancer "docker ps -a" { docker ps -a }
Lancer "docker rm essai" { docker rm essai }
Libre

Titre "Etape 6 : construction de l'image"
docker rm -f fraude 2>$null | Out-Null
$t = Measure-Command { Lancer "docker build -t fraude-api:1.0 ." { docker build --progress=plain -t fraude-api:1.0 . } }
"duree de la construction : {0:N1} s" -f $t.TotalSeconds | Tee-Object -FilePath $log -Append
docker image prune -f | Out-Null
Lancer "docker images fraude-api" { docker images fraude-api }
Libre

Titre "Etape 7 : lancer et tester"
Lancer "docker run -d --name fraude -p 8000:8000 fraude-api:1.0" { docker run -d --name fraude -p 8000:8000 fraude-api:1.0 }
for ($i = 0; $i -lt 30; $i++) { try { Invoke-RestMethod http://localhost:8000/health -TimeoutSec 3 | Out-Null; break } catch { Start-Sleep 2 } }
Lancer "docker ps" { docker ps }
Lancer "Invoke-RestMethod http://localhost:8000/health" { Invoke-RestMethod http://localhost:8000/health | Format-Table | Out-String }
$corps = '{"montant": 1800, "anciennete": 30, "freq_24h": 4, "nuit": 1}'
Lancer "Invoke-RestMethod -Method Post -Uri http://localhost:8000/predict -Body (Mme Benali)" { Invoke-RestMethod -Method Post -Uri http://localhost:8000/predict -ContentType 'application/json' -Body $corps | Format-Table | Out-String }
Lancer "requete incomplete (sans nuit)" { try { Invoke-RestMethod -Method Post -Uri http://localhost:8000/predict -ContentType 'application/json' -Body '{"montant": 1800, "anciennete": 30, "freq_24h": 4}' } catch { "code HTTP : " + [int]$_.Exception.Response.StatusCode } }

Titre "Etape 8 : observer, arreter, nettoyer"
Lancer "docker logs fraude" { docker logs fraude }
Lancer "docker stats --no-stream fraude" { docker stats --no-stream fraude }
Lancer "docker exec fraude ls /app" { docker exec fraude ls /app }
Lancer "docker stop fraude" { docker stop fraude }
Lancer "docker ps -a" { docker ps -a }
Lancer "docker rm fraude" { docker rm fraude }

Titre "Etape 9 : ordre des instructions et cache (bon ordre)"
Copy-Item api\main.py api\main.py.bak
Add-Content api\main.py "# modification pour tester le cache"
$t = Measure-Command { Lancer "docker build -t fraude-api:1.1 .   (apres modification du code)" { docker build --progress=plain -t fraude-api:1.1 . } }
"duree de la reconstruction (bon ordre) : {0:N1} s" -f $t.TotalSeconds | Tee-Object -FilePath $log -Append
Move-Item -Force api\main.py.bak api\main.py
Lancer "docker rmi fraude-api:1.1" { docker rmi fraude-api:1.1 }
"(mauvais ordre non refait, faute de place sur le disque : mesure d'origine 264,1 s)" | Tee-Object -FilePath $log -Append
Libre

Titre "Etape 10 : transporter l'image sans registre"
Lancer "docker images fraude-api:1.0" { docker images fraude-api:1.0 }
Lancer "docker save -o fraude-api-1.0.tar fraude-api:1.0" { docker save -o fraude-api-1.0.tar fraude-api:1.0 }
Lancer "taille du fichier .tar (Mo)" { [math]::Round((Get-Item fraude-api-1.0.tar).Length / 1MB, 1) }
Lancer "docker rmi fraude-api:1.0" { docker rmi fraude-api:1.0 }
Lancer "docker images fraude-api" { docker images fraude-api }
Lancer "docker load -i fraude-api-1.0.tar" { docker load -i fraude-api-1.0.tar }
Lancer "docker images fraude-api:1.0" { docker images fraude-api:1.0 }
Remove-Item fraude-api-1.0.tar
Lancer "docker run -d --name fraude -p 8000:8000 fraude-api:1.0   (l'image rechargee marche)" { docker run -d --name fraude -p 8000:8000 fraude-api:1.0 }
for ($i = 0; $i -lt 30; $i++) { try { Invoke-RestMethod http://localhost:8000/health -TimeoutSec 3 | Out-Null; break } catch { Start-Sleep 2 } }
Lancer "Mme Benali avec l'image rechargee" { Invoke-RestMethod -Method Post -Uri http://localhost:8000/predict -ContentType 'application/json' -Body $corps | Format-Table | Out-String }
Libre
"`nFIN" | Tee-Object -FilePath $log -Append
