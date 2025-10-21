# Afvalwijzer voor gemeenten

Een compacte Flask-app waarmee inwoners kunnen zien wanneer welke afvalcontainer aan de straat moet en tips krijgen over afval scheiden. De dataset is fictief en bedoeld als voorbeeld voor gemeenten die een eigen afvalwijzer willen maken.

## Features

- Overzicht van alle deelnemende gemeenten en zones.
- Volgende ophaalmomenten per container, inclusief indicator hoeveel dagen het nog duurt.
- Volledige kalender met alle ophaalmomenten binnen een wijk.
- Scheidingsregels per afvalstroom en overzicht van recyclingpunten en meldingen.

## Installatie

1. Maak een Python-virtuele omgeving (optioneel maar aanbevolen) en activeer deze.
2. Installeer de afhankelijkheden:

   ```bash
   pip install -r requirements.txt
   ```

3. Start de ontwikkelserver:

   ```bash
   flask --app app.app run --host 0.0.0.0 --port 8000 --debug
   ```

4. Open [http://localhost:8000](http://localhost:8000) in je browser.

## Aanpassen aan jouw gemeente

- Voeg of bewerk gemeenten, wijken en ophaaldata in `data/municipalities.json`.
- Voeg aanvullende afvalstromen of richtlijnen toe in dezelfde dataset.
- Pas de presentatie aan in `app/templates/index.html` of de styling in `app/static/css/style.css`.

## Licentie

Deze voorbeeldapplicatie is vrij te gebruiken en aan te passen.
