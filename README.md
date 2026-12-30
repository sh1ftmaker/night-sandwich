# Night Sandwich

A five-minute adventure about going out when you really should have stayed in, in the manner of a 1998 console: 320 x 240, wobbling textures, 16-colour pages, a synthesised sound chip. Five places, seven cutscenes, a boat race. You are a simulated body (it balances and can fall); everybody else is a puppet posed by hand. Built on the PS1 base; its starter game is kept in `starter/`.

**Play it: https://sh1ftmaker.github.io/night-sandwich/**

WASD walk, Shift run, drag to look, E talk and use, Esc skips a cutscene.

    sh serve.sh              the game on http://localhost:8850/
    sh build.sh              after changing level.py, paint.py, people.py, props.py or tools/: writes data/
    node tools/check.mjs     plays it from door to credits in a hidden Chrome, about a minute and a half

Address options: `?at=` home (the opening), hall, lobby, street, race, won, mart, sandwich, end or credits starts there; `?look` numbers; `?touch=1` thumbs; `?nophysics` a puppet plays you.

| In `game/` | What |
|---|---|
| `story.js` | every line, everything that can be poked, the seven cutscenes, who stands where |
| `main.js` | the loop, walking, the race, subtitles, boxes, credits |
| `puppet.js` | acting: poses, walking, faces |
| `weather.js`, `sounds.js`, `songs.js` | rain, splashes and footprints; noises and voices; three tunes |
| `level.py`, `paint.py`, `people.py`, `props.py` | the five places, all textures, the cast, the things |

The engine learned: `stage.place` (only one place is drawn), `stage.mirror` (wet floors), `stage.props`, `stage.inset` (a turning item in a box), `b.extras` (things held or worn), `g.gain` (brightness).

Faces that lie flush on others (a sign on a wall, a mat on a floor) would flicker, as corners snap to pixels. `tools/layers.py` finds them when building and the renderer draws them in order; a loose prop against a wall needs `flush: 2`.

No npm and no bundler. `build.sh` uses the Python inside Blender, for numpy.

## Where things are

| Folder | What | Change it? |
|---|---|---|
| `game/` | `main.js` rules and words, `level.py` the place, `songs.js` the music | yes, this is the game |
| `engine/` | picture, camera, pad, sound, talk box, menu, crowd, bodies | when every game should have it |
| `engine/physics/` | the simulation: PhysX and the trained controllers, in a worker | hardly ever |
| `tools/` | builders: `world.py` ground and light, `pieces.py` buildings, `figures.py` people, `textures.py` pages | to add pieces, people, textures |
| `data/` | what the builders write, plus `voice/*.m4a` for `snd.say('name')` | no, it is built |

## People

    const b = stage.add('woman', 'guest', [x, z], yaw, { tint: [1, .9, .8] });
    b.go(1.4, yaw, dt)          walk: m/s and direction, every frame; 0 stands. Guests manage about 2.5 m/s
    b.act('wave')               wave, bow, laugh, cheer, dance, sway: from motion capture, while balancing
    b.arms(1.45)                arms forward; null gives them back
    b.path = [[x, z], ...]      strolls round by itself (engine/crowd.js)
    stage.phys.impulse(b.id, 'torso', [x, y, z])     a knock, in newton seconds: 125 staggers, 400 fells
    b.down, b.speed, b.pos      how they are

Two bodies: `'guest'` (1.8 m) and `'mascot'` (big and heavy; level ground only). `stage.people({ kinds: ['guest'] })` leaves the second out and saves 11 MB. Twelve people at once is the default (`max`).

The figures are regular Nocturne's guests. Other clothes: `dress('#a83a4c')` in `tools/figures.py`.
Your own character: `sh tools/vrm/cast.sh model.vrm` turns a VRM into a 2,300-triangle figure with eight faces; then `stage.add(await stage.figure('model'), 'mascot', ...)`.

## Places

`game/level.py`: `floor` is what one stands on (slopes up to 0.1), `area` is where one may go (let neighbours overlap), and the pieces bring their own lamps and colliders:

house, row, gate, stall, tower, neon, stage, ship, lamp, lantern, string, bench, barrel, crate, fountain, poster, balustrade, table, kart, curb, bush, tree, pine, mushroom, cauldron, hedge. `with w.at(x, z, yaw, scale):` places anything you build yourself.

The build stops over 720 KB of textures, 24,000 triangles a place or 900 a person. Sky colours, fog and the light without lamps: `w.sky` and `w.night`; `w.backdrop()` hangs up the painted castle.

Signs, gates and posters still carry Nocturne's names: `signs`, `gates`, `posters` and `lands` in `tools/textures.py`.

## Credits to keep

- Moves: motion capture from the CMU Graphics Lab Motion Capture Database (mocap.cs.cmu.edu, NSF EIA-0196217) and 100STYLE by Ian Mason, Sebastian Starke and Taku Komura, CC BY 4.0.
- Controllers trained with MimicKit (Apache-2.0). Physics by PhysX, networks run by ONNX Runtime Web (MIT).
- The libraries' licenses are in `vendor/licenses/`.
