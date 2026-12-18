# Rechtsgeschiedenis Trainer v3

12 kwartetten, 48 kaarten. Zonder jaartallen uit het hoofd te leren. Oefenvormen: begrippen, tijdlijn over kwartetten heen, denkers matchen, idee typen en denker typen. Vragen kunnen worden uitgesloten. Voortgang wordt in de browser opgeslagen met localStorage, indien beschikbaar.

## Bijwerken van je bestaande Streamlit-app
1. Pak deze ZIP uit.
2. Open je bestaande GitHub-repository `rechtsgeschiedenis-trainer`.
3. Upload de **vier bestanden** `app.py`, `trainer.html`, `content.json`, `requirements.txt` naar de hoofdmap. Bestaande `app.py` en `requirements.txt` vervangen. Als GitHub bestanden met dezelfde naam niet overschrijft, open het bestaande bestand en gebruik **Edit** om de inhoud te vervangen, of verwijder het oude bestand en upload de nieuwe versie.
4. De oude `questions.json` mag blijven staan, maar wordt door v3 niet gebruikt. Ook `README.md` kun je vervangen.
5. Klik op **Commit changes**. De bestaande Streamlit-link blijft gelijk.

## Opslag
De app gebruikt browseropslag binnen de Streamlit-component. Dit is apparaat- en browsergebonden en kan afhankelijk van browserinstellingen of de hosting van Streamlit worden geblokkeerd of gewist. Test daarom expliciet: beantwoord een vraag, sluit de tab, open de app opnieuw en controleer de voortgang. Gebruik regelmatig **Download reservekopie** en **Reservekopie herstellen**. Geen account of database. Bij een wisseling van browser, privévenster, gewiste websitegegevens of wijzigingen in de component-origin kan de opslag verloren gaan.

## Grenzen
- De tekst is samengevat van de aangeleverde foto's en kan interpretaties bevatten. Vergelijk met de originele kaarten en de universitaire literatuur.
- De tijdlijn gebruikt historische volgorde als ondersteunende kennis. Jaartallen worden niet gevraagd.
- Een uitgesloten definitievraag verdwijnt uit alle kwartetselecties; samengestelde tijdlijn- en matchvragen kunnen afzonderlijk worden uitgesloten. Uitsluiten van een denker verwijdert beide typvormen en matching voor die denker.
- Open antwoorden worden door de student zelf beoordeeld.
- Nieuwe kaartgegevens kunnen in `content.json` worden toegevoegd.
