# Rechtsgeschiedenis Trainer versie 4.2

## Wat is nieuw?
De app bewaart voortgang, uitgesloten vraag-ID's en gekozen kwartetten automatisch in de browser via een eigen Streamlit-component (`browser_store/index.html`). Er is geen account of database nodig. De bestaande inhoud van versie 4.1 blijft aanwezig.

## Bijwerken op GitHub
1. Pak het ZIP-bestand uit.
2. Vervang in de hoofdmap van je bestaande GitHub-repository `app.py`, `content.json`, `requirements.txt` en eventueel `README.md`.
3. Upload daarnaast de **map `browser_store` met daarin `index.html`**. Op GitHub moet het pad precies `browser_store/index.html` zijn. Ontbreekt deze map, dan werkt de browseropslag niet.
4. Klik op **Commit changes**. Streamlit haalt de update op. De bestaande app-URL blijft gelijk.

## Verplichte opslagtest
1. Open de gepubliceerde app op haar laptop, in een gewone browser (niet incognito).
2. Maak één oefenvraag, geef een beoordeling en noteer de voortgang.
3. Sluit het browsertabblad volledig en open dezelfde Streamlit-link opnieuw.
4. Controleer of het aantal geoefende vragen behouden is.
5. Sluit desgewenst de hele browser en herhaal de controle.

Als dit niet werkt, is browseropslag mogelijk geblokkeerd of is de component-origin veranderd. Download dan na elke sessie een reservekopie via de zijbalk. Browseropslag is niet hetzelfde als een gegarandeerde back-up. Gebruik dezelfde laptop en browser; wissen van websitegegevens kan de voortgang verwijderen.

## Belangrijke beperking
De automatische opslag is technisch ingebouwd maar nog niet op jouw gepubliceerde Streamlit-site geverifieerd. Bij uitsluiten wordt een specifieke vraag-ID onthouden; andere vragen over hetzelfde onderwerp blijven mogelijk verschijnen. Open antwoorden worden nog zelf beoordeeld.
