# Plan

Dit plan beschrijft hoe Crewplanner in elkaar zit en hoe ver het is. Wat de app moet kunnen, voor wie en waarom, staat in [docs/eisen.md](docs/eisen.md).

## Doel

Een prototype waarmee de organisatie van een festival vrijwilligers vastlegt, en per dienst ziet of een vrijwilliger die kan draaien.

## Domeinmodel

Het prototype kent twee tabellen en een vaste lijst met diensten.

- Team (tabel): de naam, in kleine letters. Bar, kassa, opbouw en informatie staan er vanaf het begin in.
- Vrijwilliger (tabel): naam, e-mailadres, team (de naam van een team), leeftijd (mag leeg), en wel of geen EHBO-diploma.
- Dienst: een vaste lijst in `regels/diensten.py`, met naam, dag, tijd, minimale leeftijd, of er een EHBO-diploma nodig is, en de status (open of vol).

## API

Alle routes staan onder `/api`.

| Methode | Pad                                | Wat                                                    |
| ------- | ---------------------------------- | ------------------------------------------------------ |
| GET     | `/api/vrijwilligers`               | Alle vrijwilligers, of met `?team=bar` alleen één team |
| POST    | `/api/vrijwilligers`               | Vrijwilliger toevoegen                                 |
| GET     | `/api/vrijwilligers/{id}`          | Eén vrijwilliger                                       |
| DELETE  | `/api/vrijwilligers/{id}`          | Vrijwilliger verwijderen                               |
| GET     | `/api/vrijwilligers/{id}/diensten` | Per dienst of de vrijwilliger die kan draaien          |
| GET     | `/api/teams`                       | Alle teams                                             |
| POST    | `/api/teams`                       | Team toevoegen                                         |
| GET     | `/api/teams/{naam}`                | Eén team                                               |
| PUT     | `/api/teams/{naam}`                | Team hernoemen, waarbij de vrijwilligers meeverhuizen  |
| DELETE  | `/api/teams/{naam}`                | Team verwijderen, alleen als er niemand in zit         |
| GET     | `/api/diensten`                    | Alle diensten                                          |
| GET     | `/api/diensten/{id}/indeling`      | Per vrijwilliger of die de dienst kan draaien          |

## Pagina's

De pagina's halen hun data zelf uit de database.

| Pad                                       | Wat                                                                                                      |
| ----------------------------------------- | -------------------------------------------------------------------------------------------------------- |
| `/`                                       | Alle diensten per dag, met per dienst hoeveel vrijwilligers kunnen, niet kunnen of nog informatie missen |
| `/diensten/{id}`                          | Wie de dienst kan draaien, wie niet, en waarom                                                           |
| `/vrijwilligers` en `/vrijwilligers/{id}` | Alle vrijwilligers, en per vrijwilliger welke diensten                                                   |
| `/teams/{naam}`                           | De vrijwilligers van één team. Hier voeg je teams toe, wijzig je teams en verwijder je teams             |

## De regels voor het indelen

De regels gelden in deze volgorde, en de eerste die geldt bepaalt de uitkomst:

1. De dienst is vol → Kan niet
2. Er is een EHBO-diploma nodig en de vrijwilliger heeft dat niet → Kan niet
3. De leeftijd ontbreekt → Onvoldoende informatie
4. De vrijwilliger is jonger dan de minimale leeftijd → Kan niet
5. Anders → Kan ingedeeld worden

## Stand van zaken

Dit werkt al.

- [x] Vrijwilligers toevoegen en tonen, via de API en de pagina's
- [x] Per vrijwilliger zien welke diensten die kan draaien, met de reden
- [x] De vrijwilligers per team bekijken. Dit is een filter, geen afscherming
- [x] Migraties met Alembic, tests met een eigen testdatabase
- [x] Teams toevoegen, bekijken, wijzigen en verwijderen
- [x] Vrijwilligers verwijderen

## Nog open

Dit moet nog gebeuren.

- Een echte login. Nu kan iedereen elk team en elke vrijwilliger bekijken.
- Vrijwilligers echt inroosteren op een dienst (E1 t/m E4, E6 en E7).
- Vrijwilligers wijzigen (E5).
