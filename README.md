# Native Sun

A 3D flying game for phone and computer. A machine called the Overcast hung an iris in front of the sun. You are a hero whose skin drinks sunlight, and you break it open.

- `js/` the game. `city.js` streets and buildings, `sky.js` sky and iris, `hero.js` the hero, suit and cape, `foes.js` enemies and spires, `fx.js` effects, `audio.js` the live-played score, `post.js` film finish, `main.js` story and controls.
- `npm i && node build.mjs` writes the whole game to one file, `dist/index.html`. Copy it to `docs/index.html` to publish.
- `python3 tools/shot.py 1280x720 name:'js'` takes test pictures. `tools/bot.js` plays the whole story. `tools/controls.js` checks every control.

Story numbers live in `main.js`: `WAVES` (who shows up at each spire), light gain and spend in `play()`.

## Credits
People: Microsoft Rocketbox Avatar Library, MIT (`LICENSE-Rocketbox.txt`). Fonts: Caprasimo and Figtree, SIL Open Font License. three.js, MIT. Suit, cape, city, machines, effects and music are made in code for this game.

- `tools/flop.js` replays the sideways-flop bug and every other way to stop, strafe and turn. `app/` holds the phone app files (icon, manifest, offline copy).

## Photoreal pass
The 12 techniques from the realistic-3d-look skill. `js/city.js` walls, rooms, street, river, caustics; `js/hero.js` skin, rim light; `js/post.js` contact shade, haze, glow, film colour; `mirror()` in `js/main.js` reflections. `tools/cams.sh` takes the same six pictures every time. `?no=maps,rooms,mirror,caustics,skin` turns one off to compare. `?q=low` and `?q=high` force the detail level.

Wall and street scans: Poly Haven, CC0 (factory_brick by Rob Tuytel, plastered_wall_02, concrete_floor_worn_001, asphalt_02 by Rob Tuytel, concrete_pavement_02 by Charlotte Baglioni).

## Booms and blasts
- `js/blast.js` holds the explosions (fire that cools to smoke, flying pieces, bent air) and the sonic boom (vapor cone). `fx.blast.blast(place, metres)` and `fx.blast.sonic(place, direction, strength, him)`.
- `tools/sounds.py` mixes the four blast sounds from real recordings, all CC0 from opengameart.org: rubberduck "25 CC0 bang / firework SFX", Joth "Chunky Explosion", NenadSimic "Muffled Distant Explosion".
- `tools/boom.py` checks when the boom fires and that every machine explodes and cleans up.
- `js/roofs.js` is the equipment on the roofs.

## The opening
Plays once, the first time someone takes flight. After that "Watch the opening" is on the title screen. Skip, Escape or reduced-motion settings go straight to play.
- `film/opening.json` is the shot list: cameras, marks and captions, in metres. `js/cine.js` plays it, `js/opening.js` moves the sun, the spires and him.
- `python3 tools/blockout.py film/opening.json --boxes film/boxes.json --glb hero=src/hero.glb --out out/block` draws the same shots in grey in Blender. Change a shot there first, then look at it in the game.
- `tools/film.py` films it with its sound and checks it for flashing. The last camera has to land where `camera()` starts, or the cut shows.

## Phones, both ways round
`js/fullscreen.js` is the same file in every game: the "Swipe up for full screen" screen when an iPhone is sideways and Safari is showing its bars (Android gets a tap for full screen), and the guard that stops a held finger opening menus or selecting text. Change it in one game, copy it to all. Test it on a computer with `?bars=iphone` in a short, wide window.

## Slow phones and computers
`js/cull.js` splits everything that stands still in the city into 64 m blocks and draws only the blocks the camera, the street reflection or the shadow can see. The frame timer in `js/main.js` lowers sharpness first; if that is not enough it redraws shadows every other frame, then drops the street reflection (`__ns.shed()`).

## Bolts
`js/sweep.js`: a bolt is checked along its whole path between two pictures, so it cannot pass through him or a machine at a low frame rate.

## The first minute
The first flight has one harmless machine on the way to the first spire (`scout` in `js/foes.js`, placed by `first()` in `js/main.js`). It never shoots and stays about 40 m ahead until the player boosts; then it is in the way and breaks. That teaches ramming without words. It stops coming once one has been broken, and "Teach me again" on the pause card brings it back.
