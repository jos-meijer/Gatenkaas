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
| POST    | `/api/vrijwilligers/plakken/controle` | Per geplakte rij wat er mis is. Slaat niets op      |
| POST    | `/api/vrijwilligers/plakken`       | De goede rijen toevoegen, de rest overslaan            |
| GET     | `/api/teams`                       | Alle teams                                             |
| POST    | `/api/teams`                       | Team toevoegen                                         |
| GET     | `/api/teams/{naam}`                | Eén team                                               |
| PUT     | `/api/teams/{naam}`                | Team hernoemen, waarbij de vrijwilligers meeverhuizen  |
| DELETE  | `/api/teams/{naam}`                | Team verwijderen, alleen als er niemand in zit         |
| GET     | `/api/diensten`                    | Alle diensten                                          |
| GET     | `/api/diensten/voorstel`           | Wie er op de vrije plekken kan. Slaat niets op         |
| GET     | `/api/diensten/{id}/indeling`      | Per vrijwilliger of die de dienst kan draaien          |
| POST    | `/api/diensten/{id}/inroosteringen` | Vrijwilliger inroosteren, of een 409 met de reden     |
| DELETE  | `/api/diensten/{id}/inroosteringen/{vrijwilliger_id}` | Vrijwilliger van de dienst halen |

## Pagina's

De pagina's halen hun data zelf uit de database.

| Pad                                       | Wat                                                                                                      |
| ----------------------------------------- | -------------------------------------------------------------------------------------------------------- |
| `/`                                       | Het rooster per dag, met de vrijwilligers ernaast. Hier rooster je in, met klikken of slepen |
| `/diensten/{id}`                          | Wie er staat, wie er kan, wie niet en waarom                                                             |
| `/vrijwilligers` en `/vrijwilligers/{id}` | Alle vrijwilligers, en per vrijwilliger de gegevens en de diensten                                       |
| `/teams/{naam}`                           | De vrijwilligers van één team. Hier voeg je teams toe, wijzig je teams en verwijder je teams             |

## De regels voor het indelen

De regels gelden in deze volgorde, en de eerste die geldt bepaalt de uitkomst:

1. De dienst is vol → Kan niet
2. De vrijwilliger staat al op een dienst die overlapt → Kan niet
3. Er is een EHBO-diploma nodig en de vrijwilliger heeft dat niet, of het is onbekend → Kan niet
4. De geboortedatum ontbreekt → Onvoldoende informatie
5. De vrijwilliger is op de dag van de dienst jonger dan de minimale leeftijd → Kan niet
6. Anders → Kan ingedeeld worden

## Het rooster automatisch vullen

`voorstel` in `regels/indeling.py` kiest steeds de dienst met de minste keuze, en daarvoor de vrijwilliger met de minste uren. Na Overnemen roostert de browser iedereen één voor één in via de gewone route, dus alle regels gelden opnieuw. Het is een eenvoudige aanpak: een betere verdeling kan bestaan.

## Hoe het rooster zich ververst

Alle regels staan in Python en alle opmaak in de templates. Na elke actie haalt `static/js/inroosteren.js` de pagina opnieuw op, en vervangt alleen de delen met `data-ververs`. Een dienst opent links in een paneel, met het rooster ernaast. Een vrijwilliger opent in een venster in het midden. Allebei tonen ze het deel met `data-paneelinhoud` van de gewone pagina. Zonder JavaScript zijn het gewone links. Het rooster staat twee keer op de pagina, als dagen en als tijdlijn. De planner kiest welke zichtbaar is.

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
- [x] Vrijwilligers plakken uit Excel (E9), met `regels/plakken.py`
- [x] Het eigen rooster van een vrijwilliger kopiëren als tekst (E10), met `regels/bericht.py`

## Nog open

Dit moet nog gebeuren.

- Een echte login. Nu kan iedereen elk team en elke vrijwilliger bekijken.
- Een scherm om diensten te beheren.
