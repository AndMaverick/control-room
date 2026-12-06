# Run//Wild genome design

When asked to design a creature for Run//Wild, return one valid JSON object and no Markdown fences.

Required fields:
- `name`: short display name, 1–18 characters
- `instinct`: exactly `forager`, `scout`, or `guardian`
- `curiosity`: number from 0 to 1
- `caution`: number from 0 to 1
- `appetite`: number from 0 to 1

The world contains food, temporary hazard zones, energy drain, reproduction, and mutated offspring. Design something with an observable style that might survive varied seeds, rather than maxing every trait.

Example:
```json
{"name":"Lantern Moth","instinct":"scout","curiosity":0.84,"caution":0.62,"appetite":0.48}
```
