# 01 — The map

Status: approved, 2026-12-10 · Step 2 of the seven steps · Product rules live in the brief (`docs/product/brief.md`), not here.

One page: the main parts of Keylevels, how they talk, and the shared words.

## The parts

```mermaid
flowchart LR
  P[Player screen<br>React + SVG chart] -->|asks, never decides| API
  A[Admin screen<br>React] --> API
  API[Server<br>Go + Chi] --> DB[(Database<br>PostgreSQL 18)]
  API -->|queues a job| DB
  W[Screenshot reader<br>Python worker] -->|claims job, returns candles| DB
  W --> F[/Private screenshot files/]
  API --> F
```

| Part | Its one job | It never |
|---|---|---|
| Player screen | Draw the chart, take the player's clicks, show what the server says | Holds future candles, the asset's name, or the true balance |
| Admin screen | Upload screenshots, review and correct the reading, publish | Publishes without the server's checks |
| Server | The single source of truth: sessions, trades, money, what is revealed, who is paid | Trusts a number sent by a screen |
| Database | Stores everything, and holds the job queue | Is reached by anything except the server and the worker |
| Screenshot reader | Turns screenshots into candles; joins several into one series | Talks to the internet or to a screen |
| Private files | Keep the original screenshots for audit | Are served to players |

## How they talk

- A screen sends a command ("buy 20%", "advance 5"). The server checks it, applies it, and answers with the new state. The screen shows that answer; it never guesses ahead.
- The server sends a player only the candles revealed so far, with prices normalised and no real dates. The name, the rest of the chart and the real dates are sent only after the chart is finished.
- The admin's upload becomes a job in the database. The reader picks it up, works, and writes back candles with a confidence for each. The server checks them before anything is stored as a series.
- A published challenge never changes. A correction makes a new version; finished plays keep pointing at the version they used.

## The shared words

| Word | Meaning |
|---|---|
| Asset | One real security (for example SPY). Its name and ticker are private until a chart ends. |
| Segment | One uploaded screenshot of an asset, with its calibration. |
| Series | The joined, checked weekly candles of one asset. Versioned. |
| Candle | One week: open, high, low, close, volume, and the 88-week average if known. Identified by its index in the series, not its date. |
| Challenge | A published stretch of a series: initial history, playable start and end, sector. Versioned and unchangeable. |
| Session | One player playing one challenge once: cursor (last revealed candle), cash, units, status. |
| Trade | One buy or sell inside a session, at the cursor candle. Always pretend money. |
| Drawing | A line or a box in a session: its pane and its end points as (candle index, value). Never screen pixels. |
| Event | A dated market episode with a title. A challenge event is that event pinned to a candle index. |
| Result | The frozen outcome of a finished session: equity, the three comparisons, the three ticks. |
| Record | A player's running count of ticks across all their results. Levels are read from it. |
| Chain | For paid players: the run of sessions where each one's final equity is the next one's starting capital. |

## Where a feature lives

| Brief step | Player screen | Server | Reader |
|---|---|---|---|
| J1–J2 log in, pick | Forms | Accounts, serving the next challenge | |
| J3–J5 read, draw, move | All of it (chart, drawings, zoom) | Saves drawings | |
| J6–J8 trade, advance, finish | Buttons | All of it (money, cursor, events) | |
| J9–J10 results, levels | Display | Result, record, chain | |
| A1–A6 upload to stitch | Review and correction | Checks, storage, jobs | All of it |
| A7–A8 events, publish | Forms and preview | All of it | |
