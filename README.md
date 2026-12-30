# Tournament schedules for the Commands & Colors Ultimate Edition modules

The Vassal modules (Napoleonics, Ancients, Medieval, Samurai Battles) show these schedules in the battle browser
under Group by › 🏆 Tournament: each round's battle with the tournament's settings, and each player's own game,
opponent and side. Modules fetch the approved schedules from here at most once a day, so a new or updated
tournament reaches players without a module update.

## What is here
- `<game>/index.json`: `{"files": [...]}`, the approved schedules for that game (`CCN`, `CCA`, `CCM`, `CCSB`).
- `<game>/<ID>.tournament.json`: one tournament: organiser, links to its pages, the settings it requires, players
  (their names as on the tournament's own forum or Discord), rounds with battles, due dates and pairings, and the
  results the organiser has published. The format is `ccue-tournament/1`, described in cc-ue-core
  `docs/tournaments.md`.
- `tools/check.py`: the format checks, run on every pull request.

Everything here is public. Put in a schedule only what the tournament already shows publicly.

## Adding or changing a tournament
Tournament directors send a pull request with the schedule file and its line in `index.json`. The checks run by
themselves; the maintainer approves new tournaments. Players sign up and prove their name inside the module (a code
posted in the tournament's sign-up thread), never here.

Schedules are data only. The modules' code is in the separate cc-ue-core and game repositories.
