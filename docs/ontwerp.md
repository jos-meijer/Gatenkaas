# Ontwerp

Dit document laat zien hoe we tot het ontwerp zijn gekomen, en welke regels ervoor gelden. Wat de app moet kunnen, staat in [eisen.md](eisen.md). Welke begrippen er zijn, staat in [domeinmodel.md](domeinmodel.md).

## De stappen

We volgen de vier fasen van de [Double Diamond](https://www.designcouncil.org.uk/our-resources/the-double-diamond/) van de Design Council. Eerst zoek je het juiste probleem, daarna pas de oplossing. Je mag altijd terug, en dat is hier ook gebeurd.

| Fase | De vraag | Wat het opleverde | Stand |
| --- | --- | --- | --- |
| Ontdekken | Voor wie is het, en wat gaat er mis? | Het probleem en de gebruiker in [eisen.md](eisen.md) | Klaar. De planner is verzonnen, want dit is een oefenproject |
| Afbakenen | Wat moet de app kunnen, en wat niet? | De eisen, de besluiten en het [domeinmodel](domeinmodel.md) | Klaar |
| Ontwikkelen | Welke oplossingen zijn er? | Vijf rondes met ontwerpen | Ronde 5 is ingebouwd |
| Opleveren | Werkt het? | De app en de tests | Eerste versie staat, we stellen bij op wat we zien |

## Het uitgangspunt

De planner wil in één oogopslag zien waar nog mensen nodig zijn. Alles op het scherm helpt daarbij, of kan weg.

Dit project is ook een basis om zelf op verder te bouwen. Het ontwerp gebruikt daarom gewone onderdelen van Bootstrap en is niet vergroeid met de naam of het festival.

## Afgekeken van andere apps

Mensen herkennen patronen uit andere planningsapps, dus die hoeven we niet opnieuw te bedenken.

| App | Wat zij doen | Wat wij doen |
| --- | --- | --- |
| [When I Work](https://help.wheniwork.com/articles/position-view-reference-guide) | De dagen zijn kolommen. Open plekken staan tussen de namen, met een telling erbij | Dit nemen we over |
| [FestivalPro](https://festivalpro.com/features/volunteers.html) | Per dienst eerst "2/3" en daaronder de namen | Dit nemen we over |
| [When I Work](https://d1fc5y2qmnxpnr.cloudfront.net/assets/position-view-reference-scaled-e1758121970489.png) | Elke soort werk heeft een eigen kleur | Geprobeerd in ronde 4. Het was te druk, dus dit doen we niet |
| [Connecteam](https://help.connecteam.com/en/articles/6441778-how-to-create-open-shifts) | Een open dienst toont hoeveel plekken er over zijn | Dit nemen we over |
| [Rosterfy](https://rosterfy.com/features-schedules-and-rostering) | De app zet vrijwilligers automatisch op diensten | Wij doen een voorstel, en de planner beslist |
| [Planday](https://help.planday.com/en/articles/30153-get-to-know-the-desktop-schedule) | Een open dienst is rood | Dit doen we niet. Rood bewaren we voor iets dat fout is |

## De ontwerpen

In de eerste twee rondes maakten we drie ontwerpen naast elkaar. Je eerste idee is zelden het beste, en vergelijken is makkelijker dan een los ontwerp beoordelen. Nielsen Norman Group raadt minstens drie alternatieven aan ([Parallel and iterative design](https://www.nngroup.com/articles/parallel-and-iterative-design/)).

### Ronde 1

De keuze ging tussen een rooster, een werklijst en een tijdlijn. We kozen het rooster en bouwden het: wit, met dunne lijnen en blauwe links.

Op het scherm viel het tegen. Het was te leeg, en de links nodigden niet uit om iets te doen. Onze eigen regel "geen versiering" was te streng. Ook ontbraken de namen en vrije plekken, omdat inroosteren nog niet bestond.

### Ronde 2

Deze ontwerpen zijn gevuld met nepgegevens en je kunt er echt in inroosteren. Open [ontwerpen/ronde-2.html](ontwerpen/ronde-2.html) in je browser om ze te proberen.

| Ontwerp | Wat centraal staat | Sterk in | Zwak in |
| --- | --- | --- | --- |
| Blokkenschema | De tijd | Zien welke diensten tegelijk lopen | Heeft veel breedte nodig |
| **Gatenkaas** | De dienst | Zien waar nog mensen nodig zijn | Overlap zie je pas als je iemand kiest |
| Polsbandjes | De vrijwilliger | Zien wie nog ruimte heeft | Heeft veel breedte nodig |

We kozen Gatenkaas, want dat beantwoordt de vraag van de planner het snelst. Elke dienst was een stuk kaas en elke vrije plek een gat.

Bij nader inzien ging de grap te ver. De vorm kostte veel ruimte, leunde te veel op de naam, en was lastig om te bouwen tot iets anders.

### Ronde 3

We hielden de werking en lieten de kaas los. Open [ontwerpen/ronde-3.html](ontwerpen/ronde-3.html) in je browser.

- De naam en het logo blijven Gatenkaas. De rest is een gewoon rooster.
- De vrijwilligers staan links, met een zoekveld en hun uren. De dagen staan ernaast.
- Een vrije plek is een gele regel tussen de namen, waar je op klikt.
- Inroosteren kan vanaf de dienst en vanaf de vrijwilliger, met klikken of slepen.

In de app bleek pas wat er niet klopte. Dit hebben we na het bekijken aangepast:

- Het paneel lag over zaterdag en zondag heen. Het komt nu op de plek van de vrijwilligers, zodat het hele rooster zichtbaar blijft.
- Elke dienst had zes regels tekst en een balkje. Nu staan er drie regels, en staat bij de vrije plek hoeveel mensen erbij kunnen.
- Namen waren blauwe onderstreepte links. Nu is de hele rij aan te klikken.
- Pagina's gebruikten de helft van het scherm. Nu staan de lijsten naast elkaar.

### Ronde 4

Ronde 3 werkte, maar was grijs en lelijk. Alles leek op elkaar. De werking bleef, het uiterlijk is nieuw.

- Bovenaan staat in één zin hoeveel plekken er nog vrij zijn. Elk blokje ernaast is een plek.
- Elke soort werk heeft een kleur en een pictogram, en elke persoon een rondje met initialen.
- Het rooster kan ook als tijdlijn. Daarop zie je welke diensten tegelijk lopen.
- Vul automatisch doet een voorstel. Na Overnemen vliegen de mensen naar hun plek, en is het rooster vol, dan valt er confetti.
- Kies je een vrijwilliger, dan staat de reden op de vrije plek zelf. Het rooster verspringt niet meer.
- De opslaanknop zegt "Opgeslagen" als het gelukt is, en "Toch opslaan" als er eerst iets bevestigd moet worden.

### Ronde 5

Ronde 4 was te druk. Er stond veel op het scherm dat weinig zei, de dagen liepen in elkaar over en het rooster paste niet op het scherm.

- Weg zijn de kleuren en pictogrammen per soort werk, de rondjes met initialen, de blokjes met de stand en de knop Alleen met vrije plekken. De naam van een dienst zegt al wat het is.
- Elke dag is één vlak met een blauwe kop. De diensten daarin zijn gescheiden door een lijn.
- Blauw is de enige kleur in het rooster. Een lichtblauwe regel is een vrije plek. Alleen een ontbrekende geboortedatum is geel.
- Het rooster past zonder scrollen op een scherm van 1536 bij 730 pixels. De tijdlijn heeft ongeveer 950 pixels hoogte nodig.
- De leeftijd staat er alleen bij als die 18 of hoger is. De rest zie je als je de dienst opent.
- Het potlood en het kruisje verschijnen als je een rij aanwijst. Op een telefoon staan ze er altijd.

Daarna is dit nog aangepast:

- Wijzigen gebeurt altijd in een venster in het midden, bij een vrijwilliger en bij een dienst. Een dienst opende eerst links naast het rooster, maar dat kwam onverwacht.
- Bij een vrijwilliger staat elke dienst op één regel. Gegevens en diensten passen zo samen op het scherm.

## De regels voor het ontwerp

1. **Een vrije plek valt op, een volle dienst is rustig.** In onderzoek van GOV.UK vonden mensen onafgeronde taken lastiger terug als er al een paar klaar waren ([GOV.UK Task list](https://design-system.service.gov.uk/components/task-list)).
2. **Iets doen gaat met een knop.** Een knop is minstens 24 bij 24 pixels ([WCAG 2.5.8](https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum.html)).
3. **Een status lijkt niet op een knop.** Mensen klikten op gekleurde labels ([GOV.UK Tag](https://design-system.service.gov.uk/components/tag/)).
4. **Kleur staat nooit alleen.** Er staat altijd tekst bij, want niet iedereen ziet kleuren hetzelfde ([WCAG 1.4.1](https://www.w3.org/WAI/WCAG22/Understanding/use-of-color.html)).
5. **Rood betekent dat er iets fout is.** Knoppen en volle diensten zijn dus niet rood.
6. **Herkennen is makkelijker dan onthouden.** Schrijf namen voluit en zet de reden erbij ([vuistregels van Nielsen](https://www.nngroup.com/articles/ten-usability-heuristics/)).
7. **Slepen mag, maar het moet ook met klikken kunnen** ([WCAG 2.5.7](https://www.w3.org/WAI/WCAG22/Understanding/dragging-movements)). Alles werkt ook met het toetsenbord.
8. **De naam zit alleen in de naam en het logo.** Woorden en vormen in het rooster gaan over diensten, niet over kaas.

## Kleuren en letters

De kleuren staan bovenaan `static/css/main.css`, voor het lichte en het donkere thema. Wil je een eigen uiterlijk, dan begin je daar.

| Naam | Waarvoor |
| --- | --- |
| `--actie` | Wat gekozen is, en de belangrijkste knop |
| `--achtergrond` en `--vlak` | De pagina, en de vlakken die erop liggen |
| `--actie-licht` | Een vrije plek, waar je bent in het menu, en een voorstel dat nog niet is opgeslagen |
| `--dag` en `--op-dag` | De kop van een dag, en de balk bij het kiezen en bij een voorstel |
| `--aandacht` | Een gegeven dat ontbreekt |
| `--fout` | Iets dat fout is, of iets definitief verwijderen |
| `--inkt` en `--inkt-zacht` | Tekst, en tekst die minder belangrijk is |
| `--lijn` | Lijnen tussen onderdelen |

Het lettertype is Schibsted Grotesk, en de pictogrammen zijn Bootstrap Icons. Het logo staat in `static/logo.svg`. De banners bovenaan de README staan in `docs/logo-licht.svg` en `docs/logo-donker.svg`.

## Zelf testen

Deze keuzes komen uit onderzoek en voorbeelden van anderen. Of ze werken, zie je pas als iemand de app gebruikt. Bouw je hier zelf op verder, laat dan een paar mensen een opdracht doen en help niet mee. Vijf mensen is genoeg ([Nielsen](https://www.nngroup.com/articles/why-you-only-need-to-test-with-5-users/)). Bijvoorbeeld: "Welke dienst heeft het dringendst mensen nodig?"
