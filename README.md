<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/logo-donker.svg">
  <img src="docs/logo-licht.svg" alt="Het logo van Gatenkaas, een stuk kaas met gaten" width="100%">
</picture>

# Gatenkaas

Gatenkaas is een rooster voor de vrijwilligers van een festival. Je ziet per dag welke diensten nog mensen nodig hebben, en sleept iemand naar een vrije plek. Je kunt de app ook een voorstel laten doen. Mag iemand een dienst niet draaien, bijvoorbeeld omdat die nog geen 18 is of al ergens anders staat, dan houdt de app dat tegen en staat erbij waarom.

Je vrijwilligers haal je uit een Excel-bestand. Is het rooster klaar, dan stuur je iedereen via WhatsApp een link met de eigen diensten. Niemand hoeft daar een app voor te installeren of een account voor te maken.

Ik heb Gatenkaas samen met een AI-agent gebouwd voor mijn les over vibe coden. Ik wil ermee laten zien dat je zelf een app kunt maken als je er een nodig hebt, ook als je geen programmeur bent. Dat ben ik zelf ook niet.

Je mag alles hieruit gebruiken, aanpassen en ombouwen.

![Het rooster van Gatenkaas, met per dag de diensten en de vrije plekken](docs/startpagina.png)

## De casus

Het festival en alle gegevens in de app zijn verzonnen.

Stel, je hebt een weekend lang mensen nodig achter de bar, bij de kassa en op de EHBO-post. Je probeert een rooster-app, maar daar heb je vooral gezeik mee. Iedereen moet de app installeren en een account maken, en de helft doet dat niet. Dus zit je weer in Excel met een groepsapp ernaast. Op vrijdagavond staat er iemand van 17 achter de bar, en iemand anders is op twee plekken tegelijk ingedeeld.

Dit gebeurt ook bij grote organisaties. Het Rode Kruis plande zijn vrijwilligers voor evenementen grotendeels met oude programma's en Excel, en [volgens Consultancy.nl](https://www.consultancy.nl/nieuws/61637/rode-kruis-moderniseert-it-systeem-voor-vrijwilligersplanning) was dat "tijdrovend en ook nog eens foutgevoelig".

## Zelf proberen

Heb je Git en uv al, dan start je de app met deze commando's. Anders legt [docs/installeren.md](docs/installeren.md) het uit voor Windows, macOS en Linux.

```bash
git clone https://github.com/jos-meijer/crewplanner.git
cd crewplanner
uv sync
cp .env.example .env
uv run alembic upgrade head
uv run python populate_db.py
uv run fastapi dev main.py
```

Open daarna http://127.0.0.1:8000 en probeer dit eens:

- Klik op Milan. Je ziet dan bij elke dienst of Milan kan, en anders waarom niet.
- Klik op "Vul automatisch" en daarna op "Overnemen".
- Klik op het potlood bij Daan en dan op "Genereer link". Open de link, en je ziet wat Daan op de telefoon ziet. Hoe je die link [overal laat werken](docs/installeren.md#de-link-voor-vrijwilligers-overal-laten-werken), staat bij de installatie.

Wil je er zelf mee verder bouwen, begin dan met de [opdrachten](docs/opdrachten.md). Gaat er iets stuk, dan [zet je het terug](docs/installeren.md#als-het-misgaat).

## Zomaar of onderbouwd vibe coden

De term vibe coding komt van Andrej Karpathy. Hij bedoelde ermee dat je de AI laat bouwen en [vergeet dat er code bestaat](https://simonwillison.net/2025/Mar/19/vibe-coding/). Voor een weekendproject dat je daarna weggooit vind ik dat prima. Dit project is onderbouwd gemaakt, en dit zijn de verschillen:

| | Zomaar | Onderbouwd |
| --- | --- | --- |
| Hoe je begint | Je typt "maak een rooster-app" | Je schrijft op wat er misgaat en wat de app moet kunnen |
| Wie de keuzes maakt | De AI vult in wat jij niet zegt | De agent stelt vragen en jij beslist |
| Hoe je weet of het klopt | Het ziet er goed uit | Je hebt vooraf opgeschreven wanneer het goed is, en tests controleren dat |

Zo ging het bijvoorbeeld bij iemand die dubbel was ingedeeld:

1. Behoefte: er staat iemand op twee plekken tegelijk, en dat merk je te laat.
2. Eis: wie bij de kassa staat, kan niet tegelijk op de EHBO-post staan. De app zegt met welke dienst het overlapt.
3. Bouwen: de agent maakt de regel en schrijft er een test bij.
4. Controleren: je probeert het zelf in de app en vergelijkt het met de eis.

Alle eisen en besluiten staan in [docs/eisen.md](docs/eisen.md). Hoe het uiterlijk is ontstaan, met de versies die ik niks vond, staat in [docs/ontwerp.md](docs/ontwerp.md).

## Wanneer ik dit niet zou doen

Voor jezelf of voor een paar mensen die elkaar kennen vind ik dit prima. Moet je app online staan, met accounts, betalingen of gegevens van klanten, dan heb je iemand nodig die de beveiliging snapt en de app blijft onderhouden. Beveiligingsbedrijf Veracode liet meer dan 100 AI-modellen code schrijven, en in [45 procent van de gevallen](https://www.helpnetsecurity.com/2025/08/07/create-ai-code-security-risks/) zat er een beveiligingsfout in. Veracode verkoopt zelf oplossingen daarvoor, dus houd dat in je achterhoofd.

Gatenkaas heeft zelf ook geen login. Wie de app kan openen, kan alles bekijken en aanpassen. Oefen daarom met verzonnen gegevens, want met echte vrijwilligers heb je [te maken met de AVG](https://www.kvk.nl/wetten-en-regels/ga-als-vereniging-goed-om-met-privacy-en-avg/).

## Licentie

Je mag deze code vrij gebruiken, aanpassen en delen, onder de [MIT-licentie](LICENSE).
