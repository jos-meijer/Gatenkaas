# Plan

Dit plan beschrijft hoe Gatenkaas in elkaar zit en hoe ver het is. Wat de app moet kunnen, voor wie en waarom, staat in [docs/eisen.md](docs/eisen.md).

## Doel

Een prototype waarmee de planner van een festival vrijwilligers vastlegt en inroostert, en ziet welke diensten nog mensen nodig hebben.

## Wat er is opgeslagen

De begrippen en hun samenhang staan in [docs/domeinmodel.md](docs/domeinmodel.md). Hier staat wat daarvan nu gebouwd is. Het prototype kent drie tabellen en een vaste lijst met diensten.

- Team (tabel): de naam, in kleine letters. Bar, kassa, opbouw en informatie staan er vanaf het begin in.
- Vrijwilliger (tabel): naam, e-mailadres, team (de naam van een team), geboortedatum (mag leeg), en EHBO-diploma (ja, nee of onbekend).
- Inroostering (tabel): het id van een dienst en het id van een vrijwilliger. Een combinatie komt maar één keer voor.
- Dienst: een vaste lijst in `regels/diensten.py`, met naam, begin, einde, het aantal mensen dat nodig is, de minimale leeftijd, en of er een EHBO-diploma nodig is. Het id komt uit de naam.

## API

Alle routes staan onder `/api`.

| Methode | Pad                                | Wat                                                    |
| ------- | ---------------------------------- | ------------------------------------------------------ |
| GET     | `/api/vrijwilligers`               | Alle vrijwilligers, of met `?team=bar` alleen één team |
| POST    | `/api/vrijwilligers`               | Vrijwilliger toevoegen                                 |
| GET     | `/api/vrijwilligers/{id}`          | Eén vrijwilliger                                       |
| PUT     | `/api/vrijwilligers/{id}`          | Vrijwilliger wijzigen. Gaat die daardoor van een dienst af, dan is `?bevestigd=true` nodig |
| DELETE  | `/api/vrijwilligers/{id}`          | Vrijwilliger verwijderen, ook van alle diensten        |
| GET     | `/api/vrijwilligers/{id}/diensten` | Per dienst of de vrijwilliger die kan draaien          |
| POST    | `/api/vrijwilligers/uploaden/controle` | Per rij uit het bestand wat er mis is. Slaat niets op |
| POST    | `/api/vrijwilligers/uploaden`      | De goede rijen toevoegen, de rest overslaan            |
| GET     | `/api/teams`                       | Alle teams                                             |
| POST    | `/api/teams`                       | Team toevoegen                                         |
| GET     | `/api/teams/{naam}`                | Eén team                                               |
| PUT     | `/api/teams/{naam}`                | Team hernoemen, waarbij de vrijwilligers meeverhuizen  |
| DELETE  | `/api/teams/{naam}`                | Team verwijderen, alleen als er niemand in zit         |
| GET     | `/api/diensten`                    | Alle diensten                                          |
| GET     | `/api/diensten/export`             | Het rooster als csv-bestand                            |
| GET     | `/api/diensten/voorstel`           | Wie er op de vrije plekken kan. Slaat niets op         |
| GET     | `/api/diensten/{id}/indeling`      | Per vrijwilliger of die de dienst kan draaien          |
| POST    | `/api/diensten/{id}/inroosteringen` | Vrijwilliger inroosteren, of een 409 met de reden     |
| DELETE  | `/api/diensten/{id}/inroosteringen/{vrijwilliger_id}` | Vrijwilliger van de dienst halen |

## Pagina's

De pagina's halen hun data zelf uit de database.

| Pad                                       | Wat                                                                                                      |
| ----------------------------------------- | -------------------------------------------------------------------------------------------------------- |
| `/`                                       | Het overzicht: per dag de vrije plekken, en wie nog een geboortedatum mist |
| `/rooster`                                | Het rooster per dag, met de vrijwilligers ernaast. Hier rooster je in, met klikken of slepen |
| `/diensten/{id}`                          | Wie er staat, wie er kan, wie niet en waarom                                                             |
| `/vrijwilligers` en `/vrijwilligers/{id}` | Alle vrijwilligers, en per vrijwilliger de gegevens en de diensten                                       |
| `/teams/{naam}`                           | De vrijwilligers van één team. Hier voeg je teams toe, wijzig je teams en verwijder je teams             |
| `/mijn-diensten/`                         | De pagina die een link van Genereer link opent. Staat los van de app, in `docs/mijn-diensten/`            |

## De link voor een vrijwilliger

Het rooster van de vrijwilliger zit in de link zelf, achter het hekje. Een browser stuurt dat deel nooit naar een server. `link_voor` in `regels/bericht.py` maakt de link, en `docs/mijn-diensten/index.html` laat hem zien. Die pagina is voor iedereen gelijk en staat op GitHub Pages. Waar hij staat, zet je bij `LINK_ADRES` in `.env`. Verander je hoe de link in elkaar zit, dan werken links die al verstuurd zijn niet meer.

## De regels voor het indelen

De regels gelden in deze volgorde, en de eerste die geldt bepaalt de uitkomst:

1. De dienst is vol → Kan niet
2. De vrijwilliger staat al op een dienst die overlapt → Kan niet
3. Er is een EHBO-diploma nodig en de vrijwilliger heeft dat niet, of het is onbekend → Kan niet
4. De geboortedatum ontbreekt → Onvoldoende informatie
5. De vrijwilliger is op de dag van de dienst jonger dan de minimale leeftijd → Kan niet
6. Anders → Kan ingedeeld worden

## Inroosteren op één plek

Alleen `inroosteren.py` verandert wie er op een dienst staat. Elke wijziging controleert eerst de regels en slaat dan op, en de volgende wacht zolang. Zo raakt een dienst niet te vol als er twee verzoeken tegelijk komen. Dit werkt zolang de app als één proces draait. `populate_db.py` zet de nepdata rechtstreeks klaar, zonder deze controle.

## Het rooster automatisch vullen

`voorstel` in `regels/indeling.py` kiest steeds de dienst met de minste keuze, en daarvoor de vrijwilliger met de minste uren. Na Overnemen roostert de browser iedereen één voor één in via de gewone route, dus alle regels gelden opnieuw. Het is een eenvoudige aanpak: een betere verdeling kan bestaan.

## Hoe het rooster zich ververst

Alle regels staan in Python en alle opmaak in de templates. Na elke actie haalt `static/js/inroosteren.js` de pagina opnieuw op, en vervangt alleen de delen met `data-ververs`. Een dienst en een vrijwilliger openen in hetzelfde venster in het midden. Dat toont het deel met `data-vensterinhoud` van de gewone pagina. Zonder JavaScript zijn het gewone links. Het rooster staat twee keer op de pagina, als dagen en als tijdlijn. De planner kiest welke zichtbaar is.

## Hoe je van pagina wisselt

Turbo haalt een pagina al op als de muis op de link staat, en wisselt daarna alleen de inhoud. Het tabblad laat daardoor geen laadrondje zien. `static/js/app.js` start na elke wissel de scripts van de pagina.

## Stand van zaken

Dit werkt al.

- [x] Vrijwilligers toevoegen en tonen, via de API en de pagina's
- [x] Per vrijwilliger zien welke diensten die kan draaien, met de reden
- [x] De vrijwilligers per team bekijken. Dit is een filter, geen afscherming
- [x] Migraties met Alembic, tests met een eigen testdatabase
- [x] Teams toevoegen, bekijken, wijzigen en verwijderen
- [x] Vrijwilligers wijzigen en verwijderen (E5 en E7)
- [x] Vrijwilligers inroosteren en van een dienst halen (E1 t/m E4 en E6)
- [x] Een voorstel om het rooster automatisch te vullen (E8)
- [x] Vrijwilligers uploaden uit Excel of csv (E9), met `regels/uploaden.py`
- [x] Het eigen rooster van een vrijwilliger kopiëren als tekst (E10), met `regels/bericht.py`
- [x] Het rooster exporteren (E11), met `regels/exporteren.py`
- [x] Een link naar het eigen rooster (E12), met `regels/bericht.py` en `docs/mijn-diensten/`
- [x] Een overzicht als startpagina (E13), met `templates/overzicht.html`

## Nog open

Dit moet nog gebeuren.

- Een echte login voor het beheer. Nu kan iedereen elk team en elke vrijwilliger bekijken.
- Een scherm om diensten te beheren.
