@echo off
rem Collecte Classic Driver depuis le PC de fye (docs/collecte-pc.md).
rem Cloudflare bloque l'API de Classic Driver depuis le serveur cloud, pas depuis une connexion domestique.
rem Le script ecrit un releve CSV et le pousse sur la branche releves-pc ; la passe du matin l'importe.
setlocal
cd /d "%~dp0.."
chcp 65001 >nul
set PYTHONUTF8=1

git fetch -q origin || goto erreur
git checkout -q releves-pc 2>nul || git checkout -q -b releves-pc origin/main || goto erreur
git pull -q --no-edit origin releves-pc 2>nul
git merge -q --no-edit origin/main || goto erreur

python vroum.py classicdriver || goto erreur

git add data/releves/classicdriver_*.csv
git diff --cached --quiet && (echo Rien de nouveau a envoyer. & goto fin)
git commit -q -m "Releve Classic Driver du %date%" || goto erreur
git push -q origin releves-pc || goto erreur
echo Releve envoye sur la branche releves-pc.
goto fin

:erreur
echo.
echo ECHEC : voir le message ci-dessus (docs/collecte-pc.md, rubrique Problemes).
if "%1"=="" pause
exit /b 1

:fin
if "%1"=="" pause
exit /b 0
