# Domeinmodel

Dit document beschrijft de wereld van de planner: welke dingen er zijn, hoe ze samenhangen en welke regels altijd gelden. Er staat geen techniek in. Hoe het gebouwd is, staat in [plan.md](../plan.md).

De planner, de eisen en de code gebruiken dezelfde woorden. Zegt de planner "dienst", dan heet het in de code ook `Dienst`. Eric Evans noemt dat een gedeelde taal ([Ubiquitous Language](https://martinfowler.com/bliki/UbiquitousLanguage.html)).

## Het model

```mermaid
classDiagram
    direction LR
    class Team {
        naam
    }
    class Vrijwilliger {
        naam
        e-mailadres
        geboortedatum, mag ontbreken
        EHBO-diploma, ja, nee of onbekend
    }
    class Inroostering
    class Dienst {
        naam
        datum
        begintijd en eindtijd
        aantal mensen nodig
        minimale leeftijd
        EHBO-diploma nodig, ja of nee
    }
    Team "1" -- "0..*" Vrijwilliger : bestaat uit
    Vrijwilliger "1" -- "0..*" Inroostering : heeft
    Dienst "1" -- "0..*" Inroostering : heeft
```

- **Vrijwilliger:** iemand die zich heeft aangemeld. Hoort bij precies één team.
- **Team:** een groep vrijwilligers. Het team bepaalt niet welke diensten iemand mag draaien.
- **Dienst:** werk op een vaste dag en tijd, waarvoor een aantal mensen nodig is. Loopt een dienst door na middernacht, dan hoort hij bij de dag waarop hij begint.
- **Inroostering:** de afspraak dat één vrijwilliger op één dienst staat. Dezelfde vrijwilliger staat hooguit één keer op dezelfde dienst.

## Wat je uitrekent

Deze dingen leg je niet vast. Ze volgen uit de rest, en kunnen dus nooit tegenspreken wat er in het rooster staat.

| Begrip | Hoe je het weet |
| --- | --- |
| Vrije plekken | Het aantal mensen dat nodig is, min het aantal inroosteringen |
| Vol | Er zijn geen vrije plekken meer |
| Overlap | Twee diensten hebben tijd gemeen. Sluiten ze precies op elkaar aan, dan is er geen overlap |
| Leeftijd | De geboortedatum, gerekend tot de datum van de dienst |
| Kan ingedeeld worden | De dienst heeft een vrije plek, en de vrijwilliger voldoet aan alle voorwaarden |

## Regels die altijd gelden

| Regel | Eis |
| --- | --- |
| Op een dienst staan nooit meer mensen dan nodig | E4 |
| Niemand staat op twee diensten die overlappen | E6 |
| Wie op een dienst staat, voldoet aan alle voorwaarden. Ook nadat gegevens zijn verbeterd | E2, E7 |
| Zonder geboortedatum kun je iemand niet inroosteren | E5 |
| Een onbekend EHBO-diploma telt als nee | E5 |

De eisen staan in [eisen.md](eisen.md).

## Het model geprobeerd

Een model klopt pas als het gewone en lastige situaties aankan.

| Situatie | Wat het model zegt |
| --- | --- |
| De bar loopt vrijdag van 20:00 tot 02:00. Kan dezelfde persoon zaterdag om 11:00 bij de kassa? | Ja, de diensten overlappen niet. Of negen uur rust genoeg is, regelt het model niet |
| Iemand wordt zaterdag 18. Mag die vrijdag en zaterdag achter de bar? | Vrijdag niet, zaterdag wel. De leeftijd op de dag van de dienst telt |
| Er staan 3 van de 3 mensen achter de bar, en één blijkt 17 | Die gaat van de dienst af. Er staan er dan 2 van de 3, met één vrije plek |
| Iemand uit team Kassa wil bij de afbouw helpen | Dat mag. Teams en diensten staan los van elkaar |
| Een dienst is vol en iemand zegt af | De inroostering verdwijnt, de vrijwilliger blijft bestaan, en er is weer een plek vrij |

## Terug te vinden in de code

- `Vrijwilliger`, `Team` en `Inroostering` staan in `models.py`.
- `Dienst` staat in `regels/diensten.py`, als vaste lijst.
- De regels en `Rooster`, met de vrijwilligers en wat je uitrekent, staan in `regels/indeling.py`.
- Inroosteren en van een dienst halen staan in `inroosteren.py`. Dat bestand bewaakt de regels die altijd gelden.

## Zelf iets anders bouwen

Vervang de begrippen, en houd de vorm. Bijna elk planningsprobleem heeft iemand, iets om te vullen en een afspraak daartussen.

| Hier | Zaal reserveren | Bijles plannen |
| --- | --- | --- |
| Vrijwilliger | Groep | Leerling |
| Dienst | Zaal op een tijdstip | Les |
| Inroostering | Reservering | Inschrijving |
| Minimale leeftijd en diploma | Aantal stoelen | Vak en niveau |
