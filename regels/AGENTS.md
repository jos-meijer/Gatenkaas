# Regels

Hier staan de diensten en de regels voor het indelen, zonder database en zonder FastAPI.

- Elke regel geeft een `Beoordeling`: een uitkomst en een reden in gewone taal. Wil je weten of iemand kan, gebruik dan `.kan` en vergelijk geen teksten.
- Kan de planner een ontbrekend gegeven aanvullen, dan hoort dat bij `aan_te_vullen` in `indeling`. De knop Aanvullen verschijnt dan vanzelf.
- Schrijf voor elke nieuwe regel een test in `tests/test_indeling.py`.
- Een nieuwe dienst zet je in `diensten.py`. Het id komt uit de naam, dus een dienst hernoemen haalt iedereen van die dienst af. Een nieuwe voorwaarde komt in `beoordeel_voorwaarden` in `indeling.py`, op de goede plek in de volgorde, met een zin op dezelfde plek in `REGELS`.
- Wil een pagina of route iets weten over het rooster, zoals wie er staat of hoeveel plekken er vrij zijn, dan is dat een functie van `Rooster` in `indeling.py`. Reken het niet uit in `main.py` of een template. De test komt in `tests/test_rooster.py`, zonder database.
