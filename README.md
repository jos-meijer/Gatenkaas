# Gatenkaas

Gatenkaas is een rooster voor de vrijwilligers van een festival. Ik heb het samen met een AI-agent gebouwd voor mijn les over vibe coden. Ik wil ermee laten zien dat je zelf een app kunt maken als je er een nodig hebt, ook als je geen programmeur bent. Dat ben ik zelf ook niet.

Je mag alles hieruit gebruiken, aanpassen en ombouwen.

![Het rooster van Gatenkaas, met per dag de diensten en de vrije plekken](docs/startpagina.png)

## De casus

Dit festival is verzonnen, en alle namen en gegevens in de app ook.

Stel, je organiseert een festival en je hebt een weekend lang mensen nodig achter de bar, bij de kassa en op de EHBO-post. Je probeert een rooster-app, maar daar heb je vooral gezeik mee. Iedereen moet de app installeren en een account maken, en de helft doet dat niet. Een andere app kan van alles, behalve controleren of iemand achter de bar wel 18 is.

Dus zit je weer in Excel met een groepsapp ernaast. Op vrijdagavond staat er iemand van 17 achter de bar, en iemand anders is op twee plekken tegelijk ingedeeld.

Dit gebeurt ook bij grote organisaties. Het Rode Kruis plande zijn vrijwilligers voor evenementen grotendeels met oude programma's en Excel, en [volgens Consultancy.nl](https://www.consultancy.nl/nieuws/61637/rode-kruis-moderniseert-it-systeem-voor-vrijwilligersplanning) was dat "tijdrovend en ook nog eens foutgevoelig". Voor de Nijmeegse Vierdaagse, met zo'n 800 vrijwilligers, is er daarom een eigen systeem gebouwd.

Jij hebt geen systeem voor 800 mensen nodig. Je wilt zien waar nog iemand moet staan en wie daar mag staan, en de app moet je tegenhouden als je iemand dubbel indeelt. Dat kun je op deze manier prima zelf regelen. In een supermarkt of bij een sportclub werkt het hetzelfde, alleen heb je daar andere regels.

## Zomaar of onderbouwd vibe coden

De term vibe coding komt van Andrej Karpathy. Hij bedoelde ermee dat je de AI laat bouwen en [vergeet dat er code bestaat](https://simonwillison.net/2025/Mar/19/vibe-coding/). Voor een weekendproject dat je daarna weggooit vond hij dat prima, en dat vind ik ook.

Zomaar vibe coden is voor mij dat je in Lovable of Replit typt dat je een website wilt, en kijkt wat eruit komt. Onderbouwd vibe coden is hoe dit project is gemaakt. Dit zijn de verschillen:

| | Zomaar | Onderbouwd |
| --- | --- | --- |
| Hoe je begint | Je typt "maak een rooster-app" | Je schrijft op wat er misgaat en wat de app moet kunnen |
| Wie de keuzes maakt | De AI vult in wat jij niet zegt | De agent stelt vragen en jij beslist |
| Hoe je weet of het klopt | Het ziet er goed uit | Je hebt vooraf opgeschreven wanneer het goed is, en tests controleren dat |
| Wat je later nog weet | Dat het werkte | Waarom de app zo werkt, want dat staat in [docs](docs/eisen.md) |

Je kunt ook in Lovable eerst nadenken, en je kunt met een agent ook zomaar wat doen. Het verschil zit vooral in hoe je het aanpakt.

## Zo gaat het in de praktijk

Je doet steeds dezelfde vier stappen. Hieronder zie je hoe dat ging bij iemand die dubbel was ingedeeld.

1. Behoefte: er staat iemand op twee plekken tegelijk, en dat merk je te laat.
2. Eis: wie op zaterdag van 11:00 tot 19:00 bij de kassa staat, kan niet ook van 12:00 tot 00:00 op de EHBO-post staan. De app zegt met welke dienst het overlapt. Dit is eis E6 in [docs/eisen.md](docs/eisen.md).
3. Bouwen: de agent maakt de regel en schrijft er een test bij.
4. Controleren: je probeert het zelf in de app en vergelijkt het met de eis.

De agent houdt zich aan afspraken die in [AGENTS.md](AGENTS.md) staan. Daar staat bijvoorbeeld in dat de agent bij een vage wens eerst vragen stelt en pas bouwt als jij het goed vindt.

Je kunt je afvragen of dit wel kan als je de code niet snapt. Voor een app als deze kan dat, omdat je controleert wat de app doet en de tests dat bij elke wijziging opnieuw doen. Je mist dan wel fouten die je niet aan de app ziet, zoals een gat in de beveiliging. Daarom staat hieronder wanneer je het beter niet zelf doet.

Het is op zich best makkelijk te regelen, en je hoeft er niet heel bang voor te zijn. Gaat er iets stuk, dan [zet je het terug](#als-het-misgaat).

## Wanneer ik dit niet zou doen

Voor onderling gebruik vind ik dit prima. Je bouwt iets voor jezelf of voor een paar mensen die elkaar kennen, en je stuurt het naar elkaar toe. Een echt inlogsysteem heb je dan niet nodig.

Moet je app echt online staan, met accounts, betalingen of gegevens van klanten, dan zou ik het niet zelf doen. Daar heb je iemand voor nodig die de beveiliging snapt en de app blijft onderhouden. Beveiligingsbedrijf Veracode liet meer dan 100 AI-modellen code schrijven, en in [45 procent van de gevallen](https://www.helpnetsecurity.com/2025/08/07/create-ai-code-security-risks/) zat er een beveiligingsfout in. Veracode verkoopt zelf oplossingen daarvoor, dus houd dat in je achterhoofd.

Let ook op met gegevens van echte mensen. Werk je als vereniging of stichting met vrijwilligers, dan heb je [te maken met de AVG](https://www.kvk.nl/wetten-en-regels/ga-als-vereniging-goed-om-met-privacy-en-avg/). Oefen daarom met verzonnen gegevens, zoals hier.

## Zelf proberen

Heb je Git en uv al, dan start je de app met de commando's hieronder. Heb je die nog niet, kijk dan in [docs/installeren.md](docs/installeren.md). Daar staat het uitgelegd voor Windows, macOS en Linux.

```bash
git clone https://github.com/jos-meijer/crewplanner.git
cd crewplanner
uv sync
cp .env.example .env
uv run alembic upgrade head
uv run python populate_db.py
uv run fastapi dev main.py
```

Open daarna http://127.0.0.1:8000. Wil je een eigen versie op GitHub, klik dan bovenaan deze pagina op "Use this template".

Probeer dit eens in de app:

- Klik op een vrije plek, of sleep er iemand heen.
- Klik op Milan. Je ziet dan bij elke dienst of Milan kan, en anders waarom niet.
- Vul bij Joep de geboortedatum in. Daarna kun je Joep inroosteren.
- Klik op "Vul automatisch" en daarna op "Overnemen".
- Zet een paar verzonnen mensen in Excel. Ga naar Vrijwilligers, klik op "Lijst uploaden" en kies je bestand.
- Klik op "Exporteer rooster" en open het bestand in Excel.
- Klik op het potlood bij Daan en dan op "Kopieer rooster". Plak de tekst in een bericht. Zo krijgt Daan het rooster zonder een app te installeren.
- Klik bij Daan op "Genereer link" en open de link. Je ziet dan wat Daan op de telefoon ziet. Hoe je die link overal laat werken, staat in [docs/installeren.md](docs/installeren.md#de-link-voor-vrijwilligers-overal-laten-werken).

## Opdrachten

Start de agent in de map `crewplanner/` en begin voor elke opdracht een nieuwe sessie. Let vooral op wat de agent doet. De code hoef je niet te begrijpen.

### Opwarmen

Deze opdrachten kun je zo overnemen in de chat.

1. "Je kunt twee vrijwilligers met hetzelfde e-mailadres toevoegen. Los dat op." Kijk of de agent er een test bij schrijft, en of je in het formulier een nette melding krijgt.
2. "Houd bij of een vrijwilliger een rijbewijs heeft." Kijk of de agent vraagt waar je dat voor nodig hebt.
3. "Voeg een nachtdienst toe op vrijdag van 23:00 tot 07:00, vanaf 16 jaar. Wie jonger is dan 18, mag niet na middernacht werken." Milan wordt op zaterdag 19 juni 18. Zoek uit waarom Milan de nachtdienst niet kan doen.

### Schrijf eerst zelf de eis

Schrijf hier eerst zelf op wat je wilt, waarom je het wilt en wanneer het goed is. Laat de agent daarna pas bouwen. In [docs/eisen.md](docs/eisen.md) zie je hoe zo'n eis eruitziet.

1. Beschikbaarheid: de app weet niet wanneer iemand kan. Laat de agent jou interviewen en schrijf samen de eisen op.
2. EHBO onbekend: weten we niet of iemand een diploma heeft, dan telt dat nu als nee. Bedenk of je dat goed vindt.
3. Teams en diensten: iedereen kan nu op elke dienst staan, uit welk team dan ook. Bedenk wat er gebeurt als een bardienst bij team Bar hoort.
4. Vaag en scherp: vraag "maak het rooster slimmer". Begin daarna opnieuw met een eigen eis en vergelijk wat je krijgt.
5. Controleren: pak een van je resultaten en kijk of het doet wat er in je eis staat.

### Je eigen idee

Bedenk welke app je zelf mist op je werk, op school of bij je club. Schrijf in een paar zinnen op wat er nu misgaat en voor wie. Geef dat aan de agent met deze vraag erbij: "Stel me vragen tot je dit begrijpt, en schrijf dan de eisen op. Bouw nog niets."

## Wat er bewust nog niet in zit

Dit is een prototype, dus deze dingen ontbreken met opzet:

- Er is geen login. Iedereen die de app kan openen, kan alles bekijken en aanpassen. Een vrijwilliger krijgt alleen een link met de eigen diensten.
- De app weet niet wanneer iemand beschikbaar is.
- De diensten staan vast in de code. Er is geen scherm om die te beheren.
- Twee vrijwilligers kunnen hetzelfde e-mailadres hebben.

## Hoe het project in elkaar zit

De app is gemaakt met FastAPI, SQLAlchemy, Pydantic, Alembic, SQLite en Bootstrap. In deze documenten staat hoe we tot de app zijn gekomen:

- [docs/eisen.md](docs/eisen.md): voor wie de app is en wat die moet kunnen
- [docs/domeinmodel.md](docs/domeinmodel.md): welke begrippen er zijn en hoe die samenhangen
- [docs/ontwerp.md](docs/ontwerp.md): hoe het uiterlijk is ontstaan, met de versies die ik niks vond
- [plan.md](plan.md): hoe het gebouwd is en hoe ver het is

Dit zijn de bestanden en mappen in het project.

```
crewplanner/
  main.py          de app, de HTML-pagina's en de foutpagina's
  config.py        instellingen uit .env
  database.py      de verbinding met de database
  models.py        de tabellen
  schemas.py       wat de API in- en uitgaat
  populate_db.py   nepdata
  routers/         de API onder /api
  regels/          de diensten en de regels voor het indelen
  templates/       de HTML-pagina's
  static/          JavaScript en CSS
  alembic/         de migraties van de database
  tests/           de tests
  docs/            de installatie, de eisen, het domeinmodel, de ontwerpen en de pagina voor vrijwilligers
```

Elke map heeft een eigen `AGENTS.md` met afspraken die alleen daar gelden. De `AGENTS.md` in de hoofdmap geldt voor het hele project. Spreken twee bestanden elkaar tegen, dan geldt het bestand dat het dichtst bij de code staat. Wat je in de chat zegt gaat altijd voor. In deze tabel staat per map de belangrijkste afspraak.

| Map          | De belangrijkste afspraak                                                                   |
| ------------ | ------------------------------------------------------------------------------------------- |
| `routers/`   | Invoer controleren met Pydantic in `schemas.py`                                             |
| `regels/`    | Geen database en geen FastAPI, en elke regel krijgt een test                                |
| `templates/` | Bootstrap en `layout.html`, en alleen kleur voor wat aandacht vraagt                        |
| `static/`    | JavaScript zonder framework, alleen naar de eigen API, en geen regels of opmaak in het JavaScript |
| `alembic/`   | Bij een veranderde tabel een nieuwe migratie maken, en nooit de database wissen             |
| `tests/`     | Een bestaande test nooit aanpassen om hem groen te krijgen                                  |

Claude Code leest `CLAUDE.md` in plaats van `AGENTS.md`. Daarom staat in elke map ook een `CLAUDE.md` met alleen de regel `@AGENTS.md`.

## Als het misgaat

Met deze commando's zet je de wijzigingen van de agent terug.

```bash
git status
git restore .
git clean -fd
```

`git status` laat zien wat er veranderd is. `git restore .` zet gewijzigde bestanden terug naar de laatste commit. `git clean -fd` haalt nieuwe bestanden weg die de agent heeft gemaakt. Wat je zo weggooit, is definitief weg. Met `git clean -n` zie je eerst wat er zou verdwijnen.

Je kunt de agent ook vragen om alles terug te zetten naar de laatste commit. Lees dan wel eerst wat hij gaat doen.

`uv run python populate_db.py` zet het rooster en de nepvrijwilligers terug. Wat je zelf hebt toegevoegd, blijft staan.

Is de database in de war, gooi dan `crewplanner.db` weg en draai `uv run alembic upgrade head` en `uv run python populate_db.py` opnieuw.

## Licentie

Je mag deze code vrij gebruiken, aanpassen en delen, onder de [MIT-licentie](LICENSE).
