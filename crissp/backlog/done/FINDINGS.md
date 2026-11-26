# Findings — fixed

Fixed and accepted, newest first.

| # | Seen | Observation | Fixed |
|---|---|---|---|
| F-14 | crissp check-all via de MCP-server (2026-11-25) | De stap frontend faalt in 0 s met "npm: command not found": de crissp-server draait met een PATH zonder nvm (alleen ~/.local/bin, /usr/bin, …), en ~/.bashrc stopt vóór de nvm-regels bij een niet-interactieve shell. Node 24 staat wel in ~/.nvm. | fixed (0.1.0, 81c216e) — node/npm/npx als symlinks in ~/.local/bin (buiten de repo); groene check-all met frontend op 81c216e |
| F-13 | crissp/check-all.sh, coverage gate (2026-11-25) | De dekkingspoort was rood met 482 meldingen '# pragma: no cover without a reason', allemaal in app/backend/.venv/ (uvicorn e.d.). Het sjabloon van suites.json zet sources op "app/backend", terwijl setup.venvs de venv in app/backend/.venv maakt; de poort doorzoekt dan de geïnstalleerde pakketten. Onze eigen code was voor 100% gedekt. Opgelost door sources op app/backend/app te zetten en */.venv/* uit te sluiten. | fixed (0.1.0, 870a4cf) — sources op app/backend/app, */.venv/* uitgesloten; poort groen sindsdien |
| F-11 | crissp setup_plan (setup.venvs), E1-F1-01 (2026-11-25) | De backend is Python 3.13 (D-09, het image is python:3.13-slim), maar crissp/testsuite/setup.sh maakt een ontbrekende venv met de Python die het zelf draait, tenzij CRISSP_PYTHON gezet is; deze machine heeft systeem-Python 3.12. Op een schone clone draaien de tests dan op 3.12, niet op 3.13. De huidige app/backend/.venv is met uv op 3.13 gemaakt. | fixed (0.1.0, 81c216e) — D-10: backend op Python 3.15; venv 3.15.2, groene check-all op 81c216e |
