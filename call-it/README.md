# CALL IT

**Every game. Your call.**

A live second-screen sports companion built around a simple repeat loop: follow a team, call a winner, track the result, and share your record.

## Live

https://andmaverick.github.io/control-room/call-it/

## What it does

- Pulls live and upcoming scoreboards across the NFL, NBA, NHL, MLB, WNBA, NCAA basketball and football, Premier League and LaLiga.
- Shows current scores, game status and latest league headlines.
- Displays spreads, totals, and moneylines when the data feed supplies them.
- Converts displayed two-way moneylines into a vig-removed market-implied chance. This is a calculation from the listed prices, not an independent prediction.
- Lets you follow teams and make free winner picks. Picks stay in local browser storage and settle after the feed marks the game final.
- Shows live player leaders from box scores. The first version does not invent sportsbook player-prop prices when none are in the feed.
- Refreshes data every 60 seconds; the refresh button requests it immediately.

## Fan loop

1. Follow the teams you care about.
2. Scan the games, market context and news in one place.
3. Make a call before the final score.
4. Come back for the result and see your accuracy, points and streak.
5. Challenge a friend with a share link. They lock their side and you can compare receipts after the final score.

## Six-month attention window

This build targets the December 2026 through June 2027 cycle: Australian Open, Super Bowl LXI, March Madness, MLB Opening Day, spring NBA/NHL playoffs, the 2027 Formula 1 season and the FIFA Women's World Cup in Brazil. This is a product-planning projection from confirmed event dates and observed second-screen behavior, not a forecast that any one sport's audience will grow.

## Data and limits

The browser reads ESPN's public JSON feeds for scores, game details and news. The feed is not an official developer API and may change or rate-limit requests. Odds may be unavailable for a league or matchup, and sportsbook markets vary by location and time. No bet is placed. The page does not represent its market-implied probabilities as a promise of outcome.

Player leaders are live box-score stats, not bookmaker props. The app only presents a prop price if the data feed actually returns one; the present version does not fabricate player lines, odds, or probabilities.

No account or backend is required. Team follows and pick history are stored locally in the browser. This keeps the prototype simple; a shared friend leaderboard requires a persistent service and is the next product milestone.

## Run locally

Open `index.html` through a static web server. The page uses browser `fetch()` to load the public sports feeds.

## Rights and attribution

This project is independent and is not affiliated with ESPN, the leagues, teams or sportsbooks. Logos and data are served by ESPN endpoints; their availability and reuse are governed by the respective rights holders and feed terms.