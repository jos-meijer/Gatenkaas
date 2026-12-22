# Eisen

Dit document beschrijft wat Gatenkaas moet kunnen, voor wie en waarom. Hoe het gebouwd is, staat in [plan.md](../plan.md).

## Waarvoor dit project bedoeld is

Dit is een opzet om mee te oefenen. Je kunt de app aanpassen, uitbreiden of ombouwen tot iets heel anders. De planner hieronder is een verzonnen gebruiker. Die hebben we nodig om keuzes te kunnen maken.

## Het probleem

Een festival heeft voor elke dienst genoeg vrijwilligers nodig. Niet iedereen mag elke dienst draaien. De planner houdt dat nu bij in losse lijstjes en ziet daardoor pas laat dat een dienst niet vol is, of dat er iemand staat die daar niet mag staan.

## De gebruiker

Gatenkaas is er voor de **planner**: degene bij de organisatie die alle diensten gevuld moet krijgen. De planner werkt met alle teams en alle vrijwilligers.

Het doel is bereikt als de planner in één oogopslag ziet welke diensten nog mensen nodig hebben, en die meteen kan indelen.

## Begrippen

| Begrip                 | Betekenis                                                                     |
| ---------------------- | ----------------------------------------------------------------------------- |
| Dienst                 | Werk op een vaste dag en tijd, waarvoor een aantal mensen nodig is            |
| Kan ingedeeld worden   | De vrijwilliger voldoet aan alle voorwaarden, maar staat er nog niet op       |
| Ingeroosterd           | De planner heeft de vrijwilliger echt op de dienst gezet                      |
| Vol                    | Er zijn net zoveel vrijwilligers ingeroosterd als er nodig zijn               |
| Onvoldoende informatie | Er ontbreekt een gegeven, dus we weten niet of de vrijwilliger hier mag staan |

## De eisen

Elke eis heeft een reden en een acceptatiecriterium. Aan het acceptatiecriterium zie je of de eis gehaald is.

### E1. Zien welke diensten nog mensen nodig hebben

Zo weet de planner waar het werk ligt.

- **Gegeven** een dienst waarvoor 3 mensen nodig zijn en waarop er 1 is ingeroosterd
- **Als** de planner het rooster opent
- **Dan** staat er bij die dienst "1 van 3 ingeroosterd"

Status: gebouwd

### E2. Een vrijwilliger inroosteren

Dit is het eigenlijke werk van de planner. De app bewaakt de voorwaarden, zodat de planner ze niet uit het hoofd hoeft te kennen.

- **Gegeven** een vrijwilliger die een dienst kan draaien
- **Als** de planner op Inroosteren klikt
- **Dan** staat de vrijwilliger op de dienst

Voldoet de vrijwilliger niet, dan kan inroosteren niet en staat erbij waarom.

Status: gebouwd

### E3. Een vrijwilliger van een dienst halen

Mensen zeggen af, en een planner vergist zich weleens.

- **Gegeven** een vrijwilliger die op een dienst staat
- **Als** de planner die van de dienst haalt
- **Dan** is er weer een plek vrij, en blijft de vrijwilliger zelf bestaan

Status: gebouwd

### E4. Een volle dienst neemt niemand meer aan

Te veel mensen op de ene dienst betekent te weinig op een andere.

- **Gegeven** een dienst waarvoor 2 mensen nodig zijn en waarop er 2 zijn ingeroosterd
- **Als** de planner een derde vrijwilliger wil inroosteren
- **Dan** kan dat niet, met als reden dat de dienst vol is

Status: gebouwd

### E5. Ontbrekende gegevens aanvullen

Bij "Onvoldoende informatie" moet de planner verder kunnen, zonder de vrijwilliger te verwijderen en opnieuw in te voeren.

- **Gegeven** een vrijwilliger van wie de geboortedatum ontbreekt
- **Als** de planner de geboortedatum invult
- **Dan** staat er bij elke dienst meteen of de vrijwilliger die kan draaien

Zolang de geboortedatum ontbreekt, kan de planner deze vrijwilliger niet inroosteren.

Een EHBO-diploma is ja, nee of onbekend. Onbekend telt als nee.

Status: gebouwd

### E6. Niemand staat op twee plekken tegelijk

- **Gegeven** een vrijwilliger die op zaterdag van 11:00 tot 19:00 bij de kassa staat
- **Als** de planner die ook op de EHBO-post van 12:00 tot 00:00 wil zetten
- **Dan** kan dat niet, met als reden de dienst waarmee het overlapt

Twee diensten die precies op elkaar aansluiten, mogen wel.

Status: gebouwd

### E7. Wie niet meer voldoet, staat niet meer op de dienst

Gegevens worden soms verbeterd, ook nadat iemand is ingeroosterd. Op een dienst staat nooit iemand die daar niet mag staan. De planner ziet het vooraf, zodat er niet ongemerkt een gat ontstaat.

- **Gegeven** een vrijwilliger die op de bardienst staat
- **Als** de planner de geboortedatum verbetert, en de vrijwilliger op die dag 17 blijkt te zijn
- **Dan** staat er vóór het opslaan van welke dienst de vrijwilliger af gaat en waarom
- **En** is die plek na het opslaan weer vrij

Status: gebouwd

### E8. Het rooster automatisch vullen

Met de hand elke plek vullen kost tijd. De app doet een voorstel, en de planner beslist.

- **Gegeven** een rooster met vrije plekken
- **Als** de planner op Vul automatisch klikt
- **Dan** staat er bij elke plek die gevuld kan worden een naam, en is er nog niets opgeslagen
- **En** staan die mensen pas op de dienst als de planner op Overnemen klikt

Het voorstel houdt zich aan alle regels hierboven. De dienst met de minste keuze komt eerst, en daarna krijgt steeds degene met de minste uren een plek. Een plek waar niemand op kan, blijft leeg.

Status: gebouwd

### E9. Vrijwilligers uploaden uit Excel of csv

Wie nu in Excel werkt, wil niet iedereen opnieuw intypen. De planner ziet eerst wat er gebeurt, zodat er geen halve lijst in de app komt.

- **Gegeven** een Excel- of csv-bestand met tien vrijwilligers, waarvan er bij één het e-mailadres ontbreekt
- **Als** de planner dat bestand kiest
- **Dan** staat bij die ene rij wat er mis is, en is er nog niets opgeslagen
- **En** kan de planner de andere negen toevoegen

De kolommen zijn naam, e-mailadres, team, geboortedatum en EHBO-diploma. Staan er kolomnamen boven, dan maakt de volgorde niet uit. Wie met dezelfde naam en hetzelfde e-mailadres al in de app staat, wordt overgeslagen. Namen met accenten komen goed over. Bij een Excel-bestand telt het eerste tabblad. Een ander soort bestand geeft een duidelijke melding.

Status: gebouwd

### E10. Iemand het eigen rooster sturen

Vrijwilligers hoeven zo geen app te installeren. De planner stuurt het rooster via de groepsapp of de mail.

- **Gegeven** een vrijwilliger die op twee diensten staat
- **Als** de planner op Kopieer rooster klikt
- **Dan** is er een tekst gekopieerd met de dagen, tijden en namen van die twee diensten

Status: gebouwd

### E11. Het rooster exporteren

De planner kan het rooster zo delen, printen of bewaren buiten de app.

- **Gegeven** een dienst waarvoor 3 mensen nodig zijn en waarop er 2 zijn ingeroosterd
- **Als** de planner op Exporteer rooster klikt en het bestand in Excel opent
- **Dan** staan er voor die dienst drie rijen: twee met een naam, en één met "Nog vrij"

De kolommen zijn datum, begin, einde, dienst, naam en team. E-mailadressen en geboortedatums gaan niet mee. Het is een csv-bestand dat Excel direct goed opent.

Status: gebouwd

### E12. Een link naar het eigen rooster

Een vrijwilliger ziet het eigen rooster zonder app of account, en de computer van de planner hoeft niet aan te staan.

- **Gegeven** Daan, die op twee diensten staat
- **Als** de planner bij Daan op Genereer link klikt
- **Dan** is er een link gekopieerd om in WhatsApp te plakken
- **En** ziet Daan met die link overal op de telefoon alleen de eigen twee diensten, met dag, tijd en naam

De link laat het rooster zien van het moment waarop hij is gemaakt, en die datum staat op de pagina. Verandert het rooster, dan stuurt de planner een nieuwe link. In de link staan alleen de voornaam, de datum en de diensten. Wie de link krijgt, kan hem lezen, ook als die is doorgestuurd. Aanpassen in Gatenkaas kan er niet mee.

Status: gebouwd

### E13. Een overzicht als startpagina

De planner ziet zo meteen wat er nog moet gebeuren.

- **Gegeven** een rooster met 10 vrije plekken, en een vrijwilliger zonder geboortedatum
- **Als** de planner Gatenkaas opent
- **Dan** staat er per dag hoeveel plekken er vrij zijn, en welke vrijwilliger nog gegevens mist
- **En** is alles aan te klikken, zodat de planner het meteen kan oplossen

Het rooster heeft een eigen plek in het menu, naast Vrijwilligers en Teams. Een onbekend EHBO-diploma telt als nee, en staat daarom niet op het overzicht.

Status: gebouwd

## Besluiten

Bij het opstellen van de eisen waren dit de keuzes. Een andere keuze had een andere app opgeleverd.

| Vraag                                                    | Besluit               | Waarom                                                                                        |
| -------------------------------------------------------- | --------------------- | --------------------------------------------------------------------------------------------- |
| Voor wie is de app?                                      | De planner            | Die heeft het probleem. Een teamleider of vrijwilliger vraagt om andere schermen en een login |
| Mag je iemand inroosteren van wie de geboortedatum ontbreekt? | Nee, eerst aanvullen  | Anders kan er ongemerkt een minderjarige achter de bar staan                                  |
| Mogen diensten overlappen?                               | Nee                   | Niemand kan op twee plekken tegelijk zijn                                                     |
| Wat als iemand later niet meer voldoet?                  | Van de dienst halen, na een waarschuwing | Wie er niet mag staan, telt niet mee. De plek is dan echt vrij |
| Vragen we de leeftijd of de geboortedatum?               | De geboortedatum      | Dan weet je precies hoe oud iemand op de dag van de dienst is                                 |
| Hoe ziet een vrijwilliger het eigen rooster?             | Met een link waar het rooster in zit | Zo hoeft er geen rooster online te staan en geen computer aan. Een oude link blijft wel het oude rooster tonen |
| Mag een EHBO-diploma onbekend zijn?                      | Ja, dat telt als nee  | Zo zie je wie je het nog moet vragen, en staat er nooit iemand zonder diploma op de EHBO-post |

## Wat we bewust niet doen

- **Een login.** Wie de app kan openen, ziet alles en kan alles aanpassen. Een vrijwilliger krijgt alleen een link met de eigen diensten, en komt daarmee niet in de app.
- **Beschikbaarheid.** De app weet niet wanneer iemand kan. De planner vraagt dat zelf na, ook bij een automatisch voorstel.
- **Diensten beheren.** De lijst met diensten staat vast in de code.
- **Diensten bij een team.** Iedereen die aan de voorwaarden voldoet, kan op elke dienst staan, uit welk team dan ook.
