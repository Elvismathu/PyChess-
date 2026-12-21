# PyChess Studio v4 — development phase

Shared browser chess application with an Electron desktop shell and Capacitor Android configuration. The original Pygame project remains in `legacy/`.

## Run locally

Requires Node.js 20 or later.

```sh
npm install
npm test
npm start
```

Open http://localhost:3000. For desktop: `npm run desktop`. For Android, install Android Studio, SDK and a compatible JDK, then `npm run android:init` once and `npm run android:sync`; open `android/` in Android Studio and build the APK. No APK or installer is included.

## Online rooms

Deploy the Node web service on Render, using the included `render.yaml`, or set build command `npm install --omit=dev` and start command `npm start`. Open the **same deployed URL** on two devices. Select Online rooms, create a room, and share its eight-character code with the other player. The creator is White. The server validates moves and turns; the clients poll for updates. A tab refresh can reconnect using its session token. Leaving a room does not resign; use Resign online to end a game. Do not share the private session token.

Rooms are held in memory, expire after six hours of inactivity, and are lost on server restart or redeploy. Use one server instance; this version does not support multiple instances or durable games. The local desktop and Android builds use their own local web origin, so online rooms there do not connect to the hosted service; use the hosted website for cross-device online play. The Android bundled app supports offline local play, but its room API needs a server integration before native online play is available.

## Academy, analysis and profiles

- Academy offers two curated mate-in-one exercises and stores the solved count locally.
- Analyze position runs the existing engine in a worker and suggests a move. It is disabled during online games. This is not Stockfish.
- Profile is a device-local display name and puzzle count, not a cloud account. No rating system, leaderboard, achievements service, public matchmaking or synchronized history is implemented.
- Themes, sound, board coordinates, reduced motion, legal moves and local AI remain available.

## Tests and limitations

`npm test` covers chess rules and room API creation, joining, legal moves, turn enforcement, reconnect and resignation. Browser, Android and Electron visual/runtime testing and production load testing remain necessary. Room codes are invitations, not accounts. Online rooms are a prototype, not a rated or anti-cheat service. Before public launch add persistent storage, authentication, rate limits, abuse controls, monitoring, reconnect/timeout policies and load testing. Analysis is a simple built-in engine, not a tournament-strength engine. Visual effects are lightweight CSS transitions, not a full animation system.
