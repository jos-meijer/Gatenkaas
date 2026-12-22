# Static

`js/` bevat JavaScript zonder framework en zonder build-stap. Het gebruikt Bootstrap en Turbo uit `layout.html`, en canvas-confetti voor als alles vol is.

- Importeer met een gewoon pad, zoals `./utils.js`. De `importmap` in `layout.html` zorgt dat de browser nooit oude en nieuwe bestanden mengt.
- Turbo wisselt alleen de inhoud van de pagina, en een script draait dus maar één keer. Code voor een pagina staat in `start()`, en die roept `js/app.js` aan na elke wissel. Zet een luisteraar op `document` buiten `start()`, anders komt hij er elke keer bij.
- Ga naar een andere pagina met `Turbo.visit(...)`, en niet met `window.location`.
- Bewegingen staan in `js/animatie.js`, en staan uit voor wie dat in het systeem heeft ingesteld.
- JavaScript is er voor formulieren, modals, het thema en het inroosteren. Roep alleen de eigen API onder `/api` aan.
- Wie er kan en waarom niet, bepaalt de API. Zet die regels nooit in JavaScript, en vergelijk geen schermteksten zoals "Kan ingedeeld worden". Gebruik `kan` uit het antwoord van de API.
- Gebruik `ververs` uit `js/inroosteren.js` na een wijziging. Bouw geen opmaak na in JavaScript.
- Verander je wat er gebeurt bij klikken of slepen, kijk dan of `tests/test_browser.py` echt draait en niet wordt overgeslagen.
- Alles wat met slepen kan, kan ook met klikken en met het toetsenbord.
- Verstuur een formulier met `verstuurFormulier` uit `js/utils.js`. Fouten van de API komen dan vanzelf bij het juiste veld.
- Zet tekst op de pagina met `textContent`, nooit met `innerHTML`.
- Eigen opmaak staat in `css/main.css`. Gebruik de kleuren die daar bovenaan staan, zoals `var(--actie)`, en geen losse kleurcodes. Waar elke kleur voor is, staat in `docs/ontwerp.md`.
