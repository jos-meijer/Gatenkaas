# Je eigen idee bouwen

Op deze pagina staat hoe je van een eigen idee naar een werkende app komt. Gatenkaas is steeds het voorbeeld. Bij elke stap staat een tekst die je in de chat met je agent plakt, en waaraan je ziet dat je door kunt naar de volgende stap.

Begin met je eigen kopie van dit project. Hoe je die maakt en start, staat in [installeren.md](installeren.md#het-project-ophalen-en-starten). Kies een klein idee, want elke stap wordt meer werk als je app meer moet kunnen.

## Stap 1: schrijf op wat er misgaat

Een agent bouwt ook iets als je alleen "maak een rooster-app" typt. Alles wat je niet zegt, vult hij dan zelf in. Begin daarom met het probleem en laat de agent jou vragen stellen.

Bij Gatenkaas ziet de planner pas laat dat een dienst niet vol is, of dat er iemand staat die daar niet mag staan. Dat komt doordat alles in losse lijstjes staat. Met zo'n zin kun je later bij elk onderdeel nagaan of het helpt.

Vul in wat tussen de haken staat en plak dit in de chat:

```text
Ik wil een app maken voor [wie]. Dit gaat er nu mis: [wat].
Stel me vragen, één voor één, tot je het probleem begrijpt.
Vervang daarna in docs/eisen.md het probleem en de gebruiker van Gatenkaas door die van mij.
Bouw nog niets.
```

Je kunt door als iemand anders jouw stukje leest en zonder uitleg snapt wat er misgaat en voor wie.

## Stap 2: maak er eisen van

Een eis zegt wat de app moet kunnen, waarom je dat wilt en wanneer het goed is. Dat laatste heet het acceptatiecriterium, en daarmee kun je straks controleren of de agent het goed heeft gedaan.

In Gatenkaas mag niemand op twee plekken tegelijk staan. Het criterium noemt iemand die op zaterdag van 11:00 tot 19:00 bij de kassa staat. Zet de planner die ook op de EHBO-post van 12:00, dan houdt de app dat tegen en staat erbij met welke dienst het overlapt. Je kunt dat zelf naspelen, en dat maakt het een goed criterium.

```text
Lees docs/eisen.md. De eisen die er staan, zijn van Gatenkaas en gebruik je als voorbeeld voor de vorm.
Stel voor mijn probleem hooguit vijf eisen voor, elk met een reden en een acceptatiecriterium.
Vraag het me als je iets niet weet, en vul het niet zelf in.
Schrijf ook op wat de app bewust niet doet. Vervang de eisen van Gatenkaas pas als ik akkoord ben.
```

Je kunt door als je bij elke eis weet wat je in de app moet aanklikken om hem te controleren. Kun je dat niet zeggen, dan is de eis nog te vaag.

## Stap 3: spreek af wat de woorden betekenen

Jij en de agent gebruiken dezelfde woorden, en bedoelen daar soms iets anders mee. Bij Gatenkaas is een dienst werk op een vaste dag en tijd. Een inroostering is de afspraak dat één vrijwilliger op één dienst staat. Haal je iemand van een dienst af, dan verdwijnt alleen de inroostering en blijft de vrijwilliger bestaan.

Lastige gevallen laten zien of je afspraken kloppen. In [domeinmodel.md](domeinmodel.md) staat iemand die op zaterdag 18 wordt en vrijdag en zaterdag achter de bar wil. Daardoor is afgesproken dat de leeftijd op de dag van de dienst telt.

```text
Lees docs/eisen.md en docs/domeinmodel.md. Maak een nieuw domeinmodel voor mijn app, in dezelfde vorm.
Bedenk vijf lastige situaties en vraag me bij elke situatie wat er moet gebeuren.
Vervang het domeinmodel van Gatenkaas als ik akkoord ben. Bouw nog niets.
```

Je kunt door als elk woord één betekenis heeft en je bij elke lastige situatie weet wat de app moet doen.

## Stap 4: vergelijk een paar ontwerpen

Op papier klinkt een ontwerp al snel goed. Vraag daarom om schermen die je kunt openen, en om meer dan één.

In een van de ontwerpen voor Gatenkaas was elke dienst een stuk kaas, en elke vrije plek een gat. Dat kostte te veel ruimte, dus de kaas ging er weer uit. In [ontwerp.md](ontwerp.md) staan alle vijf de rondes, met wat er steeds niet klopte.

```text
Lees docs/eisen.md. Maak drie ontwerpen voor het belangrijkste scherm die echt van elkaar verschillen.
Zet elk ontwerp in een los html-bestand in docs/ontwerpen, met verzonnen gegevens.
Verander nog niets aan de app. Zeg per ontwerp waar het goed in is en wat er lastig aan is.
```

Je kunt door als je een ontwerp hebt gekozen en kunt uitleggen waarom de andere twee afvallen.

## Stap 5: bouw één eis tegelijk

Vraag je alles in één keer, dan zie je niet meer welke wijziging iets stuk maakte. Bouw dus één eis, probeer die uit en leg hem vast met een commit. Begin voor de volgende eis een nieuwe sessie.

De eerste keer bouwt de agent Gatenkaas om naar jouw app, en dat is de grootste stap.

```text
Bouw deze app om naar docs/eisen.md en docs/domeinmodel.md, met het ontwerp dat ik heb gekozen.
Begin met alleen de eerste eis. Zeg eerst wat je van Gatenkaas houdt en wat je weghaalt, en wacht op mijn akkoord.
Schrijf minstens één test bij de eis, en laat README.md, plan.md en AGENTS.md over mijn app gaan.
```

De agent vraagt misschien of er oude tests weg mogen. Dat mag als een test over iets gaat dat niet meer in je eisen staat. Wil de agent een test weghalen omdat die rood is, zeg dan nee en laat de agent de code verbeteren.

Daarna is dit genoeg voor elke volgende eis:

```text
Bouw eis [nummer] uit docs/eisen.md, met minstens één test. Verander niets wat niet bij deze eis hoort.
```

Je kunt door als je het acceptatiecriterium zelf hebt nagespeeld en het klopt. Gaat er iets stuk, dan [zet je het terug](installeren.md#als-het-misgaat).

## Stap 6: probeer het stuk te krijgen

Groene tests zeggen alleen iets over wat er getest is. In Gatenkaas mocht een volle dienst nooit iemand extra krijgen, en de test daarvoor was groen. De test zette mensen één voor één op de dienst. Toen er bij een proef zes tegelijk op één plek werden gezet, stonden ze er alle zes op. Dat is inmiddels opgelost.

Doe zelf ook dingen die een gewone gebruiker per ongeluk doet. Laat velden leeg, klik twee keer en vul een onmogelijke datum in. Laat daarna een nieuwe sessie meekijken. Die kent het gesprek van het bouwen niet, en moet het dus doen met je eisen en de app.

```text
Loop docs/eisen.md langs en probeer bij elke eis de app iets te laten doen wat niet mag.
Zeg per eis wat je hebt geprobeerd, wat er gebeurde en wat je niet kon controleren.
Gebruik een losse testdatabase en verander niets aan de code.
```

Laat tot slot iemand anders een opdracht doen in je app, en help niet mee. Waar die persoon vastloopt, begin je weer bij stap 2.

## Als je app verder gaat dan jezelf

Voor jezelf en een paar bekenden is dit genoeg. Wil je de app online zetten, of komen er accounts, betalingen of gegevens van klanten in, lees dan eerst [wanneer ik dit niet zou doen](../README.md#wanneer-ik-dit-niet-zou-doen).
