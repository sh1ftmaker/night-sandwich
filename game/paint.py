"""Every picture in NIGHT SANDWICH, painted by code: 128 x 128 pages of 16 colours (a page with quarters has 16 for each 64 x 64).
Walls and floors are 40 texels a metre. See them all: sh tools/py.sh tools/textures.py out.png"""
import math
import numpy as np
from lib import Paint, SS, rgb, FONT


class Pt(Paint):
    """The painter, quicker with rectangles and letters."""
    def rect(s, x, y, w, h, col, k=1.0):
        q = np.s_[max(0, round(y * SS)):max(0, round((y + h) * SS)), max(0, round(x * SS)):max(0, round((x + w) * SS))]; c = rgb(col) if isinstance(col, str) else np.asarray(col)
        s.c[q] = s.c[q] * (1 - k) + c * k
        if k > .5: s.a[q] = 1
        return s

    def clear(s, x, y, w, h): s.a[round(y * SS):round((y + h) * SS), round(x * SS):round((x + w) * SS)] = 0; return s

    def mid(s, x, y, t, col, z=1, bold=False): return s.text(x - (len(t) * 6 - 1) * z / 2, y, t, col, z, bold)

    def drip(s, x, y, w, h, col, n=8, k=.35):
        for _ in range(n): a = s.r.uniform(x, x + w); l = s.r.uniform(.2, 1) * h; s.rect(a, y, s.r.uniform(.7, 2.4), l, col, k * s.r.uniform(.4, 1))
        return s

    def speck(s, x, y, w, h, cols, n, r=1.0, k=1.0):
        for i in range(n): s.oval(s.r.uniform(x, x + w), s.r.uniform(y, y + h), r * s.r.uniform(.5, 1.2), r * s.r.uniform(.4, 1), cols[i % len(cols)], k)
        return s


# ================================================================ outside
def street(P):
    p = Pt(base='#39435c', seed=101).noise(.13, 4).noise(.14, 1); p.speck(0, 0, 128, 128, ['#4c5876', '#2a3247', '#5a6684'], 170, 1.1, .8)
    for x, y in ((30, 34), (96, 88), (66, 116)): p.oval(x, y, 20, 8, '#28324c', .6); p.oval(x - 3, y - 1, 13, 4, '#5b6f98', .45)
    p.line([(4, 70), (22, 64), (40, 72), (52, 66), (60, 78)], 1.2, '#1f2638'); p.line([(80, 10), (88, 24), (84, 40), (94, 52)], 1.1, '#1f2638'); P.add('asphalt', p)
    p = Pt(base='#262e40', seed=102)
    for j in range(2):
        for i in range(2):
            g = p.r.uniform(.9, 1.1); p.rect(i * 64 + 1, j * 64 + 1, 62, 62, rgb('#5c6780') * g); p.rect(i * 64 + 1, j * 64 + 1, 62, 1.6, rgb('#8792ac') * g); p.rect(i * 64 + 1, j * 64 + 60, 62, 3, rgb('#434d63') * g)
    p.noise(.09, 4).noise(.07, 1); p.oval(40, 90, 17, 9, '#3a4664', .7); p.oval(37, 88, 11, 4, '#7488b4', .4); p.line([(66, 20), (84, 26), (92, 40), (110, 44), (126, 58)], 1.2, '#2b3346'); p.speck(0, 0, 128, 128, ['#78839c', '#3a445a'], 60, .9, .7)
    for x, y in ((14, 20), (100, 98), (75, 80)): p.oval(x, y, 2.2, 1.7, '#8a8c98', .8)
    P.add('slab', p)
    p = Pt(base='#8a8578', seed=103).noise(.05, 8).noise(.05, 2)
    for y in (0, 64): p.rect(0, y, 128, 1.6, '#5a564e'); p.rect(0, y + 1.6, 128, 1.2, '#a8a294')
    for x in (0, 64): p.rect(x, 0, 1.6, 128, '#5a564e')
    p.drip(0, 2, 128, 60, '#4e4b46', 12, .4).drip(0, 66, 128, 56, '#4e4b46', 12, .4); p.speck(0, 0, 128, 128, ['#6a665c', '#9c9688'], 40, .8, .6); P.add('conc', p)
    # windows, 1.5 m square: who is still up
    def frame(x, y, back, top=None):
        p.rect(x, y, 64, 64, '#2e2a2c'); p.rect(x + 3, y + 3, 58, 55, '#b8b0a0'); p.rect(x + 6, y + 6, 52, 49, back); p.rect(x, y + 58, 64, 6, '#77726a'); p.rect(x, y + 58, 64, 1.5, '#a8a294')
        if top: p.rect(x + 6, y + 6, 52, 14, top, .6)
    def bars(x, y): p.rect(x + 31, y + 6, 2.4, 49, '#8a8274')
    def curtains(x, y, c, d, w=12):
        for a, b in ((x + 6, 1), (x + 58 - w, -1)):
            p.rect(a, y + 6, w, 49, c)
            for i in range(0, w, 4): p.rect(a + i, y + 6, 1.2, 49, d)
    p = Pt(seed=104)
    frame(0, 0, '#ffcf72', '#fff0b4'); p.oval(33, 34, 7, 8, '#5a3420'); p.rect(20, 42, 26, 13, '#5a3420'); p.rect(43, 36, 6, 7, '#5a3420'); curtains(0, 0, '#d8743c', '#a84e28', 9); bars(0, 0)                    # somebody with a mug
    frame(64, 0, '#ffd98a', '#fff4c8'); curtains(64, 0, '#e8a050', '#b87434', 17); p.oval(97, 14, 6, 4, '#ffffff'); bars(64, 0)
    frame(0, 64, '#232a40', '#3a4460'); p.line([(12, 112), (34, 72)], 5, '#3c4868', .8); p.line([(28, 116), (52, 74)], 3, '#3c4868', .8); bars(0, 64)
    frame(64, 64, '#5a86d8', '#a8ccff'); p.rect(74, 100, 22, 14, '#1c2240'); p.rect(76, 102, 18, 10, '#dcecff'); p.oval(108, 106, 8, 8, '#1c2240'); p.rect(98, 112, 20, 7, '#1c2240'); bars(64, 64)                                  # television
    P.add('win', p, quarters=True); p = Pt(seed=105)
    frame(0, 0, '#ffd884', '#fff2c0'); p.oval(20, 46, 9, 9, '#4a2c1c'); p.poly([(13, 40), (12, 31), (19, 37)], '#4a2c1c'); p.poly([(27, 40), (28, 31), (21, 37)], '#4a2c1c'); p.rect(42, 40, 9, 15, '#8a4a28')
    for a in (-7, -3, 1, 5): p.line([(46, 42), (46 + a * 1.5, 24 + abs(a))], 2.2, '#3f6a34')
    bars(0, 0)                                                                                                                                              # a cat and a plant
    frame(64, 0, '#ffe6a4', None)
    for y in range(7, 54, 5): p.rect(70, y, 52, 2.6, '#c89858')
    frame(0, 64, '#1c2236', '#2c3450'); curtains(0, 64, '#3a3c54', '#262a40', 20)
    frame(64, 64, '#ffcf72', '#ffeeb0'); p.oval(84, 98, 6, 7, '#5a3420'); p.poly([(76, 119), (78, 105), (91, 105), (93, 119)], '#5a3420'); p.oval(108, 100, 6, 7, '#5a3420'); p.poly([(100, 119), (102, 107), (115, 107), (117, 119)], '#5a3420'); p.line([(90, 108), (100, 98)], 3, '#5a3420'); bars(64, 64)   # an argument, or a dance
    P.add('win2', p, quarters=True)
    p = Pt(base='#0e1828', seed=106)                                                                                                             # glass at night, from inside
    for x, y, r, c in ((26, 60, 22, '#d8742c'), (92, 40, 15, '#c8682c'), (108, 96, 12, '#8a4430'), (60, 104, 16, '#3a5a8c')): p.oval(x, y, r, r * .9, c, .3); p.oval(x, y, r * .6, r * .5, c, .45)
    for _ in range(46): x, y = p.r.uniform(0, 126), p.r.uniform(-10, 120); l = p.r.uniform(6, 34); p.rect(x, y, 1, l, '#6a88b4', .55); p.oval(x + .5, y + l, 1.2, 1.7, '#b8d0f0', .8)
    P.add('nightglass', p)


def fronts(P):
    p = Pt(seed=110)
    p.rect(0, 0, 128, 40, '#123a6a'); p.rect(2, 2, 124, 36, '#1f5fa8'); p.mid(65, 7, 'LAUNDROMAT', '#0c2444', 2); p.mid(64, 6, 'LAUNDROMAT', '#eaf6ff', 2); p.mid(64, 26, 'OPEN 24 HRS  COIN OP', '#ffe070')
    p.rect(0, 40, 128, 24, '#c8d4d8'); p.rect(0, 40, 128, 3, '#8a9aa4'); p.rect(0, 58, 128, 6, '#6a7a88')
    for i in range(4):                                                                                                                             # the big dryers
        x = i % 2 * 32; y = 64 + i // 2 * 32; p.rect(x, y, 32, 32, '#8e9aa6'); p.rect(x + 1, y + 1, 30, 30, '#dfe6e8'); p.oval(x + 16, y + 18, 11.5, 11.5, '#7a8894'); p.oval(x + 16, y + 18, 9, 9, '#27303e'); p.oval(x + 13, y + 14, 3.6, 2.6, '#66768e'); p.rect(x + 4, y + 2, 14, 3.4, '#3c70b0'); p.rect(x + 24, y + 2, 3, 3, '#e04838')
    p.rect(64, 64, 64, 64, '#e8e4d0'); p.rect(64, 64, 64, 34, '#d8d4bc')                                                                                      # washers, detergent
    for i in range(3): x = 65 + i * 21; p.rect(x, 86, 20, 38, '#a8b0b4'); p.rect(x + 1, 87, 18, 36, '#f0f2ee'); p.oval(x + 10, 107, 6.6, 6.6, '#8a98a4'); p.oval(x + 10, 107, 4.6, 4.6, '#30404f'); p.rect(x + 3, 90, 9, 4, '#58a0c8')
    for i in range(6): p.rect(68 + i * 9, 72, 6.6, 9, ['#e85a3c', '#3c78d8', '#f0c040', '#48a868'][i % 4]); p.rect(69 + i * 9, 75, 4, 2, '#ffffff')
    p.rect(64, 81, 64, 2, '#8a7a60'); P.add('laundry', p, quarters=True)
    p = Pt(seed=111)
    p.rect(0, 0, 128, 36, '#5a1410'); p.rect(2, 2, 124, 32, '#c8301c'); p.mid(65, 6, 'HAPPY FRY', '#5a0c08', 2); p.mid(64, 5, 'HAPPY FRY', '#ffe04a', 2); p.mid(64, 24, 'CHICKEN  CHIPS  PIES', '#fff2d0')
    p.rect(0, 36, 128, 92, '#7e8890')
    for y in range(36, 128, 5): p.rect(0, y, 128, 1.4, '#4e565e'); p.rect(0, y + 1.4, 128, 1, '#a4aeb4')
    p.drip(0, 38, 128, 80, '#6a4a34', 12, .3); p.rect(48, 62, 34, 26, '#f4eed8'); p.rect(62, 60, 5, 5, '#c8b070'); p.mid(65, 66, 'BACK', '#303030'); p.mid(65, 74, 'IN 5', '#303030'); p.line([(6, 112), (14, 98), (20, 113), (28, 97), (35, 110), (40, 100)], 2.4, '#d85a9a', .8); P.add('takeaway', p)
    p = Pt(seed=112)
    p.rect(0, 0, 128, 64, '#0b3d22'); p.rect(0, 0, 128, 40, '#12a04c'); p.rect(0, 40, 128, 6, '#ffffff'); p.rect(0, 46, 128, 18, '#e02a24'); p.mid(65, 6, 'QUICKY', '#06502a', 3); p.mid(64, 5, 'QUICKY', '#ffffff', 3); p.mid(64, 48, 'MART', '#ffffff', 2)
    p.rect(0, 64, 64, 64, '#fff6d8'); p.rect(0, 64, 64, 17, '#e02a24'); p.mid(32, 69, 'SANDWICH', '#ffffff'); p.poly([(8, 112), (56, 112), (56, 86)], '#e8c078'); p.poly([(12, 110), (54, 110), (54, 89)], '#fff4dc'); p.line([(10, 112), (56, 87)], 3, '#7ab84a'); p.rect(8, 111, 48, 3, '#c89048'); p.mid(26, 88, '$2', '#e02a24', 2); p.mid(32, 118, 'FRESH*', '#12803c')
    p.rect(64, 64, 64, 32, '#101428'); p.rect(66, 66, 60, 28, '#1a2040'); p.mid(96, 73, 'OPEN', '#ff5a4a', 2); p.rect(64, 96, 64, 32, '#f8f4e4'); p.mid(96, 100, 'NO DOGS', '#303030'); p.mid(96, 109, 'NO BOATS', '#303030'); p.mid(96, 118, 'OPEN LATE', '#e02a24')
    P.add('martsign', p, quarters=True)
    p = Pt(base='#f4fbff', seed=113)                                                                                                                  # looking into the shop
    p.rect(0, 0, 128, 22, '#ffffff'); 
    for x in (6, 50, 94): p.rect(x, 6, 30, 4, '#c8e4f0')
    for y in (44, 66, 88):
        p.rect(0, y, 128, 3, '#a8b4bc')
        for i in range(16):
            if (i * 7 + y) % 9: p.rect(i * 8 + 1, y - 12 + i * 5 % 4, 6.4, 12 - i * 5 % 4, ['#e84a3c', '#f0b830', '#3c88d8', '#48b060', '#e87ab0', '#ffffff', '#8a54c0'][(i * 3 + y) % 7])
    p.rect(0, 104, 128, 24, '#d0dce0'); p.rect(0, 91, 128, 13, '#b8c4cc'); p.rect(0, 0, 3, 128, '#58646c'); p.rect(125, 0, 3, 128, '#58646c'); p.rect(0, 0, 128, 3, '#58646c'); p.rect(0, 122, 128, 6, '#58646c'); P.add('martfront', p)
    p = Pt(seed=114)
    p.rect(0, 0, 64, 64, '#1c5a9a'); p.rect(2, 2, 60, 60, '#f0f4f4'); p.rect(2, 2, 60, 16, '#1c5a9a'); p.mid(32, 6, 'BUS 9', '#ffffff')
    for y in range(23, 60, 5): p.rect(6, y, 16, 2, '#606870'); p.rect(26, y, 32, 2, '#a0a8b0')
    p.line([(6, 58), (58, 24)], 2.2, '#d03028')
    p.rect(64, 0, 64, 64, '#2a1c40'); p.oval(96, 24, 17, 17, '#f0a840'); p.oval(96, 24, 13, 13, '#ffd878'); p.mid(96, 45, 'VISIT', '#ffffff'); p.mid(96, 54, 'THE SUN', '#ffd878')                                              # an advertisement
    p.rect(0, 64, 64, 64, '#30363e'); p.rect(3, 67, 58, 58, '#626c76')
    for i in range(6): p.rect(7 + i * 9, 71, 5, 50, '#0c0e14')
    p.rect(3, 93, 58, 4, '#7a848e')
    p.rect(64, 64, 64, 64, '#4a5468'); p.oval(96, 96, 28, 28, '#2a3040'); p.oval(96, 96, 25, 25, '#5c6678')
    for i in range(-2, 3): p.rect(76, 95 + i * 9, 40, 3, '#363e50')
    P.add('bits', p, quarters=True)
    p = Pt(seed=115)
    p.rect(0, 0, 64, 64, '#20283a'); p.poly([(4, 60), (14, 8), (60, 8), (60, 60)], '#3a4a6c'); p.line([(24, 58), (40, 10)], 6, '#7088b0', .6); p.rect(34, 6, 3, 58, '#181c28')
    p.rect(64, 0, 64, 64, '#8a8f98'); p.rect(64, 34, 64, 10, '#30343c'); p.rect(67, 18, 14, 11, '#fff2c0'); p.rect(111, 18, 14, 11, '#fff2c0'); p.rect(85, 18, 22, 11, '#262a34'); p.rect(86, 48, 20, 9, '#e8e8d8'); p.text(87, 49, 'WET', '#202030')
    p.oval(32, 96, 31, 31, '#15161c'); p.oval(32, 96, 19, 19, '#9aa0aa'); p.oval(32, 96, 5, 5, '#3a3e48')
    for a in range(6): p.oval(32 + 12 * math.cos(a), 96 + 12 * math.sin(a), 3, 3, '#4a4e58')
    p.rect(64, 64, 64, 64, '#8a8f98'); p.rect(64, 82, 64, 10, '#30343c'); p.rect(66, 72, 13, 9, '#d02820'); p.rect(113, 72, 13, 9, '#d02820'); p.rect(86, 94, 20, 9, '#e8e8d8'); p.text(87, 95, 'WET', '#202030'); P.add('car', p, quarters=True)


# ================================================================ inside the tower
def tower(P):
    p = Pt(base='#c8bc94', seed=120).noise(.04, 8).noise(.04, 2); p.rect(0, 70, 128, 58, '#6c8a72'); p.rect(0, 67, 128, 3, '#4c3c2c'); p.rect(0, 66, 128, 1, '#e8dcb4'); p.rect(0, 116, 128, 12, '#4a3a2c'); p.rect(0, 116, 128, 1.4, '#7a6248')
    p.drip(0, 0, 128, 60, '#a08c5c', 9, .35); p.speck(0, 72, 128, 40, ['#587460', '#7e9c84'], 40, 1, .6); p.line([(90, 0), (86, 20), (94, 32), (90, 46)], 1, '#8a7c5c', .8); P.add('hallwall', p)
    p = Pt(base='#7a2e30', seed=121)
    for j in range(8):
        for i in range(8): x, y = i * 16 + 8, j * 16 + 8; p.poly([(x, y - 7), (x + 7, y), (x, y + 7), (x - 7, y)], '#a8583c' if (i + j) % 2 else '#4c2430'); p.poly([(x, y - 3), (x + 3, y), (x, y + 3), (x - 3, y)], '#d8a860')
    p.noise(.12, 2); p.oval(64, 60, 30, 18, '#3c2024', .25); P.add('carpet', p)
    p = Pt(base='#6a4028', seed=122)
    for i, n in enumerate(('8A', '8B', '8C')):
        x = i * 42; p.rect(x, 0, 42, 88, '#3a2216'); p.rect(x + 2, 2, 38, 86, '#8a5634'); p.rect(x + 2, 2, 38, 1.4, '#b47c50')
        for y, h in ((8, 30), (46, 36)): p.rect(x + 6, y, 30, h, '#6c4026'); p.rect(x + 7, y + 1.4, 28, h - 2.8, '#955f3a')
        p.rect(x + 13, 16, 16, 11, '#d8b860'); p.text(x + 16, 18, n, '#2a1a10'); p.oval(x + 35, 48, 2.6, 2.6, '#e8cc70'); p.oval(x + 21, 34, 1.6, 1.6, '#20140c')
    p.rect(0, 88, 128, 40, '#6c4a2c'); p.rect(2, 90, 82, 36, '#a07848'); p.mid(43, 94, 'GO', '#2c1c10', 2); p.mid(43, 110, 'AWAY', '#2c1c10', 2); p.rect(88, 90, 38, 36, '#4c6a5c'); p.rect(91, 93, 32, 30, '#64887a'); P.add('doors', p)
    p = Pt(seed=123)
    p.rect(0, 0, 64, 128, '#9aa0a4'); p.rect(0, 0, 64, 1.6, '#c8d0d4')
    for x in range(0, 64, 8): p.rect(x, 0, 1, 128, '#80868c'); p.rect(x + 3, 0, 1.4, 128, '#b4babe')
    p.oval(34, 88, 11, 8, '#7c8288', .5); p.oval(32, 86, 6, 4, '#c0c8cc', .5); p.rect(0, 118, 64, 10, '#5c6066'); p.line([(12, 40), (30, 52), (26, 58)], 1.1, '#686e74'); p.text(38, 60, 'RAY', '#686e74')
    p.rect(64, 0, 64, 64, '#7c5836'); 
    for x in range(64, 128, 16): p.rect(x, 0, 1.4, 64, '#52381f'); p.rect(x + 1.4, 0, 1, 64, '#9c7448')
    p.rect(64, 40, 64, 5, '#b0b4b0'); p.rect(64, 44, 64, 1.6, '#6c706c'); p.rect(82, 10, 24, 17, '#e8e0c8'); p.mid(94, 12, 'MAX', '#a03020'); p.mid(94, 19, '6', '#a03020')
    p.rect(64, 64, 64, 64, '#a8acb0'); p.rect(68, 68, 56, 56, '#c8ccd0'); p.oval(96, 96, 18, 18, '#6a6e74'); p.oval(96, 96, 15, 15, '#f0ece0'); p.poly([(88, 91), (104, 91), (96, 105)], '#d88a20'); P.add('lift', p, quarters=True)
    p = Pt(base='#c4bfae', seed=124)
    for j in range(4):
        for i in range(4): x, y = i * 32, j * 32; p.rect(x, y, 31, 31, rgb('#d4cfbc') * p.r.uniform(.94, 1.04)); p.speck(x + 2, y + 2, 26, 26, ['#a8a290'], 12, .8)
    p.oval(84, 44, 24, 17, '#a07c44', .4); p.oval(84, 44, 17, 11, '#c0a068', .5); P.add('ceil', p)
    p = Pt(base='#3a2418', seed=125)
    for j in range(8):
        for i in range(8): x, y = i * 16, j * 16; g = p.r.uniform(.8, 1.15); p.rect(x + .8, y + .8, 14.6, 14.6, rgb('#8c5a38') * g); p.rect(x + .8, y + .8, 14.6, 1.6, rgb('#c08c60') * g); p.oval(x + 5, y + 5, 3, 1.6, rgb('#d8a878') * g, .5)
    P.add('browntile', p)
    p = Pt(base='#b89c6c', seed=126).noise(.05, 4).noise(.04, 1)
    for x in range(0, 128, 16): p.rect(x, 48, 1.4, 80, '#4e301a')
    p.rect(0, 46, 128, 82, '#7a5230', .72); p.rect(0, 44, 128, 3, '#4e301a'); p.rect(0, 43, 128, 1.2, '#dcc494')
    for x in range(0, 128, 16): p.rect(x, 47, 1.4, 70, '#4e301a')
    p.rect(0, 116, 128, 12, '#33201a'); p.drip(0, 0, 128, 42, '#8a7040', 12, .4); P.add('lobbywall', p)
    p = Pt(base='#5a4c34', seed=127)
    for j in range(8):
        for i in range(8):
            x, y = i * 16, j * 16; g = p.r.uniform(.88, 1.08); p.rect(x + .8, y + .8, 14.4, 14.4, rgb('#b89a58') * g); p.rect(x + .8, y + .8, 14.4, 1.4, rgb('#e8d090') * g); p.rect(x + 3, y + 6, 10, 1.6, '#30281a'); p.oval(x + 8, y + 11, 1.2, 1.2, '#30281a')
            if (i * 5 + j * 3) % 7 == 0: p.rect(x + 4, y + 3.4, 8, 3.4, '#f4f0e4')
    p.rect(65, 81, 14.4, 14.4, '#241a10'); p.rect(65, 81, 5, 14.4, '#c8a860'); P.add('mail', p)
    p = Pt(seed=128)
    p.rect(0, 0, 128, 64, '#5a3820'); p.rect(3, 3, 122, 58, '#b88850'); p.speck(4, 4, 120, 56, ['#a07440', '#c89c64'], 130, 1)
    for x, y, w, h, c in ((8, 8, 27, 22, '#fff4c0'), (40, 6, 26, 30, '#ffffff'), (72, 10, 23, 25, '#ffd0c0'), (99, 7, 22, 30, '#d8ecff'), (12, 36, 22, 20, '#ffffff'), (76, 40, 27, 17, '#fff4c0')): p.rect(x + 1, y + 1, w, h, '#7a5428'); p.rect(x, y, w, h, c); [p.rect(x + 3, q, w - 7 - (q * 5 % 7), 1.4, '#585048') for q in range(int(y) + 6, int(y + h) - 3, 4)]; p.oval(x + w / 2, y + 1.6, 1.7, 1.7, '#e03028')
    p.rect(0, 64, 64, 64, '#7a6a3a')                                                                                                          # couch
    for i in range(0, 64, 8): p.rect(i, 64, 3, 64, '#8c7a48'); p.rect(i + 5, 64, 1, 64, '#5c4e28')
    p.speck(0, 64, 64, 64, ['#5c4e28', '#a89458'], 40, 1.2, .7); p.oval(40, 100, 9, 6, '#4c3c20', .5)
    for a in np.linspace(-1.35, 1.35, 9): x, y = 96 + 27 * math.sin(a), 126 - 46 * math.cos(a) * (.6 + .4 * abs(math.cos(a * 2))); p.line([(96, 127), ((96 + x) / 2 + a * 3, (126 + y) / 2 - 8), (x, y + 10 * abs(a))], 3, ['#7a6a34', '#8c5c2c', '#5a5c30'][int(abs(a) * 7) % 3])   # a dead plant (see-through)
    P.add('board', p, quarters=True)
    p = Pt(base='#8a5a3c', seed=129)                                                                                                       # behind Mrs. Bell; the vending machine
    p.rect(0, 0, 64, 128, '#c86a3c'); 
    for y in range(4, 128, 16):
        for x in range(4, 64, 16): p.oval(x + y // 16 % 2 * 8, y, 4, 5, '#e8a05c'); p.oval(x + y // 16 % 2 * 8, y, 1.6, 2.4, '#8a3c24')
    p.rect(64, 0, 64, 128, '#1c2c5c'); p.rect(67, 4, 58, 16, '#d8302c'); p.mid(96, 8, 'COLD', '#ffffff'); p.rect(68, 24, 42, 82, '#e8f0ff'); p.rect(113, 30, 10, 20, '#0c1020'); p.rect(114, 32, 8, 4, '#50e080'); p.rect(70, 110, 38, 12, '#0c1020')
    for j in range(5):
        for i in range(5): p.rect(70 + i * 8, 27 + j * 16, 6, 12, ['#e04838', '#40a060', '#f0a030', '#4878d8'][(i + j * 2) % 4]); p.rect(71 + i * 8, 31 + j * 16, 4, 3, '#ffffff')
    P.add('vend', p, quarters=True)


# ================================================================ the shop
def mart(P):
    p = Pt(base='#dfe8ea', seed=130)
    for j in range(4):
        for i in range(4): x, y = i * 32, j * 32; p.rect(x + .6, y + .6, 31, 31, '#f4f8f8' if (i + j) % 2 else '#b8dcd4'); p.line([(x + 6, y + 24), (x + 22, y + 6)], 3, '#ffffff', .7)
    P.add('martfloor', p.noise(.02, 2))
    p = Pt(base='#e8ecec', seed=131)                                                                                                         # shelves full of goods, 3.2 x 1.6 m, two kinds
    C = ['#e84a3c', '#f0b830', '#3c78d8', '#48b060', '#e87ab0', '#ffffff', '#8a54c0', '#f08030']
    for y0 in (0, 64):
        for r in range(3):
            y = y0 + 20 + r * 21; p.rect(0, y - 20, 128, 20, '#98a4aa'); p.rect(0, y - 20, 128, 5, '#6c787e'); x = 1
            while x < 126:
                w, h, c, n = p.r.integers(6, 11), p.r.uniform(10, 15), C[p.r.integers(8)], p.r.integers(2, 4)
                for _ in range(n):
                    if x + w > 127: break
                    if y0: p.oval(x + w / 2, y - h * .45, w / 2, h * .45, c); p.rect(x + w * .3, y - h, w * .4, 4, '#f4f4f4'); p.rect(x + 1, y - h * .55, w - 2, 3, '#ffffff')
                    else: p.rect(x, y - h, w - .8, h, c); p.rect(x + 1.2, y - h + 3, w - 3.2, 4, '#fff8e0'); p.rect(x, y - h, 1, h, '#ffffff', .4)
                    x += w
                x += 1
            p.rect(0, y, 128, 1.6, '#f4f8f8'); [p.rect(a, y - .4, 7, 2.6, '#ffe860') for a in range(4, 128, 18)]
    P.add('goods', p)
    p = Pt(seed=132)
    p.rect(0, 0, 64, 128, '#d0dce4'); p.rect(2, 12, 60, 110, '#e8fbff'); p.rect(0, 0, 64, 11, '#2468b8'); p.mid(32, 2, 'DRINKS', '#ffffff')                                    # the drinks fridge
    for r in range(5):
        y = 34 + r * 21; p.rect(2, y, 60, 1.6, '#8aa0ac')
        for i in range(8): c = ['#d83828', '#38a058', '#f0a028', '#3060c8', '#8a4a20'][(i // 2 + r * 2) % 5]; p.rect(4 + i * 7.2, y - 11, 5, 11, c); p.rect(5.4 + i * 7.2, y - 15, 2.2, 4, c); p.rect(4 + i * 7.2, y - 8, 5, 3, '#ffffff')
    p.rect(30.5, 11, 3, 113, '#a4b0b8'); p.line([(8, 100), (26, 40)], 3, '#ffffff', .5); p.rect(0, 122, 64, 6, '#707c84')
    p.rect(64, 0, 64, 128, '#f4f8f4'); p.rect(64, 56, 64, 7, '#12a04c'); p.rect(64, 63, 64, 4, '#e02a24'); p.rect(64, 118, 64, 10, '#8a9698')                                                        # the wall
    P.add('fridge', p, quarters=True)
    p = Pt(seed=133)
    p.rect(0, 0, 64, 64, '#7a848c')                                                                                                         # magazines: every one of them about fish
    for j in range(3):
        for i in range(4): x, y = 2 + i * 15.6, 2 + j * 21; p.rect(x, y, 13.4, 18, ['#2c88b8', '#58b0a0', '#e8c040', '#d8603c'][(i + j) % 4]); p.rect(x + 1, y + 1, 11, 4, '#ffffff'); p.oval(x + 6, y + 11, 4, 2.4, '#f0f4f4'); p.poly([(x + 9, y + 11), (x + 12.4, y + 8.6), (x + 12.4, y + 13.4)], '#f0f4f4'); p.oval(x + 3.8, y + 10.4, .7, .7, '#101010')
    p.rect(64, 0, 64, 64, '#c8ccd4'); p.rect(66, 2, 60, 11, '#f4f8ff'); p.mid(96, 4, 'SLUSH', '#2048c0')                                                                # slush
    for x, c, d, t in ((67, '#2878f0', '#70b8ff', 'BLUE'), (98, '#1c50d0', '#58a0ff', 'BLUE')): p.rect(x, 16, 27, 24, '#f0f8ff'); p.rect(x + 2, 18, 23, 21, c); p.oval(x + 10, 26, 6, 3.4, d); p.oval(x + 18, 33, 4, 2.4, d); p.rect(x + 11, 41, 5, 7, '#303848'); p.rect(x, 50, 27, 11, '#ffffff'); p.text(x + 2, 52, t, '#1c3c90')
    p.rect(98, 42, 27, 8, '#ffffff'); p.text(97, 43, 'OTHER', '#c02828')
    p.rect(0, 64, 64, 64, '#5c6468')                                                                                                        # behind the counter
    for j in range(4):
        for i in range(8): x, y = 1 + i * 7.8, 66 + j * 15.5; p.rect(x, y, 6.8, 12.4, ['#e8e8e0', '#c83028', '#2858a8', '#d8b050', '#388858'][(i * 2 + j) % 5]); p.rect(x, y, 6.8, 4, ['#c83028', '#f0f0f0', '#e8c860'][(i + j) % 3])
        p.rect(0, 79 + j * 15.5, 64, 1.6, '#c8d0d0')
    p.rect(64, 64, 64, 64, '#d8dce0'); p.rect(64, 64, 64, 14, '#c02820'); p.mid(96, 68, 'HOT DOGS', '#ffe860'); p.rect(68, 82, 56, 40, '#30343c')                                              # the roller grill
    for i in range(6): p.rect(70, 85 + i * 6, 52, 3.4, '#b8c0c4'); p.rect(70, 85 + i * 6, 52, 1.2, '#f0f4f4')
    P.add('martbits', p, quarters=True)


# ================================================================ things, seen close
def things(P):
    p = Pt(seed=140)
    p.rect(0, 0, 64, 64, '#c0c0c0')                                                                                                          # hair, wet cloth: greys, coloured by the corners
    for _ in range(80): x = p.r.uniform(0, 64); p.line([(x, 0), (x + p.r.uniform(-6, 6), 64)], 1.3, ['#8c8c8c', '#f0f0f0', '#a4a4a4'][p.r.integers(3)], .8)
    p.rect(64, 0, 64, 64, '#c8c8c8')                                                                                                         # plastic: folds
    for _ in range(14): x = p.r.uniform(64, 128); p.line([(x, 0), (x + p.r.uniform(-9, 9), 64)], p.r.uniform(1.5, 4), ['#ffffff', '#989898'][p.r.integers(2)], .6)
    p.rect(0, 64, 64, 64, '#d8d2c0')                                                                                                          # a newspaper
    p.mid(32, 67, 'THE LOCAL', '#202020'); p.rect(3, 77, 58, 1, '#202020'); p.mid(32, 80, 'RAIN', '#202020', 2); p.rect(4, 97, 24, 20, '#7c7c74'); p.oval(16, 104, 6, 4, '#c4c0b4')
    for y in range(97, 126, 3): p.rect(32, y, 28, 1.2, '#6c685c')
    p.rect(64, 64, 64, 64, '#f4f4f0')                                                                                                       # toilet paper, wrapped
    for i in range(2):
        for j in range(2): x, y = 64 + i * 32, 64 + j * 32; p.rect(x, y, 31, 31, '#e0ecf8'); p.rect(x, y + 10, 31, 11, '#5890d8'); p.text(x + 4, y + 12, 'SOFT', '#ffffff'); p.rect(x, y, 31, 1.4, '#ffffff')
    P.add('stuff', p, quarters=True)
    p = Pt(seed=141)
    p.rect(0, 0, 64, 64, '#ffe04a'); p.rect(0, 0, 64, 12, '#fff2a0'); p.mid(32, 20, 'BUTTER', '#1c50a8'); p.mid(32, 21, 'BUTTER', '#1c50a8'); p.oval(32, 42, 20, 10, '#58b048'); p.oval(32, 40, 9, 6, '#ffffff'); p.oval(29, 39, 1.3, 1.6, '#202020'); p.oval(35, 39, 1.3, 1.6, '#202020'); p.rect(0, 56, 64, 8, '#1c50a8')
    p.rect(64, 0, 64, 64, '#38b8a0'); p.rect(64, 0, 64, 10, '#70e0c8'); p.rect(70, 16, 52, 30, '#f4fff8'); p.mid(96, 20, 'SHEEN', '#1c7060', 1); p.mid(96, 31, '2 IN 1', '#e0508c'); p.rect(64, 52, 64, 3, '#1c7060')
    p.rect(0, 64, 64, 64, '#fffdf4'); p.rect(0, 64, 64, 9, '#d8d0b8')                                                                                              # what Little Paul writes
    for i, t in enumerate(('RICK  YES', 'TERRY YES', 'YOU   NO')): p.text(5, 78 + i * 13, t, '#28304c'); p.rect(4, 87 + i * 13, 56, 1, '#a8c0e0')
    p.rect(64, 64, 64, 64, '#f8ecd0'); p.rect(64, 64, 64, 8, '#c88c48'); p.rect(64, 120, 64, 8, '#c88c48')                                                                # the cut side of a sandwich
    p.rect(64, 86, 64, 20, '#fff6d8'); p.speck(65, 87, 62, 18, ['#f0d8a8', '#e8c898', '#fffdf0', '#f8e8a0'], 60, 2.4); p.line([(64, 86), (74, 83), (84, 87), (96, 83), (108, 87), (118, 83), (128, 86)], 4, '#78b840'); p.line([(64, 106), (76, 109), (90, 105), (104, 109), (128, 105)], 3.4, '#9ccc58'); P.add('close', p, quarters=True)
    p = Pt(seed=142)
    p.rect(0, 0, 64, 64, '#e8d8a8'); p.speck(0, 0, 64, 64, ['#d8c48c', '#f4e8c4'], 70, 1.6); p.rect(6, 8, 52, 30, '#ffffff'); p.rect(6, 8, 52, 9, '#12a04c'); p.mid(32, 9, 'CHICKEN', '#ffffff'); p.mid(32, 20, '& MAYO', '#303030'); p.rect(9, 30, 40, 1.6, '#909090'); p.rect(12, 41, 42, 20, '#ffe02c'); p.mid(33, 43, 'REDUCED', '#d02020'); p.mid(33, 52, '$2.00', '#d02020')
    p.rect(64, 0, 64, 64, '#c8b48c'); p.rect(66, 2, 60, 60, '#e4d4ac'); p.line([(66, 4), (96, 32), (126, 4)], 1.6, '#a08c60'); p.mid(96, 42, 'WINNER', '#a83030'); p.oval(78, 52, 9, 6, '#a89870', .5)               # a damp envelope
    p.rect(0, 64, 64, 64, '#2c88b8'); p.rect(0, 64, 64, 18, '#f4f8f8'); p.mid(32, 66, 'FISHING', '#c02828'); p.mid(32, 74, 'MONTHLY', '#c02828'); p.oval(30, 100, 17, 9, '#c8d8d8'); p.poly([(43, 100), (56, 90), (56, 110)], '#c8d8d8'); p.oval(20, 97, 2, 2, '#101010'); p.mid(32, 117, 'WHERE?', '#ffe860')
    p.rect(64, 64, 32, 64, '#f4f4ec'); p.rect(64, 64, 32, 22, '#c83028'); p.text(66, 92, 'SMOKE', '#c83028')                                                                    # a cigarette packet
    p.rect(96, 64, 32, 32, '#b06c38'); p.speck(96, 64, 32, 32, ['#8a4c24', '#5a2c14', '#c88850'], 24, 2.4); p.rect(96, 96, 32, 32, '#f0a868'); p.rect(96, 104, 32, 4, '#ffffff', .6); P.add('close2', p, quarters=True)
    # a clear poncho: every other dot is a hole
    p = Pt(base='#e4ecf4', seed=143)
    for _ in range(26): x = p.r.uniform(0, 128); p.line([(x, 0), (x + p.r.uniform(-12, 12), 128)], p.r.uniform(1, 4), ['#ffffff', '#b0c0d0'][p.r.integers(2)], .8)
    c, a = p.small(); y, x = np.mgrid[0:128, 0:128]; a = a & ((x + y) % 2 == 0) | (x % 32 == 0); P.add('clear', (c, a))
    # light to be added: a splash in four pictures, a soft pool, a footprint, a raindrop
    p = Pt(base='#000000', seed=144)
    for i in range(4):
        x, y = 16 + i * 32, 16; r = 3 + i * 3.6; k = [1, .8, .5, .26][i]
        for a in range(7): t = a / 6 * math.pi; q = (x + r * math.cos(t), y + 6 - r * 1.25 * math.sin(t)); p.line([(x + r * .5 * math.cos(t), y + 6 - r * .5 * math.sin(t)), q], 1.3, np.array([.62, .74, .95]) * k); p.oval(*q, 1.4, 1.4, np.array([.8, .9, 1]) * k)
        p.oval(x, y + 8, r * 1.2, 2, np.array([.3, .38, .52]) * k)
        x, y = 16 + i * 32, 48; r = 3.4 + i * 3.6; p.oval(x, y, r, r, np.array([.5, .6, .8]) * k); p.oval(x, y, r - 1.7, r - 1.7, '#000000')                                                                      # rings, flat on the water
    d = np.hypot(p.X - 32, p.Y - 96) / 31; m = (p.X < 64) & (p.Y >= 64); p.c[m] = (np.clip(1 - d, 0, 1) ** 1.5)[m, None]
    p.oval(80, 80, 6, 9, '#ffffff'); p.oval(80, 94, 4.4, 5, '#ffffff'); 
    for i in range(5): p.oval(75 + i * 2.6, 69 + abs(i - 1.4), 1.5, 1.7, '#ffffff')                                                                                                                                  # a wet foot
    p.oval(112, 82, 6.5, 13, '#ffffff')                                                                                                                                                                             # a wet flip-flop
    p.oval(80, 112, 7, 10, '#90a8d0'); p.oval(78, 108, 2.4, 3, '#ffffff'); P.add('wet', p, quarters=True)
    p = Pt(base='#7a7a7a', seed=145)                                                                                                          # low cloud instead of stars
    for _ in range(26): x, y = p.r.uniform(0, 128), p.r.uniform(0, 128); [p.oval(x + a, y + b, 22, 7, ['#8c8c8c', '#6c6c6c', '#808080'][p.r.integers(3)], .4) for a in (-128, 0, 128) for b in (-128, 0, 128)]
    P.add('stars', p)
    p = Pt(seed=146)                                                                                                                         # Biscuit
    p.rect(0, 0, 128, 128, '#e8882c')
    def cat(ox, oy, eye, mouth):
        p.rect(ox, oy, 64, 64, '#e8882c'); [p.line([(ox + 32 + a, oy + 2), (ox + 32 + a * .7, oy + 16)], 3.4, '#b85a14') for a in (-11, 0, 11)]; [p.line([(ox + 32 + s * 31, oy + y), (ox + 32 + s * 20, oy + y + 2)], 3, '#b85a14') for s in (-1, 1) for y in (30, 40)]
        p.oval(ox + 24, oy + 44, 10, 9, '#fff0d8'); p.oval(ox + 40, oy + 44, 10, 9, '#fff0d8'); p.oval(ox + 32, oy + 53, 9, 6, '#fff0d8')
        for s in (-1, 1):
            x, y = ox + 32 + s * 13, oy + 29
            if eye == 0: p.line([(x - 6, y), (x, y + 3), (x + 6, y)], 2, '#4a2408')
            else: p.oval(x, y, 7.5, 7 if eye == 2 else 5, '#d8e860'); p.oval(x, y, 1.6 if eye == 2 else 3, 6 if eye == 2 else 4.6, '#101008')
            if eye == 2: p.line([(x - s * 8, y - 3), (x + s * 7, y - 9)], 3, '#8a3c08')
        p.poly([(ox + 28, oy + 37), (ox + 36, oy + 37), (ox + 32, oy + 41)], '#e0607c')
        if mouth: p.oval(ox + 32, oy + 51, 9, 8, '#5a1418'); [p.poly([(ox + 32 + a - 1.8, oy + 44), (ox + 32 + a + 1.8, oy + 44), (ox + 32 + a, oy + 50)], '#ffffff') for a in (-5, 5)]; p.oval(ox + 32, oy + 55, 4, 2.6, '#e87888')
        else: p.line([(ox + 25, oy + 45), (ox + 32, oy + 42), (ox + 39, oy + 45)], 1.4, '#7a4420')
    cat(0, 0, 0, 0); cat(64, 0, 1, 0); cat(0, 64, 2, 1)
    p.rect(64, 64, 64, 64, '#e8882c'); [p.line([(64 + i * 11, 64), (68 + i * 11, 128)], 4, '#b85a14') for i in range(6)]; P.add('biscuit', p, quarters=True)


# ================================================================ faces: 64 x 64 each, four moods a page: as usual, talking, eyes shut, loud
def face(P, name, skin, eye='#3a2414', white='#f8f4ec', lid=.2, ry=6.2, rx=7.4, ex=13, brow='#4a2c1c', bw=2.6, by=20, slant=0.0, mouth=0.0, lips='#a8584c', mw=9, extra=None, under=0.0, cheek='#e07860', iris=3.4):
    """lid: how far the upper lid hangs. slant: brows down in the middle. mouth: corners up or down. extra(p, ox, oy, mood) paints over it."""
    p = Pt(seed=sum(map(ord, name))); S = rgb(skin)
    for m in range(4):
        ox, oy = m % 2 * 64, m // 2 * 64; q = Pt(64, 64, base=skin); q.r = p.r
        q.rect(0, 0, 5, 64, S * .8, .7); q.rect(59, 0, 5, 64, S * .8, .7); q.rect(0, 57, 64, 7, S * .8, .6)
        for s in (-1, 1): q.oval(32 + s * 18, 42, 8, 5.4, cheek, .28)
        for s in (-1, 1):
            x, y = 32 + s * ex, 31; r = ry * (1.25 if m == 3 else 1)
            q.oval(x, y, rx + 1.8, r + 2, S * .74, .7)
            if under: q.oval(x, y + r + 2, rx, 3, S * .66, under)
            if m == 2: q.oval(x, y, rx, r, S * .9); q.line([(x - rx, y + 1), (x, y + r * .75), (x + rx, y + 1)], 2, '#2a1610')
            else:
                q.oval(x, y, rx, r, white); q.oval(x - s * .6, y + (.4 if m != 3 else 0), iris, iris * 1.15, eye); q.oval(x - s * .6, y + .4, iris * .5, iris * .6, '#0c0808'); q.oval(x - s * .6 - 1.1, y - 1.3, 1.1, 1.1, '#ffffff')
                l = 0 if m == 3 else lid; h = 2 * r * l
                if l: q.fill((((q.X - x) / (rx + .6)) ** 2 + ((q.Y - y) / (r + .6)) ** 2 <= 1) & (q.Y < y - r + h), S * .84)
                yy = y - r + h; w = rx * math.sqrt(max(.1, 1 - ((yy - y) / r) ** 2)); q.line([(x - w - 1, yy + .8), (x, yy - (.6 if l < .2 else 0)), (x + w + 1, yy + .8)], 1.9, '#2a1610')
            u = -4 if m == 3 else 0; q.line([(x - s * 7.5, by + u + slant * 4), (x, by + u - 1.4), (x + s * 8, by + u + 1 - slant * 2)], bw, brow)
        q.line([(34, 34), (36, 41), (32, 43)], 1.4, S * .68)
        if m == 1: q.oval(32, 51, mw * .66, 4.2, '#4a1418'); q.rect(32 - mw * .4, 47.4, mw * .8, 1.7, '#f8f0e0'); q.oval(32, 53.6, mw * .35, 1.5, '#c85a5c')
        elif m == 3: q.oval(32, 51, mw * .9, 7.4, '#4a1418'); q.rect(32 - mw * .55, 44.6, mw * 1.1, 2.4, '#f8f0e0'); q.oval(32, 55.4, mw * .5, 2.6, '#c85a5c')
        else: q.line([(32 - mw, 51 - mouth * 3), (32, 51 + mouth * 1.4), (32 + mw, 51 - mouth * 3)], 1.9, lips); q.line([(28, 55), (36, 55)], 1.2, S * .78)
        if extra: extra(q, m)
        sl = np.s_[oy * SS:(oy + 64) * SS, ox * SS:(ox + 64) * SS]; p.c[sl] = q.c; p.a[sl] = 1
    P.add('face_' + name, p, quarters=True)


SKIN = dict(you='#e6b088', bell='#e8c4a8', dennis='#d4946c', rick='#e09a7c', terry='#c48a62', paul='#f0c09c', graham='#d8b8a0', mel='#96603e')


def faces(P):
    face(P, 'you', SKIN['you'], eye='#4a6a4c', lid=.42, brow='#5a3420', mouth=-.05, mw=6.5, under=.25)
    def bell(q, m):
        for s in (-1, 1): q.line([(32 + s * 27, 44), (32 + s * 21, 50), (32 + s * 19, 56)], 1.2, '#b88468')
        q.line([(24, 9), (40, 9)], 1.1, '#c89880'); q.line([(26, 5), (38, 5)], 1.1, '#c89880')
    face(P, 'bell', SKIN['bell'], eye='#4878a8', ry=9, rx=9.4, ex=14, iris=4.4, lid=.08, brow='#b0a8b0', bw=1.8, by=13, mouth=-.2, lips='#c0485c', mw=7, extra=bell)
    def tash(col, w=13, y=46.5, h=3.6):
        def f(q, m):
            u = -1.5 if m == 3 else 0; q.oval(32 - w * .45, y + u, w * .6, h, col, rot=-.18); q.oval(32 + w * .45, y + u, w * .6, h, col, rot=.18)
        return f
    def dennis(q, m): tash('#6c6058')(q, m); q.oval(47, 12, 5, 2, '#5a5a5a', .5); q.oval(16, 50, 4, 2, '#5a5a5a', .5)
    face(P, 'dennis', SKIN['dennis'], eye='#4a3420', lid=.34, brow='#6c6058', bw=3.2, mouth=0, under=.4, extra=dennis)
    def rick(q, m):
        q.fill((q.Y > 44) & (((q.X - 32) / 9) ** 2 + ((q.Y - 51) / 5) ** 2 > 1), '#d8d0c8', .42); q.oval(32, 40, 5.5, 4.4, '#d8604c', .6)
    face(P, 'rick', SKIN['rick'], eye='#3c6890', lid=.16, brow='#e8e4dc', bw=3.6, by=19, mouth=.5, extra=rick, cheek='#d84c3c')
    face(P, 'terry', SKIN['terry'], eye='#3a2414', lid=.26, brow='#1c1414', bw=3.4, slant=.6, mouth=-.6, extra=tash('#1c1414', 11, 46, 2.6))
    def paul(q, m):
        for x, y in ((17, 40), (21, 43), (14, 44), (47, 40), (43, 43), (50, 44)): q.oval(x, y, 1, 1, '#b87048')
    face(P, 'paul', SKIN['paul'], eye='#3a5a80', lid=.12, ry=7.4, rx=7.8, brow='#a85c28', bw=2.8, by=20, slant=.9, mouth=-.35, mw=5.5, extra=paul)
    def graham(q, m):
        for x, y, l in ((10, 6, 20), (50, 2, 30), (25, 50, 9), (40, 10, 12)): q.rect(x, y, 1.3, l, '#ffffff', .5); q.oval(x + .6, y + l, 1.6, 2.2, '#e8f4ff', .8)
        for x, l in ((14, 13), (22, 9), (30, 12), (42, 8), (49, 14)): q.line([(x, 0), (x + 1.5, l)], 3, '#2c2220')
    face(P, 'graham', SKIN['graham'], eye='#5a5a5a', lid=.3, brow='#2c2220', slant=-.8, mouth=-.45, under=.6, extra=graham, cheek='#a87878')
    def mel(q, m): q.oval(51, 47, 1.3, 1.3, '#e8d060')
    face(P, 'mel', SKIN['mel'], eye='#2c1810', lid=.44, brow='#20140e', bw=3, mouth=.55, mw=8.5, lips='#5c2c24', extra=mel)


# ================================================================ clothes: top (round once, front in the middle) | legs | sleeve | back or second cloth
def clothes(P):
    def page(name, top, legs, sleeve, other):
        p = Pt(seed=sum(map(ord, name)) + 7)
        for i, f in enumerate((top, legs, sleeve, other)):
            q = Pt(64, 64, base='#ffffff'); q.r = p.r; f(q); ox, oy = i % 2 * 64, i // 2 * 64; sl = np.s_[oy * SS:(oy + 64) * SS, ox * SS:(ox + 64) * SS]; p.c[sl] = q.c; p.a[sl] = 1
        P.add('wear_' + name, p, quarters=True)
    def plain(col, folds=5, dark=.78):
        def f(q):
            q.rect(0, 0, 64, 64, col)
            for _ in range(folds): x, y = q.r.uniform(0, 64), q.r.uniform(20, 60); q.line([(x, y), (x + q.r.uniform(-7, 7), y + q.r.uniform(6, 18))], 2.4, rgb(col) * dark, .7)
            q.rect(0, 60, 64, 4, rgb(col) * dark)
        return f
    def shirt(q):
        plain('#efe6cc', 9)(q); q.rect(0, 0, 64, 4, '#d8623c'); q.oval(32, 21, 9.5, 8, '#f0a838'); [q.line([(32 + 11 * math.cos(a), 21 + 9.5 * math.sin(a)), (32 + 15 * math.cos(a), 21 + 13 * math.sin(a))], 2, '#f0a838') for a in np.linspace(0, 6.28, 9)[:-1]]
        q.oval(29, 19, 1.3, 1.8, '#4a3020'); q.oval(35, 19, 1.3, 1.8, '#4a3020'); q.line([(28, 23), (32, 26), (36, 23)], 1.4, '#4a3020'); q.mid(32.5, 36, 'FUN', '#2c6a98', 1, True); q.mid(32.5, 45, 'RUN 94', '#2c6a98'); q.oval(20, 52, 6, 4, '#d8ccb0', .7)
    def shorts(q): plain('#3c5c94', 5)(q); q.rect(14, 0, 3, 64, '#e8e4dc'); q.rect(47, 0, 3, 64, '#e8e4dc')
    page('you', shirt, shorts, lambda q: (plain('#efe6cc', 4)(q), q.rect(0, 56, 64, 8, '#d8623c')), plain('#efe6cc'))
    def floral(q):
        q.rect(0, 0, 64, 64, '#e8b8c8')
        for j in range(5):
            for i in range(5):
                x, y = i * 13 + (j % 2) * 6 + 3, j * 13 + 6; c = ['#d04c78', '#7a5cc0', '#e8843c'][(i + j) % 3]; [q.oval(x + 3 * math.cos(a), y + 3 * math.sin(a), 2.1, 2.1, c) for a in np.linspace(0, 6.28, 6)[:-1]]; q.oval(x, y, 1.6, 1.6, '#fff0a0'); q.oval(x + 6, y + 6, 2.2, 1.1, '#5c9c60', rot=.8)
    def lace(q): floral(q); q.rect(0, 0, 64, 7, '#fff4f4'); [q.oval(x, 7, 2.6, 2.4, '#fff4f4') for x in range(2, 64, 5)]; [q.oval(32, y, 1.4, 1.4, '#ffffff') for y in (14, 22, 30)]
    page('bell', lace, floral, floral, plain('#e87a98'))
    def overall(q):
        plain('#37588c', 7)(q); q.rect(31, 0, 2, 58, '#20365c'); q.rect(12, 10, 13, 9, '#2c4874'); q.rect(35, 9, 11, 7, '#f4f0e0'); q.rect(37, 11.4, 7, 1.6, '#a02c24'); q.rect(0, 44, 64, 5, '#4c3420'); q.rect(28, 43.4, 8, 6, '#c8a850'); q.oval(20, 34, 6, 4, '#24385c'); q.oval(46, 54, 5, 5, '#24385c', .8); q.poly([(24, 0), (40, 0), (32, 9)], '#d8d4c8')
    page('dennis', overall, plain('#37588c', 8), plain('#37588c', 4), plain('#4c3420'))
    page('rick', lambda q: (plain('#2f62b0', 10, .7)(q), [q.line([(a, 0), (a + 4, 60)], 1.6, '#7aa4e0', .7) for a in (6, 21, 40, 55)], q.mid(33, 14, 'BASS', '#ffe060'), q.mid(33, 23, 'PRO', '#ffe060')), plain('#6c5a44', 9), plain('#2f62b0', 5, .7), plain('#40464c'))
    def polo(q): plain('#2e8c5c', 5)(q); [q.rect(0, y, 64, 3, '#e8ecd8') for y in (18, 27)]; q.poly([(22, 0), (42, 0), (32, 11)], '#f0f0e4'); q.poly([(26, 0), (38, 0), (32, 8)], SKIN['terry']); q.rect(0, 47, 64, 5, '#2c1c14'); q.rect(28, 46, 8, 7, '#d8c068'); q.rect(0, 52, 64, 12, '#b8a880')
    page('terry', polo, plain('#b8a880', 7), lambda q: (plain('#2e8c5c', 3)(q), q.rect(0, 54, 64, 5, '#e8ecd8')), plain('#5c3c28'))
    def mac(q): plain('#f4c020', 7, .8)(q); q.rect(30, 0, 4, 64, '#c88c10'); [q.oval(28, y, 2.2, 2.2, '#5c4a28') for y in (12, 27, 42)]; q.rect(10, 40, 12, 10, '#d8a014'); q.rect(42, 40, 12, 10, '#d8a014'); q.rect(0, 60, 64, 4, '#e8ecec')
    page('paul', mac, plain('#3c4c74', 4), lambda q: (plain('#f4c020', 4, .8)(q), q.rect(0, 57, 64, 7, '#e8ecec')), plain('#d03828', 3))
    def suit(q):
        plain('#4a5468', 10, .7)(q); q.poly([(20, 0), (44, 0), (32, 30)], '#e8ecf0'); q.poly([(30, 2), (34, 2), (36, 24), (32, 29), (28, 24)], '#a02838'); q.line([(20, 0), (32, 32), (32, 62)], 2, '#2c3444'); q.line([(44, 0), (32, 32)], 2, '#2c3444'); q.oval(35, 40, 1.6, 1.6, '#1c2230'); q.oval(35, 50, 1.6, 1.6, '#1c2230'); q.drip(0, 0, 64, 50, '#7c8aa4', 14, .5)
    page('graham', suit, plain('#3e4758', 9, .7), lambda q: (plain('#4a5468', 6, .7)(q), q.rect(0, 58, 64, 6, '#e8ecf0')), plain('#201c20'))
    def vest(q): plain('#f0d880', 4)(q); q.rect(0, 0, 28, 64, '#12904a'); q.rect(36, 0, 28, 64, '#12904a'); q.rect(27, 0, 1.6, 64, '#0a5a2c'); q.rect(36, 0, 1.6, 64, '#0a5a2c'); q.rect(38, 15, 9, 7, '#ffffff'); q.rect(39.5, 17.6, 6, 1.6, '#e02a24'); q.rect(0, 58, 64, 6, '#e02a24')
    page('mel', vest, plain('#38302c', 5), plain('#f0d880', 3), plain('#d8d8d8'))


def kitchen(P):
    p = Pt(seed=160)
    p.rect(0, 0, 64, 64, '#a8a07c')                                                                    # wall tiles, one of them flowery
    for i in range(4):
        for j in range(4): x, y = i * 16, j * 16; p.rect(x + .7, y + .7, 14.6, 14.6, ['#e4dcb4', '#dcd2a8', '#ece4c0'][(i * 3 + j * 5) % 3]); p.rect(x + 2, y + 2, 9, 1.2, '#f8f4dc')
    p.oval(24, 40, 4, 4, '#d87848'); p.oval(24, 40, 1.5, 1.5, '#f0d860'); p.line([(24, 44), (22, 47)], 1.4, '#688848'); p.line([(48, 0), (52, 9), (49, 16)], .8, '#8c8464')
    p.rect(64, 0, 64, 64, '#6c9088'); p.rect(66, 2, 60, 60, '#7ca49a'); p.rect(71, 8, 50, 48, '#5c8078'); p.rect(72, 9, 49, 47, '#88b0a4'); p.oval(118, 46, 3, 3, '#e8d490'); p.speck(64, 0, 64, 64, ['#6c9088', '#90b8ac'], 24, 1.2); p.oval(76, 52, 5, 2, '#a88850', .5)      # a cupboard door
    p.rect(0, 64, 64, 64, '#d8d4c4'); p.rect(0, 64, 64, 2, '#f8f4e8'); p.rect(0, 66, 2, 62, '#f0ece0'); p.speck(0, 64, 64, 64, ['#ccc8b4', '#e4e0d0'], 26, 1.6)            # the fridge door and what is stuck to it
    p.rect(15, 76, 34, 27, '#fff080'); p.rect(15, 76, 34, 4, '#f0d850'); p.mid(32, 82, 'BUY', '#2840a0'); p.mid(32, 92, 'FOOD', '#2840a0'); p.oval(32, 76, 2.4, 2.4, '#d83028'); p.rect(8, 108, 18, 14, '#ffffff'); p.rect(10, 110, 14, 4, '#e05030'); p.oval(45, 114, 5, 4, '#58b048'); p.oval(45, 110, 1.6, 2, '#58b048')
    p.rect(64, 64, 64, 64, '#f4f0e0'); p.rect(64, 64, 64, 14, '#c83028'); p.mid(96, 67, 'JUNE', '#ffffff')                                    # a calendar nobody has turned
    for i in range(6):
        for j in range(4): p.rect(68 + i * 10, 82 + j * 11, 8, 9, '#dcd4bc'); p.rect(70 + i * 10, 84 + j * 11, 3, 3, '#706850')
    p.line([(88, 93), (96, 102)], 1.6, '#d83028'); p.line([(96, 93), (88, 102)], 1.6, '#d83028'); P.add('kitchen', p, quarters=True)


def _one(name):
    from lib import Pages
    Q = Pages(); globals()[name](Q); return list(Q.name), Q.list


def paint(P):
    """Each group in a process of its own; kept in data/.pages until this file or the painter changes."""
    import hashlib, multiprocessing as mp, os, pickle
    import lib
    key = hashlib.sha1(b''.join(open(f, 'rb').read() for f in (__file__, lib.__file__))).hexdigest(); store = 'data/.pages'
    try: k, groups = pickle.load(open(store, 'rb'))
    except Exception: k = None
    if k != key:
        with mp.get_context('fork').Pool(min(6, os.cpu_count() or 1)) as pool: groups = pool.map(_one, ['faces', 'clothes', 'things', 'tower', 'fronts', 'street', 'mart', 'kitchen'], chunksize=1)
        os.makedirs('data', exist_ok=True); pickle.dump((key, groups), open(store, 'wb'))
    for names, pages in groups:
        for n, g in zip(names, pages): P.name[n] = len(P.list); P.list.append(g)
