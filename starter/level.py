"""The starter place: a square with a fountain and shops, a ramp, and a terrace under the castle. Change it, then run: sh build.sh
w has the ground and light calls of tools/world.py and every piece of tools/pieces.py; w.m takes free shapes (tools/lib.py Mesh)."""
from lib import Paint

S, E, N, W = 0, 1.5708, 3.1416, -1.5708         # which way a front looks


def textures(P):
    """The game's own pages, on top of tools/textures.py. 128 x 128, 16 colours."""
    p = Paint(seed=90, base='#d9a441'); p.rect(3, 3, 122, 58, '#2a1450'); p.text(23, 25, 'WELCOME', '#ffe9a0', 2, True); P.add('welcome', p)


def build(w):
    # ground: y is the height at x0, z0; the ramp falls a tenth a metre towards the square
    w.floor(-60, 60, -80, 60, 'grass', y=-.06, walk=False, cell=8)
    w.floor(-16, 16, -16, 16, 'flag'); w.floor(-3, 3, -28, -16, 'cobble', y=1.2, sz=-.1); w.floor(-12, 12, -42, -28, 'cobble', y=1.2)
    # the edges of the walkable place: they overlap, so one can cross from one to the next
    w.area(-16, 16, -16, 16); w.area(-3, 3, -30, -14); w.area(-12, 12, -42, -28)
    w.backdrop()

    # the square: a row of houses on three sides, each row from left to right as one looks at it
    w.row(16, 16, N, [dict(width=8, wall='timber', shop=1, sign='glance', awning=True, jetty=.28), dict(width=7, floors=3, wall='plaster_rose', roof='roof_blue', ground='stone'), dict(width=9, wall='brick', shop=0, awning=True, gable=False, door=.7), dict(width=8, floors=3, wall='timber_mint', roof='roof_red', ground='stone', jetty=.22)])
    w.row(-16, 15, E, [dict(width=8, wall='timber_rose', shop=0, sign='curios', awning=True, jetty=.24), dict(width=7, floors=3, wall='plaster', roof='roof_red', ground='brick')])
    w.row(16, -1, W, [dict(width=8, wall='plaster_blue', roof='roof_blue', shop=1), dict(width=8, floors=3, wall='timber', ground='stone', jetty=.22)])
    w.gate(-16.6, -7, E, sign='revue'); w.gate(16.6, -7, W, sign='lagoon_gate'); w.gate(0, -42.6, S, width=6, sign='court')
    for x in (-9.5, 9.5): w.tower(x, -46, 11); w.hedge(x * .74, -43.2, 6, 1, 3)

    w.fountain(0, 0, .6)
    w.string(0, 7, width=30, up=7, n=10); w.string(0, -7, width=30, up=7, n=10, first=3); w.string(0, -34, width=22, up=6, n=8)
    for x, z in ((-8, 8), (8, 8), (-8, -9), (8, -9), (-4.4, -15), (4.4, -15), (-9, -31), (9, -31)): w.lamp(x, z)
    w.stall(-12, -12, S, 'crepes'); w.stall(12, -12, S, 'cup'); w.poster(-6.6, 14.6, N, 0); w.poster(7.8, 14.6, N, 1)
    for x in (-9.7, 9.7): w.hedge(x, -16, 12.4, .8)
    for x in (-3.3, 3.3): w.m.box((x, -.3, -22), (.6, 2.4, 12), 'stone', tile=40)
    for x in (-7.8, 7.8): w.hedge(x, -28, 8.6, .8)
    for x in (-12.4, 12.4): w.hedge(x, -35, .8, 14)
    for x, z, yaw in ((-5, 6, 2.4), (5, 6, -2.4), (-6, -40.5, S), (6, -40.5, S)): w.bench(x, z, yaw)
    for x, z, k in ((-22, -20, 1.4), (22, -20, 1.5), (-18, -32, 1.6), (18, -34, 1.4)): w.tree(x, z, k)
    for x, z in ((-26, -28), (26, -27), (-20, -43), (20, -44)): w.pine(x, z, 1.2)
    w.crate(12.5, 3, .3); w.crate(12.9, 4.2, .9, .8); w.barrel(12.4, 5.4); w.barrel(-12.6, -3)
    with w.at(-5.6, -13.6): w.m.box((0, 0, 0), (.12, 2.1, .12), 'planks', (0, 0, 8, 80)); w.m.quad((-.95, 1.4, .1), (.95, 1.4, .1), (.95, 2.35, .1), (-.95, 2.35, .1), (0, 0, 128, 64), 'welcome'); w.post(0, 0, .3)

    # what game/main.js reads: anything put into w.more arrives in data/world.json
    w.more = dict(spawn=[0, 11, 3.14159], big=[-4.5, -6.5], paths=[[[-6, 3], [-10, -5], [-5, -11], [0, -6]], [[6, -3], [10, 4], [4, 12], [3, 5]], [[0, -13], [0, -32], [6, -35], [-6, -35]]])
