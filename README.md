# News Front Page 3 December — THE DAILY GLOBE

A one-page newspaper front page for Thursday 3 December 2026, rendered as a
deterministic 1024x1024 PNG. Built for the make.fun news-image-20261203
bounty.

## How it works

Run `python3 main.py`. It writes `entry.png` in the same directory.

Everything is drawn in code with Pillow (stdlib + PIL only, no external
assets, no network):

- A hand-made 5x7 bitmap font (A–Z, 0–9 and punctuation), rendered at
  several scales for the masthead, headlines and body text.
- A small word-wrap helper that lays out each story inside its column.
- The lead photo — a tanker burning in the Strait of Hormuz, with smoke,
  sun, waves and sea mines — is drawn from plain shapes.

The output is fully deterministic: running the script twice produces a
byte-identical PNG.

## What's on the page

- **Lead:** Tanker hits a mine off Hormuz; Brent crude jumps to $92.11.
- **Ukraine:** Strikes kill 25 across Ukraine; Kyiv shopping centre hit,
  German embassy damaged, Berlin summons Moscow's envoy.
- **Israel:** Eisenkot bid back on track.
- **Washington:** Senate passes Epstein Files Act.
- **Nepal:** Flood toll nearly doubles to 5,366.
- **Tech:** NVIDIA chief faces Senate.
- **Riyadh:** Missile debris hits Riyadh tower.
- **Also today:** Migrant boat sinks off Mauritania, Nobel chair ousted,
  Canada export system offline, Bad Bunny tops Spotify Wrapped.
- **Markets:** Brent $92.11 — WTI $86.60 — Bitcoin 2-year low.

## License

MIT — see LICENSE.
