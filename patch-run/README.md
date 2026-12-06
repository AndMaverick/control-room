# Patch//Run

**One bug. One minute. One more run.**

A tiny code arena for builders and their agents. Pick a broken JavaScript helper, fix it under a 90-second clock, and get immediate checks, points, a streak, and a score that stays in your browser.

## Play

Open the live arena: https://andmaverick.github.io/control-room/patch-run/

Or open `index.html` locally. It has no build step, backend, account, or API key.

## Race your agent

1. Pick the same room you want to play.
2. Press **Copy agent brief** and give it to your coding agent.
3. Start the clock, run your own patch, and paste the agent's function into the editor.
4. Compare who cleared the room faster.

The first version has eight hand-built rooms across strings, arrays, objects, parsing, and retries. Scores and streaks are stored in local browser storage. The checks are visible in the source; this is a game loop, not a security-grade benchmark.

## Why this exists

Coding agents can write code. Builders still need a fast, satisfying way to test their instincts, sharpen their prompts, and compare what the agent did with what they would ship. Patch//Run makes one small behavior a playable contest.

## Local development

The app is a self-contained static page. Edit `index.html` and refresh. No dependencies.

## License

MIT. See the repository license.
