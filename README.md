# Rechtsgeschiedenis Trainer v2

## Wat is nieuw?
- Rustige, volwassen vormgeving voor een universitaire student.
- Kwartetten selecteren (momenteel één beschikbaar; later meerdere).
- Kwartetkennis als standaard, aparte verdieping of combinatie.
- Slim oefenen, alles oefenen of alleen eerdere fouten herhalen.
- Zelfbeoordeling van open antwoorden; geen tijdsdruk.

## Bestaande online app bijwerken
1. Pak dit ZIP-bestand uit.
2. Open je bestaande GitHub-repository `rechtsgeschiedenis-trainer`.
3. Vervang daar `app.py`, `questions.json`, `requirements.txt` en `README.md` door de bestanden uit deze ZIP. Je kunt bestanden één voor één openen, via het potlood bewerken of verwijderen en opnieuw uploaden. Controleer dat ze in de hoofdmap staan.
4. Klik op **Commit changes**. Streamlit Community Cloud zal doorgaans automatisch de bijgewerkte code ophalen. Ververs de bestaande app als de update gereed is.

**Let op:** upload het ZIP-bestand niet als één bestand. Upload de vier uitgepakte bestanden. Verwijder niet je repository of je Streamlit-app.

## Uitbreiden met kwartetten
Voeg objecten aan `questions.json` toe. Elke vraag heeft een unieke `id`, een `set` (kwartetnaam), `mode` (`Kwartetkennis` of `Verdieping`), `topic`, `type` (`mc` of `open`) en `q`. Meerkeuzevragen gebruiken `options`, `answer` (index vanaf 0) en `why`. Open vragen gebruiken `model` en `checks`. Nieuwe kwartetnamen verschijnen automatisch in de selectie.

## Belangrijke grenzen
Voortgang is tijdelijk per browsersessie en kan via een JSON-bestand worden gedownload en later hersteld. De app heeft geen database, login of automatische opslag tussen bezoeken. In de modus 'Alles oefenen' start na de laatste vraag automatisch een nieuwe ronde. Open antwoorden worden door de student zelf beoordeeld. De inhoud is nog niet geverifieerd tegen officiële universitaire leerdoelen.
