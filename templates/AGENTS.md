# Templates

Elke pagina begint met `{% extends "layout.html" %}` en gebruikt Bootstrap 5. Lees `docs/ontwerp.md` voordat je iets aan het uiterlijk verandert.

- Een pagina begint met een `h1`. Een lijst bouw je met `vak`, `vak-kop` en `vak-rij`, zoals op `dienst.html`. Meer lijsten naast elkaar zet je in `kolommen`. Lopende tekst staat in `smal`.
- Zet geen `<script>` in een pagina. Een nieuw script importeer je in `static/js/app.js`.
- Een pagina toont de data die `main.py` meegeeft. Nieuwe gegevens gaan via JavaScript naar de API, met een formulier zoals bij Nieuwe vrijwilliger.
- Wat na inroosteren moet meeveranderen, krijgt `data-ververs` met een eigen naam. Wat ook vanaf het rooster opent, staat in `data-vensterinhoud`. Een link met `data-venster` opent een dienst of een vrijwilliger in het midden. De pagina heeft daarvoor `venster.html` nodig.
- Iets wijzigen gebeurt in een venster in het midden, met `modal-dialog-centered`. Het past op een laptopscherm zonder scrollen.
- Formuliervelden, knoppen en zinnen die op meer pagina's staan, zijn macro's in `velden.html`.
- Iets doen gaat met een knop. Een naam in een lijst opent de hele rij, met `rij-link`. Gebruik geen blauwe onderstreepte links in lijsten.
- Houd het rooster rustig. Zet er alleen iets bij als de planner er iets mee kan doen, en laat het passen op een laptopscherm zonder scrollen.
- Laad een bestand uit `static/` met `statisch('js/teams.js')`. Dan haalt de browser het na een wijziging opnieuw op.
- Geef alleen kleur aan wat aandacht vraagt, met `vraagt-aandacht`, en zet er altijd tekst bij.
- Schrijf alle teksten in het Nederlands, in gewone taal voor een planner.
