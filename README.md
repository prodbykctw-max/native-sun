# Native Sun

A 3D flying game for phone and computer. A machine called the Overcast hung an iris in front of the sun. You are a hero whose skin drinks sunlight, and you break it open.

- `js/` the game. `city.js` streets and buildings, `sky.js` sky and iris, `hero.js` the hero, suit and cape, `foes.js` enemies and spires, `fx.js` effects, `audio.js` the live-played score, `post.js` film finish, `main.js` story and controls.
- `npm i && node build.mjs` writes the whole game to one file, `dist/index.html`. Copy it to `docs/index.html` to publish.
- `python3 tools/shot.py 1280x720 name:'js'` takes test pictures. `tools/bot.js` plays the whole story. `tools/controls.js` checks every control.

Story numbers live in `main.js`: `WAVES` (who shows up at each spire), light gain and spend in `play()`.

## Credits
People: Microsoft Rocketbox Avatar Library, MIT (`LICENSE-Rocketbox.txt`). Fonts: Caprasimo and Figtree, SIL Open Font License. three.js, MIT. Suit, cape, city, machines, effects and music are made in code for this game.

- `tools/flop.js` replays the sideways-flop bug and every other way to stop, strafe and turn. `app/` holds the phone app files (icon, manifest, offline copy).
