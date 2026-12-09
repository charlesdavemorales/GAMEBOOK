# GameBook — Grand Library Edition

18 playable games, an offline-friendly wooden bookshelf, animated book opening and closing, and a main-lobby / game-lobby architecture.

## Run locally (Windows)

Requires Python 3.10 or newer. Extract the entire GameBook folder. Stop any previous GameBook server, then double-click START_GAME.bat or run `python server.py` in Command Prompt. Open http://localhost:8765 on the host computer. On other devices connected to the same Wi-Fi or hotspot, use the LAN address printed by the server. Permit Python on private networks in Windows Firewall if prompted. No external fonts, packages, accounts or internet are needed for LAN gameplay.

## Main lobbies and game lobbies

Create a public or private main lobby with a default capacity of 50 (smaller capacities are optional). Share its six-character code. The main lobby shows the total connected users and an expandable member list. Each of the 18 books now represents an independent game lobby inside that main lobby. Open a book and select Join game lobby. Each game has its original player limit (2 to 8), its own first-player host, independent match, and score state. Different groups can play different titles at the same time inside the same main lobby. One waiting room/match per title per main lobby; multiple main lobbies remain supported. There is no longer a single main-lobby election; book counts show how many players have joined that game's lobby. Leaving a game frees that seat without leaving the main lobby. Leaving the main lobby or timing out after 45 seconds removes both memberships. If someone leaves during a game, the remaining participants in that game return to its waiting room; other games are unaffected. First remaining player becomes host.

Return to lobby (host) ends the current match for that game and returns all its players to the game lobby. Return to shelf (any player) leaves the game and allows a different book to be selected. Both transitions play the reverse book animation; Return book to shelf from the preview uses the exact same closing scene, keyframes and duration as Return to shelf from a game lobby or match. Reduced-motion preferences are supported.

## Updated games

* Billiards: original eight-ball-pool-inspired 2D table, 15 numbered balls, solids/stripes, cue guide, power slider, frame-by-frame shot playback, first-contact fouls, scratches, ball in hand, legal/illegal eight-ball wins/losses. Open table after break. Legal eight on break is spotted. Simplified house rules: no called-pocket selection, cue spin, official break cushion-count requirement or tournament rules. Not a copy of the commercial app.
* Maze Runner: 39 by 39 randomized maze, 24 additional loop connections, most distant reachable odd-cell goal, simultaneous WASD/arrows and mobile joystick. New layout per match.
* Chain Reaction: 8x8 (2), 9x9 (3–4), 10x10 (5–6), 12x12 (7–8). Animated orb reactions and captures retained.
* PANTS: always 26 shuffled letters; no round setting and no host answer rejection. Automatic scoring checks initial letter, blank answers and normalized duplicates, not semantic category validity. Host advances after review.
* Stickman Fight: visible live health bars and numeric HP for both players; existing simultaneous controls retained.

The other 13 games and the prior bookshelf theme remain. Counter Strike is not included.

## Online deployment

Use the included Dockerfile on a Python-capable public host, with a single server process. A public URL is not provided; deployment is required for internet play. Public/private main lobbies are server-scoped. In-memory lobbies disappear on server restart. A 200-main-lobby configured limit is not a load-tested guarantee. The 50-member capacity was tested through HTTP, not with 50 physical devices or concurrent network stress.

## Tests

Run `python test_gamebook.py`, `python test_lobbies.py`, `python test_upgrade.py`, and `python test_rules.py`. These cover all 18 engines, isolated game lobbies, 50-member capacity, host transfers, game privacy, selected game rules and real-time mechanics. JavaScript syntax checks also passed. Browser navigation was blocked by the test environment, so visual animations, phone layout and live touch gameplay remain to be verified on actual devices.

## Deploy to Render

Upload the contents of this GameBook folder (not just web/ or the ZIP) to a GitHub repository. On Render, create a Blueprint from that repository using render.yaml, or create a Web Service with Docker runtime, Free instance, root directory blank, Dockerfile ./Dockerfile, PORT=10000 and health check /. Use one instance only because match state is in memory. Render supplies a public HTTPS URL. Free instances may sleep or restart, losing live matches; do not treat the configured lobby limit as a load-tested capacity. Local START_GAME.bat remains unchanged.


## Eight-ball pool physics and rules update

- Two-dimensional equal-mass contact physics at 480 Hz, 30 Hz timestamped snapshots with interpolated browser motion, cushion restitution and rolling friction. The simulation is not calibrated against a real pool table; spin, jump shots, and detailed pocket jaw geometry are not modeled.
- The cue ball returns to a legal free spot after a scratch. The incoming player can move it repeatedly by dragging the white ball or tapping a position in placement mode. Select **Done placing · Aim shot** to aim; the player retains ball-in-hand until shooting. On the break, positioning is restricted behind the head string.
- Solids and stripes are assigned by the first legally potted group after the break. A legal break pockets an object ball or drives at least four object balls to cushions. An illegal non-scratch break gives the opponent a fresh rack. The eight on the break is respotted. Fouls give the incoming player ball-in-hand anywhere.
- After clearing their group, the shooter must select one of the six pockets for the black eight. Early eight, wrong pocket, or eight on a foul loses. Normal shots do not require a called pocket. These are fixed app-style house rules rather than every WPA tournament option or every commercial app mode.
- Offline LAN and Render/Docker deployment use the same files. Run `python test_pool.py` for targeted physics and rules tests; existing test suites are retained.

### Pool aiming assistant
The white dashed line shows the cue ball's direct approach and the ghost circle shows the predicted contact point. A gold arrow shows the struck ball's initial direction; the blue dashed segment shows the cue ball's predicted deflection. Lines end at the next ball, pocket, or rail (the cue deflection is intentionally shortened). These are geometric estimates, not a power-dependent prediction of the entire shot. Red lines and a red target ring warn of illegal first contact under the existing rules. Gold rings identify your remaining solids or stripes; the eight is marked only after clearing your group. During the open table no ownership is assigned. Warnings do not prevent a player from shooting a foul. The guides are local, disappear during shots and are available on both LAN and hosted play. Run `node test_pool_aim.mjs` for geometry tests; Node is not required to play.

### Pool playback and cue-tip upgrade
- The initial shot frame is drawn immediately. Negative elapsed animation timestamps clamp to frame zero; a ball disappears only when the authoritative frame no longer contains it. The final authoritative state restores a scratched cue ball as before.
- Choose a strike point on the large white cue ball using touch, mouse, or arrows (Home resets). Above center adds follow, below adds draw, left/right adds cushion english. A server-validated circular limit avoids extreme off-center strikes. Spin resets to center each shot. Spin is an approximate model, not a calibrated physical table; the straight cue-deflection guide is hidden for off-center strikes.
- Regression checks: `python test_pool_spin.py`, `python test_pool.py`, `node test_pool_playback.mjs`, `node test_pool_aim.mjs`.

## Mobile fullscreen and pool shot clock

- Tap **Fullscreen** on any active game screen. Native fullscreen is used when available; otherwise a viewport-filling focus mode hides the GameBook navigation (some iPhone browsers retain browser chrome). Tap **Exit fullscreen** to return. For pool, landscape gives the largest table and the controls are arranged beside it on short landscape screens.
- Each billiards player receives 120 seconds for each shot. The server owns the clock, including during cue positioning and spin selection. It pauses during shot playback and resets for the next shot, including when the same player legally continues. On timeout the opponent gets ball in hand; before the break, the opponent breaks from behind the head string. The timer warns in red in the final 15 seconds. Refreshing the page does not reset the clock.
- Cue-tip adjustments no longer suppress the aiming overlay. Follow/draw changes the approximate initial cue-ball direction; side spin primarily affects later cushion rebounds, not the initial straight segment. Guides are still hidden during shot playback, and a truly stationary post-impact cue ball has no outgoing path. The guide is not a complete spin or multi-collision simulation.
- Regression checks: `python test_pool_timer.py`, `node test_pool_aim.mjs`, `node test_pool_playback.mjs`, `python test_pool.py`, `python test_pool_spin.py`, `python test_gamebook.py`, `python test_lobbies.py`, `python test_rules.py`, and `python test_upgrade.py`. Mobile browser navigation was blocked in the test environment, so fullscreen and layout need real-device testing.
