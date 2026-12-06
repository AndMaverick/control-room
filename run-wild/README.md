# Run//Wild

**Design a tiny agent. Set it loose in a changing world. Keep what survives and run it again.**

Run//Wild is a browser-native creature strategy game for people who like designing systems and seeing what happens when they stop steering every move.

## Play

https://andmaverick.github.io/control-room/run-wild/

## The loop

1. Pick an instinct and tune curiosity, caution, and appetite.
2. Release your specimen among food, shifting hazards, and rival species.
3. Watch it forage, reproduce, and mutate.
4. Keep a winner or tweak one trait.
5. Get a new world seed and run it again.

## Bring your agent

Choose **Ask your agent** to copy a prompt with the genome schema. Ask Codex, Claude, or another coding agent to design a creature, then paste its JSON into **Import genome**.

The simulation runs in the browser. No model API, account, backend, or hidden usage meter. Run counts stay in local storage.

## Genome format

```json
{
  "name": "Lantern Moth",
  "instinct": "scout",
  "curiosity": 0.84,
  "caution": 0.62,
  "appetite": 0.48
}
```

Valid instincts: `forager`, `scout`, `guardian`. Trait values are numbers from 0 to 1.

## Run locally

Open `index.html` in a modern browser or use any static web server.

## License

MIT. See the repository license.
