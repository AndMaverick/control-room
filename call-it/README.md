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
- Shows live player leaders from ESPN box scores.
- Loads real bookmaker player-prop lines for NBA, NFL, NHL, MLB and WNBA through The Odds API when a visitor supplies their own key. Supports selected scoring, passing, rebounding, shooting and other markets; availability varies by game, book and market.
- Converts American prop prices into implied chances. When both sides of a line are available from the same book, the displayed chance removes that book's margin; otherwise it shows the raw implied chance.
- Adds a crew ladder built from shareable scorecards. Opening a friend's link imports their snapshot on that device; sharing again refreshes it.
- Refreshes data every 60 seconds; the refresh button requests it immediately.

## Fan loop

1. Follow the teams you care about.
2. Scan the games, market context and news in one place.
3. Make a call before the final score.
4. Come back for the result and see your accuracy, points and streak.
5. Challenge a friend on a game or share a season scorecard. Scorecards import into a local crew ladder and update when the owner shares a newer one.

## Six-month attention window

This build targets the December 2026 through June 2027 cycle: Australian Open, Super Bowl LXI, March Madness, MLB Opening Day, spring NBA/NHL playoffs, the 2027 Formula 1 season and the FIFA Women's World Cup in Brazil. This is a product-planning projection from confirmed event dates and observed second-screen behavior, not a forecast that any one sport's audience will grow.

## Data and limits

The browser reads ESPN's public JSON feeds for scores, game details and news. The feed is not an official developer API and may change or rate-limit requests. Odds may be unavailable for a league or matchup, and sportsbook markets vary by location and time. No bet is placed. The page does not represent its market-implied probabilities as a promise of outcome.

Player leaders are box-score stats. The player-prop desk calls The Odds API's event-odds endpoint for one selected game and market. Each visitor supplies their own API key; it is held in the current tab's session storage and is not embedded in the public source. The provider currently lists a free Starter plan with 500 credits per month. Prop coverage is strongest for selected US leagues and bookmakers, and a market can be absent for a particular game or date. Credits are consumed by provider requests, so check the provider's live quota and terms before frequent use.

No account or backend is required. Team follows, picks and imported crew scorecards are stored locally. Crew rows are snapshots shared by users, not a live synchronized leaderboard; the page labels that distinction.

## Run locally

Open `index.html` through a static web server. The page uses browser `fetch()` to load the public sports feeds.

## Rights and attribution

This project is independent and is not affiliated with ESPN, The Odds API, the leagues, teams or sportsbooks. Feeds and odds availability, display and reuse follow the respective providers' terms. No bets are placed.