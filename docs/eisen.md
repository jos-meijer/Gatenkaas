# Eisen

Dit document beschrijft wat Crewplanner moet kunnen, voor wie en waarom. Hoe het gebouwd is, staat in [plan.md](../plan.md).

## Het probleem

Een festival heeft voor elke dienst genoeg vrijwilligers nodig. Niet iedereen mag elke dienst draaien. De planner houdt dat nu bij in losse lijstjes en ziet daardoor pas laat dat een dienst niet vol is, of dat er iemand staat die daar niet mag staan.

## De gebruiker

Crewplanner is er voor de **planner**: degene bij de organisatie die alle diensten gevuld moet krijgen. De planner werkt met alle teams en alle vrijwilligers.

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
- **Als** de planner de startpagina opent
- **Dan** staat er bij die dienst "1 van 3 ingeroosterd"

Status: nog te bouwen

### E2. Een vrijwilliger inroosteren

Dit is het eigenlijke werk van de planner. De app bewaakt de voorwaarden, zodat de planner ze niet uit het hoofd hoeft te kennen.

- **Gegeven** een vrijwilliger die een dienst kan draaien
- **Als** de planner op Inroosteren klikt
- **Dan** staat de vrijwilliger op de dienst

Voldoet de vrijwilliger niet, dan kan inroosteren niet en staat erbij waarom.

Status: nog te bouwen

### E3. Een vrijwilliger van een dienst halen

Mensen zeggen af, en een planner vergist zich weleens.

- **Gegeven** een vrijwilliger die op een dienst staat
- **Als** de planner die van de dienst haalt
- **Dan** is er weer een plek vrij, en blijft de vrijwilliger zelf bestaan

Status: nog te bouwen

### E4. Een volle dienst neemt niemand meer aan

Te veel mensen op de ene dienst betekent te weinig op een andere.

- **Gegeven** een dienst waarvoor 2 mensen nodig zijn en waarop er 2 zijn ingeroosterd
- **Als** de planner een derde vrijwilliger wil inroosteren
- **Dan** kan dat niet, met als reden dat de dienst vol is

Status: nog te bouwen

### E5. Ontbrekende gegevens aanvullen

Bij "Onvoldoende informatie" moet de planner verder kunnen, zonder de vrijwilliger te verwijderen en opnieuw in te voeren.

- **Gegeven** een vrijwilliger van wie de leeftijd ontbreekt
- **Als** de planner de leeftijd invult
- **Dan** staat er bij elke dienst meteen of de vrijwilliger die kan draaien

Zolang de leeftijd ontbreekt, kan de planner deze vrijwilliger niet inroosteren.

Status: nog te bouwen

### E6. Niemand staat op twee plekken tegelijk

- **Gegeven** een vrijwilliger die op zaterdag van 11:00 tot 19:00 bij de kassa staat
- **Als** de planner die ook op de EHBO-post van 12:00 tot 00:00 wil zetten
- **Dan** kan dat niet, met als reden de dienst waarmee het overlapt

Twee diensten die precies op elkaar aansluiten, mogen wel.

Status: nog te bouwen

### E7. Zien wie niet meer voldoet

Gegevens veranderen, ook nadat iemand is ingeroosterd. De app haalt niemand stilletjes van een dienst, want dan ontstaat er een gat dat de planner niet ziet.

- **Gegeven** een vrijwilliger van 18 die op de bardienst staat
- **Als** de leeftijd wordt gewijzigd in 17
- **Dan** blijft de vrijwilliger op de dienst staan, met een melding dat die niet meer voldoet en waarom

Status: nog te bouwen

## Besluiten

Bij het opstellen van de eisen waren dit de keuzes. Een andere keuze had een andere app opgeleverd.

| Vraag                                                    | Besluit               | Waarom                                                                                        |
| -------------------------------------------------------- | --------------------- | --------------------------------------------------------------------------------------------- |
| Voor wie is de app?                                      | De planner            | Die heeft het probleem. Een teamleider of vrijwilliger vraagt om andere schermen en een login |
| Mag je iemand inroosteren van wie de leeftijd ontbreekt? | Nee, eerst aanvullen  | Anders kan er ongemerkt een minderjarige achter de bar staan                                  |
| Mogen diensten overlappen?                               | Nee                   | Niemand kan op twee plekken tegelijk zijn                                                     |
| Wat als iemand later niet meer voldoet?                  | Laten staan en melden | De planner beslist, niet de app                                                               |

## Wat we bewust niet doen

- **Een login.** Iedereen ziet alles. Je kunt vrijwilligers wel per team bekijken, maar niets is afgeschermd.
- **Beschikbaarheid.** De app weet niet wanneer iemand kan. De planner vraagt dat zelf na.
- **Diensten beheren.** De lijst met diensten staat vast in de code.
- **Diensten bij een team.** Iedereen die aan de voorwaarden voldoet, kan op elke dienst staan, uit welk team dan ook.
