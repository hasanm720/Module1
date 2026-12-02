# Record of AI assistance (lab-10 C6: "a record of meaningful AI assistance")

**Tool:** Claude (Anthropic), used through Claude Code in this repository by Kyle Chen, Nov 2–Dec 2, 2026.

| Area | What the AI did | What the team did |
|---|---|---|
| Firmware | Wrote and revised the Module 8 Arduino sketch (P/PI/PWM modes, schedule, HOLD/NEXT, safety limits) and its desktop simulation test | Chose the requirements and gains; approved every upload; ran the bench |
| GUI and acquisition | Wrote the Python GUI (live plot, logging, heartbeat), launched and monitored runs, diagnosed the heartbeat timeouts and added logging | Operated the apparatus, pressed Start/Next/Stop, decided when to stop runs |
| Analysis code | Wrote the fitting, settling, spatial-fit, Monte Carlo, characteristic-length, simulation-port and check scripts (`code/module8/`, `python/analysis/`) | Chose methods and tolerances (settling rule, criteria, which intervals to use); checked outputs against the live data |
| Numerical model | Ported the course six-sensor simulator's coupled TEC + rod model to Python from its page source | Ran the browser simulator for comparison (S18.3/S18.4 CSVs and screenshots) |
| Writing | Drafted step notes, tables, the A5 report and the F1 write-up from our data | Reviewed, corrected and are responsible for the interpretation; spoken explanations are our own |
| F1 slides and talk | Generated the first slide draft and slide-sized figures, the speaker notes, the parameter sheet and the dinosaur story tracker; explained the physics and analysis steps in answer to our questions while we prepared the oral | Chose the story and design, edited the deck in PowerPoint (e.g. removed the separate k slide and the next-steps list), gave the presentation in our own words |
| Reproducibility | Wrote the README with the reproduction steps (`python/analysis/README.md`) | Checked that it matches how we run the analysis |

Decisions taken by the team, not the AI, are recorded in the step files (e.g. the settling-rule changes on Nov 30, the operator-chosen 400 s interval). Commit history (`git log`) shows every change.
