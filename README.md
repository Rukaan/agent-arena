# Pokegent Arena

A local dashboard that shows your Claude Code background agents and Devin CLI jobs as Pokémon battle cards.

- Send out an agent with a Poké Ball, watch it battle, talk to it, return or run it.
- Auto-Battle runs follow-up rounds by itself and stops when the goal is met or an agent needs you.
- The Pokédex explains which model is which Pokémon.

## Run

```bash
node server.js
```

Then open http://127.0.0.1:4747. It listens on localhost only and every API call needs a token that is new at each start.

Needs Node 18+ and the `claude` CLI (and optionally `devin`). Pokémon art is loaded from PokéAPI. Pokémon is a trademark of Nintendo; this is a fan project with no affiliation.
