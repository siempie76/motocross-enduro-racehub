# Motocross & Enduro News — Gratis GitHub Actions Race Hub

Met een **gratis publieke GitHub-repository** houd je de 2027-uitslagen en -standen in **Android én iOS** automatisch bij zonder eigen server of nieuwe app-update.

## Setup (5 minuten)
1. Maak op github.com een nieuwe **Public repository** aan, bijv. `motocross-enduro-racehub`.
2. Upload de inhoud van deze map (`race_hub.json`, `scripts/update_race_hub.py`, en `.github/workflows/update-race-hub.yml`).
3. Ga in de repository naar **Settings → Actions → General → Workflow permissions** en kies **Read and write permissions** → **Save**.
4. Ga naar het tabblad **Actions → Update Race Hub JSON → Run workflow** om hem de eerste keer handmatig te testen.

## Koppelen aan de app
- Jouw publieke JSON-URL wordt automatisch:
  `https://raw.githubusercontent.com/<JOUW-GEBRUIKERSNAAM>/motocross-enduro-racehub/main/race_hub.json`
- De huidige **`2.2.2`** app haalt op:
  `https://enduro.schoutencomputerservice.nl/api/race_hub.json`
- Zet een simpele **302 redirect** van `enduro.schoutencomputerservice.nl/api/race_hub.json` naar de `raw.githubusercontent.com`-URL — dan werkt **`2.2.2`** meteen zonder update!

## Let op over `version`
De app neemt de remote `race_hub.json` pas over als `version` **gelijk of hoger** is dan de ingebouwde versie (nu **`11`** in `2.2.2`). Verhoog `version` dus telkens als je nieuwe data publiceert (`12`, `13`, ...).
