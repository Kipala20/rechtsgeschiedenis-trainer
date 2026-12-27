# Rechtsgeschiedenis Trainer 4.2, gecorrigeerde proefversie

Deze versie behoudt alle oefenstof van 4.1. Browseropslag draait als optionele achtergrondfunctie. Als de component niet antwoordt, blijft de trainer bruikbaar.

## Installeren op bestaande GitHub-repository
1. Pak deze ZIP uit.
2. Vervang `app.py`, `content.json`, `requirements.txt` en desgewenst `README.md` in de hoofdmap.
3. Voeg de map `browser_store` met `index.html` toe. Controleer het exacte pad `browser_store/index.html`.
4. Commit de wijzigingen. De Streamlit-link blijft hetzelfde.

## Verplichte praktijktest
1. Open de app op dezelfde laptop in een normaal browservenster.
2. Maak een vraag, beoordeel het antwoord en controleer het aantal geoefende vragen.
3. Sluit het tabblad en open dezelfde link opnieuw.
4. Controleer of het aantal geoefende vragen, een uitgesloten vraag en de kwartetselectie bewaard zijn.
5. Herhaal na het volledig afsluiten van de browser.

Als dit niet lukt, download dan na elke sessie een reservekopie via de zijbalk en herstel die bij het volgende bezoek. Browseropslag kan verdwijnen als websitegegevens worden gewist, bij privévensters of bij een gewijzigde component-origin. Er is geen account of database.

## Grenzen
De Python-code en JSON zijn gecontroleerd, maar de browseropslag is nog niet op jouw gepubliceerde Streamlit-app getest. De trainer wacht niet op browseropslag. Bij open antwoorden blijft zelfbeoordeling nodig. Uitsluiten geldt per vraag-ID, niet automatisch voor ieder voorkomen van hetzelfde begrip.
