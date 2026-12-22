# Tests

Elke test controleert één ding, en de naam zegt wat.

- Geef een test een Nederlandse naam, zoals `test_zeventienjarige_kan_geen_bardienst_draaien`.
- Tests voor de API gebruiken de fixture `client` uit `conftest.py`, met een eigen testdatabase. Deze tests raken de echte database nooit.
- `test_browser.py` klikt met Playwright in een echte browser, voor wat alleen in JavaScript gebeurt. Gebruik daar `pagina` om te klikken, `client` om gegevens klaar te zetten en `expect` om te controleren, want dat wacht tot het scherm klaar is.
- Worden de browsertests overgeslagen en heb je iets in `static/js/` of `templates/` veranderd, vraag dan of je de testbrowser mag installeren met `uv run playwright install --only-shell chromium`. Op GitHub draaien ze altijd.
- Pas een bestaande test nooit aan om hem groen te krijgen. Vraag het eerst.
