# Rechtsgeschiedenis Trainer: proefversie

Een Nederlandstalige Streamlit-oefenapp met 20 vragen over het kwartet Politieke filosofie.

## Lokaal starten

1. Installeer Python 3.10 of nieuwer.
2. Open een terminal in deze map.
3. Voer uit: `pip install -r requirements.txt`
4. Voer uit: `streamlit run app.py`

## Online delen via Streamlit Community Cloud

1. Maak een GitHub-repository en upload `app.py`, `questions.json` en `requirements.txt` in de hoofdmap.
2. Ga naar https://share.streamlit.io/ en meld je aan met GitHub.
3. Kies **Create app**, selecteer de repository en stel `app.py` in als entrypoint.
4. Publiceer de app en deel de gegenereerde link met je dochter.

Let op: publiceer geen privégegevens of beschermd studiemateriaal in een openbare repository. Controleer de actuele privacy- en toegangsinstellingen van Streamlit voordat je publiceert.

## Voortgang

De app bewaart voortgang in de actieve sessie. Download regelmatig `mijn_voortgang.json` via de zijbalk en laad dit bij een volgende sessie weer in. Er is nog geen account, cloudopslag of synchronisatie tussen apparaten. Voor blijvende online voortgang is in een volgende versie een database met authenticatie nodig.

## Inhoudelijke grenzen

Gebaseerd op vier gefotografeerde kaarten uit het kwartet Politieke filosofie. De vragen zijn aanvullend geformuleerd en niet afgestemd op de officiële leerdoelen van een specifieke universiteit. Open antwoorden krijgen een modelantwoord met zelfbeoordeling, geen automatische AI-score. De adaptieve selectie weegt onbeantwoorde en fout beantwoorde vragen zwaarder; dit is nog geen volwaardig spaced-repetition-algoritme.
