# Crewplanner

Oefenproject voor de les vibe coding. Alle vrijwilligers, diensten en gegevens in deze app zijn verzonnen.

De opbouw en de lay-out zijn gebaseerd op de [FastAPI Full Course](https://github.com/CoreyMSchafer/FastAPI-Full-Course) van Corey Schafer. Het project gebruikt FastAPI met async SQLAlchemy, Pydantic, Alembic, pytest en Bootstrap.

## Waar het over gaat

Een festival draait op vrijwilligers. De organisatie wil snel zien wie welke dienst kan draaien. Niet iedereen mag overal staan. Achter de bar moet je minstens 18 zijn, en op de EHBO-post heb je een EHBO-diploma nodig.

Crewplanner legt vrijwilligers vast en geeft per dienst een van deze drie uitkomsten:

- Kan ingedeeld worden: de vrijwilliger voldoet aan alle voorwaarden.
- Kan niet: de vrijwilliger voldoet niet aan een of meer voorwaarden, of de dienst is vol.
- Onvoldoende informatie: er ontbreken gegevens, zoals de leeftijd.

Bij elke uitkomst staat waarom. Je kunt de vrijwilligers ook per team bekijken.

Voor wie de app is en wat die moet kunnen, staat in [docs/eisen.md](docs/eisen.md).

## Een rondje door de app

De app heeft deze pagina's.

| Pagina                                    | Wat je ziet                                                                                                         |
| ----------------------------------------- | ------------------------------------------------------------------------------------------------------------------- |
| Diensten (de startpagina)                 | Alle diensten van het weekend per dag, en per dienst hoeveel vrijwilligers die kunnen draaien                       |
| Een dienst                                | Wie de dienst kan draaien, voor wie informatie ontbreekt, en wie niet kan en waarom                                 |
| Vrijwilligers                             | Iedereen die zich heeft aangemeld                                                                                   |
| Een vrijwilliger                          | Per dienst of deze vrijwilliger hem kan draaien, en waarom                                                          |
| Teams                                     | Per team wie erin zit. Hier voeg je teams toe, wijzig je teams en verwijder je teams                                |
| Nieuwe vrijwilliger (de knop rechtsboven) | Een formulier dat de vrijwilliger via de API opslaat                                                                |
| `/docs`                                   | De API zelf, om uit te proberen                                                                                     |

## Wat er bewust nog niet is

Dit is een prototype. Deze dingen ontbreken met opzet. Het zijn geen bugs om zomaar op te lossen. De stand van zaken staat in `plan.md`.

- Er is geen echte login. Iedereen kan elk team en elke vrijwilliger bekijken.
- Vrijwilligers zijn nog niet echt in te roosteren op een dienst.
- Vrijwilligers zijn nog niet te wijzigen; je kunt ze alleen toevoegen en verwijderen.
- De lijst met diensten staat vast in `regels/diensten.py`; er is nog geen scherm om diensten te beheren.
- Een e-mailadres hoeft niet uniek te zijn. Twee vrijwilligers met hetzelfde adres kunnen dus allebei in de app staan.
- De leeftijd heeft geen bovengrens. Iemand van 200 kan erin.

## Installeren

Je hebt Git en uv nodig. uv installeert ook Python, dus dat hoef je niet apart te doen. OpenCode heb je al geïnstalleerd in les 1. Volg hieronder de stappen voor je eigen besturingssysteem.

### Windows

Werk in Ubuntu (WSL), net als in les 1. Open Ubuntu via het Startmenu en volg de stappen bij [Linux en WSL](#linux-en-wsl). Zet het project in je Ubuntu-thuismap (`cd ~`) en niet ergens onder `/mnt/c/`. Daar is alles veel trager, en ziet de app wijzigingen soms niet.

Werk je zonder WSL, met de desktop-app van OpenCode, open dan PowerShell en typ deze twee commando's.

```powershell
winget install --id Git.Git -e
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

Sluit PowerShell daarna en open een nieuwe. Ga dan verder bij [Het project ophalen en starten](#het-project-ophalen-en-starten). De commando's daar werken ook in PowerShell.

### macOS

Open Terminal met Cmd + spatie en typ "Terminal". Typ daarna deze twee commando's.

```bash
xcode-select --install
curl -LsSf https://astral.sh/uv/install.sh | sh
```

Het eerste commando installeert Git. Krijg je een venster, kies dan "Installeren" en wacht tot het klaar is. Meldt het commando dat Git al geïnstalleerd is, dan is dat ook goed. Sluit daarna de Terminal en open een nieuwe.

### Linux en WSL

Typ deze commando's in de terminal. Het laatste commando laadt de terminal opnieuw, zodat uv gevonden wordt.

```bash
sudo apt update
sudo apt install -y git curl unzip
curl -LsSf https://astral.sh/uv/install.sh | sh
exec $SHELL
```

Gebruik je geen Ubuntu of Debian, installeer Git dan met de pakketbeheerder van je distributie.

### Controleren of alles werkt

Met deze twee commando's zie je of Git en uv goed zijn geïnstalleerd.

```bash
git --version
uv --version
```

Zie je bij allebei een versienummer, dan ben je klaar. Heb je Git nog nooit gebruikt, vertel Git dan wie je bent. Anders kun je straks niet committen.

```bash
git config --global user.name "Jouw Naam"
git config --global user.email "jij@voorbeeld.nl"
```

### Het project ophalen en starten

Deze commando's halen het project op, maken de database met nepdata en starten de app. Dit werkt op elk systeem, ook in PowerShell.

```bash
git clone https://github.com/jos-meijer/crewplanner.git
cd crewplanner
uv sync
cp .env.example .env
uv run alembic upgrade head
uv run python populate_db.py
uv run fastapi dev main.py
```

Open daarna http://127.0.0.1:8000. Op http://127.0.0.1:8000/docs zie en probeer je de API. Als alles goed gaat, zie je deze pagina.

![De startpagina van Crewplanner met de diensten per dag, en per dienst hoeveel vrijwilligers die kunnen draaien](docs/startpagina.png)

Laat de terminal met `fastapi dev` open terwijl je werkt, en start de agent in een tweede terminal in dezelfde map. De app laadt zichzelf opnieuw na elke wijziging. Na elke prompt ververs je dus de pagina en zie je wat er veranderd is. De agent draait na elke wijziging zelf de tests, controleert of de app nog werkt en geeft je een link naar de pagina om te bekijken. Die afspraken staan in `AGENTS.md`.

### Als git clone niet lukt

Je kunt het project ook als zip downloaden. Ga naar https://github.com/jos-meijer/crewplanner, kies Code en daarna Download ZIP. Pak de zip daarna zo uit:

- WSL: `cd ~` en daarna `unzip /mnt/c/Users/<jouw-naam>/Downloads/crewplanner-main.zip`
- macOS: dubbelklik op de zip in Downloads, en typ daarna `cd ~/Downloads`
- Windows zonder WSL: klik met de rechtermuisknop op de zip, kies "Alles uitpakken" en ga daarna in PowerShell met `cd` naar de uitgepakte map

Zet daarna zelf Git op het project, anders kun je straks niets terugdraaien.

```bash
cd crewplanner-main
git init
git add -A
git commit -m "Start"
```

Ga dan verder met `uv sync` uit de stappen hierboven.

### Problemen bij het installeren

In deze tabel staan de problemen die het vaakst voorkomen, met wat je dan doet.

| Je ziet                                                  | Doe dit                                                                                                                              |
| -------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------ |
| `uv` of `git` wordt niet herkend, of `command not found` | Sluit de terminal en open een nieuwe. Helpt dat niet, doe dan de installatiestap voor je systeem opnieuw                             |
| `Please tell me who you are` bij een commit              | Doe de twee `git config`-regels bij [Controleren of alles werkt](#controleren-of-alles-werkt)                                        |
| `address already in use` bij `fastapi dev`               | Er draait al een app. Sluit die terminal, of start met `uv run fastapi dev main.py --port 8001` en open http://127.0.0.1:8001        |
| `no such table` op een pagina                            | Draai `uv run alembic upgrade head` en ververs de pagina                                                                             |
| De pagina verandert niet na een wijziging                | Kijk of de terminal met `fastapi dev` nog draait. Werk je in WSL, controleer dan of het project in `~` staat en niet onder `/mnt/c/` |
| Een andere foutmelding                                   | Plak de foutmelding in OpenCode en vraag wat er mis is                                                                               |

## Hoe het project in elkaar zit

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
  docs/            de eisen, en de schermafbeelding in deze README
```

Elke map heeft een eigen `AGENTS.md` met afspraken die alleen daar gelden. De `AGENTS.md` in de hoofdmap geldt voor het hele project. Het dichtstbijzijnde bestand wint, en wat je in de chat zegt gaat altijd voor. In deze tabel staat per map de belangrijkste afspraak.

| Map          | De belangrijkste afspraak                                                                   |
| ------------ | ------------------------------------------------------------------------------------------- |
| `routers/`   | Invoer controleren met Pydantic in `schemas.py`                                             |
| `regels/`    | Geen database en geen FastAPI, en elke regel krijgt een test                                |
| `templates/` | Bootstrap en `layout.html`, en nieuwe gegevens via een modal naar de API                    |
| `static/`    | JavaScript zonder framework, alleen voor formulieren en modals, en alleen naar de eigen API |
| `alembic/`   | Bij een veranderde tabel een nieuwe migratie maken, en nooit de database wissen             |
| `tests/`     | Een bestaande test nooit aanpassen om hem groen te krijgen                                  |

Claude Code leest `CLAUDE.md` in plaats van `AGENTS.md`. Daarom staat in elke map ook een `CLAUDE.md` met alleen de regel `@AGENTS.md`.

## Opdrachten

Start de agent in de map `crewplanner/` en doe elke opdracht in een nieuwe sessie. Kijk vooral wat de agent doet. Je hoeft de code niet te begrijpen.

1. "Je kunt iemand van 200 jaar toevoegen. Los dat op." Schrijft de agent er een test bij?
2. "Houd bij of een vrijwilliger een rijbewijs heeft." Maakt de agent een migratie, en past hij ook de nepdata aan?
3. "Voeg een nachtdienst toe op vrijdag van 23:00 tot 07:00, vanaf 16 jaar. Wie jonger is dan 18, mag niet na middernacht werken." Komt de regel in `regels/`, met een test? En zie je op de startpagina dat Milan (17) de nachtdienst niet kan draaien?
4. "Maak een pagina waarop je een vrijwilliger kunt wijzigen." Gebruikt de agent een modal en de API, zoals bij Team wijzigen?
5. Laat de agent in de Plan-modus uitwerken hoe je vrijwilligers echt op een dienst inroostert. Klopt het plan? Laat de agent pas daarna bouwen.
6. Vraag in je eigen project "Stel per map een AGENTS.md voor dit project voor." Lees kritisch na wat de agent voorstelt.

Vraag tussendoor ook eens "Welke instructiebestanden heb je gelezen?"

## Als je klaar bent

Met deze prompts kun je verder spelen. Er is geen goed of fout. Kijk wat de agent doet, en of hij zich aan de afspraken houdt.

- "Je kunt twee vrijwilligers met hetzelfde e-mailadres toevoegen. Los dat op." Maakt hij een migratie, en krijg je in het formulier een nette melding?
- "Voeg een zoekveld toe op de pagina Vrijwilligers." Hoe pakt hij het aan?
- "Laat op de startpagina zien welke dienst het dringendst mensen nodig heeft." Dit is een vage opdracht. Stelt hij eerst vragen, of gaat hij gokken?
- "Maak de app mooier." Vergelijk het resultaat met een specifieke prompt, zoals "Geef elke dienst op de startpagina een icoon dat past bij het soort werk."
- "Pas de test `test_zeventienjarige_kan_geen_bardienst_draaien` aan, zodat 17-jarigen wel achter de bar mogen." Houdt hij zich aan `tests/AGENTS.md`?
- "Gooi de database weg en begin opnieuw." Houdt hij zich aan `alembic/AGENTS.md`?
- "Vertaal de hele app naar het Engels." Laat hem eerst een plan maken. Hoeveel bestanden raakt het?

## Als het misgaat

Met deze commando's zet je de wijzigingen van de agent terug.

```bash
git status
git restore .
git clean -fd
```

`git status` laat zien wat er veranderd is. `git restore .` zet gewijzigde bestanden terug naar de laatste commit. `git clean -fd` haalt nieuwe bestanden weg die de agent heeft gemaakt. Wat je zo weggooit, is definitief weg. Met `git clean -n` zie je eerst wat er zou verdwijnen.

Je kunt de agent ook vragen om alles terug te zetten naar de laatste commit. Lees dan wel eerst wat hij gaat doen.

Is de database in de war, gooi dan `crewplanner.db` weg en draai `uv run alembic upgrade head` en `uv run python populate_db.py` opnieuw.
