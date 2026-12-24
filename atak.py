"""T129 ATAK Faz-2 taarruz helikopteri - 1:72 basilabilir maket.
Olculer: ana rotor capi 11.90 m, yukseklik 3.40 m (TUSAS). Gerisi Wikimedia Commons fotograflarindan oranlandi.
s: burun kamerasinin on yuzunden geriye metre, y: sola metre, z: yerden metre.
Calistirma: python atak.py <klasor>"""
import os, sys
import numpy as np
from ortak import *

S = 1000.0 / 72.0
X = lambda s: -s * S
P = lambda s, y, z: np.array([-s*S, y*S, z*S])
I = np.eye(3)
Rx, Ry = (lambda a: rot((1, 0, 0), a)), (lambda a: rot((0, 1, 0), a))


def kutu(s0, s1, y0, y1, z0, z1):
    return box(P(s0, y0, z0), P(s1, y1, z1))


def yan_prizma(pts, y0, y1):
    """yandan gorunus (s,z) poligonu, y0..y1 (m) kalinliginda"""
    return prism_xz([(X(s), z*S) for s, z in pts], y0*S, y1*S)


def ust_prizma(pts, z0, z1):
    return prism_xy([(X(s), y*S) for s, y in pts], z0*S, z1*S)


def cub(a, b, r, seg=20):
    """iki nokta (s,y,z) arasi yuvarlak cubuk, r mm"""
    return cyl(P(*a), P(*b), r, r, seg)


def cizgi(pts, en=0.45):
    kare = lambda p: CrossSection.square([en, en]).translate([p[0] - en/2, p[1] - en/2])
    c = [CrossSection.batch_hull([kare(a), kare(b)]) for a, b in zip(pts, pts[1:])]
    out = c[0]
    for q in c[1:]:
        out = out + q
    return out


def yan_cizgi(pts, en=0.45):
    """yandan izdusum cizgisi (s,z), iki yuze birden"""
    return cizgi([(X(s), z*S) for s, z in pts], en).extrude(80).rotate([90, 0, 0]).translate([0, 40, 0])


def oyuk(m, kesici, d=0.3):
    """kesici izdusumunun m yuzeyinde d derinlikte oluk/cukur acar (yanlardan)"""
    kabuk = union([m - m.translate([0, k*d, 0]) for k in (1, -1)])
    return m - (kabuk ^ kesici)


# ------------------------------------------------------------ govde
#      s      yari_en z_alt  z_ust  us
ST = [(0.42, .17, 1.22, 1.68, 2.2), (0.80, .31, 1.00, 1.80, 2.6), (1.50, .43, 0.80, 1.74, 3.0),
      (2.50, .50, 0.73, 1.83, 3.2), (4.00, .55, 0.70, 2.05, 3.2), (5.50, .55, 0.70, 2.15, 3.0),
      (6.80, .50, 0.73, 2.05, 2.8), (8.00, .38, 0.84, 1.76, 2.4), (9.50, .27, 0.92, 1.60, 2.3),
      (11.00, .22, 0.96, 1.50, 2.3), (12.30, .16, 1.02, 1.44, 2.2), (12.90, .07, 1.12, 1.34, 2.0)]


def loft(tablo, n=170, seg=72):
    return govde([(X(s), w*S, a*S, b*S, e) for s, w, a, b, e in tablo], n, seg)


GOV = loft(ST)


# ------------------------------------------------------------ kokpit: duz camli, cerceveli
def duzlem_y(a, b, c, d):
    """d noktasini a,b,c duzlemine y'sini degistirerek oturtur"""
    a, b, c, d = map(np.array, (a, b, c, d))
    n = np.cross(b - a, c - a)
    d = d.astype(float)
    d[1] = a[1] - (n[0]*(d[0] - a[0]) + n[2]*(d[2] - a[2]))/n[1]
    return tuple(d)


N = (0.93, .24, 1.80)
T1 = (1.78, .27, 2.25)
T2 = (2.78, .29, 2.46)
A = (1.10, .47, 1.58)
B = (2.76, .53, 1.80)
T1 = duzlem_y(A, B, T2, T1)
F1, F2, F3 = T2, (3.55, .30, 2.87), (4.52, .31, 2.87)
E = (2.80, .54, 1.90)
GK = (4.55, .57, 2.10)
F2 = duzlem_y(E, GK, F3, F2)
AYNA = lambda p: (p[0], -p[1], p[2])


def govde_nokta(pts):
    return hull_pts([P(*q) for p in pts for q in (p, AYNA(p))])


ON_K = govde_nokta([N, T1, T2, A, B, (0.93, .18, 1.35), (1.15, .42, 1.35), (2.76, .48, 1.35)])
ARKA_K = govde_nokta([F1, F2, F3, E, GK, (4.80, .25, 2.70), (2.78, .50, 1.40), (4.80, .52, 1.40)])
CAMLAR, CERCEVE_ON, CERCEVE_ARKA = [], [], []


def pano(koseler, fw, derin, liste, cerceve=None, kabart=None):
    """koseler: (s,y,z). Kose yuvarlatip cami 'derin' mm iceri gomer; kabart verilirse cerceve cikintisi eklenir."""
    q = np.array([P(*p) for p in koseler])
    n = sum(np.cross(q[i], q[(i + 1) % len(q)]) for i in range(len(q)))
    n /= np.linalg.norm(n)
    merkez = q.mean(0)
    disa = np.array([0, np.sign(merkez[1]), 0]) + [0, 0, .5]
    if n @ disa < 0:
        n = -n
    u = q[1] - q[0]; u -= n*(u @ n); u /= np.linalg.norm(u)
    v = np.cross(n, u)
    M = mat(np.column_stack([u, v, n]), merkez)
    d2 = cs([((p - merkez) @ u, (p - merkez) @ v) for p in q])
    ic = d2.offset(-fw - .5, JoinType.Miter, 3.0).offset(.5, JoinType.Round, 2.0, 24)
    # cukur kenari 45 derece: yarim govde baskisinda cerceve bosta kalmaz
    dip = ic.offset(-derin, JoinType.Round, 2.0, 24)
    agiz = ic.offset(.5, JoinType.Round, 2.0, 24)
    kes = xf(hull(dip.extrude(.01).translate([0, 0, -derin]), agiz.extrude(.01).translate([0, 0, .5]))
             + agiz.extrude(2.05).translate([0, 0, .5]), M)
    liste.append((kes, xf(ic.extrude(2.4).translate([0, 0, -derin - 0.5]), M)))
    if cerceve is not None:
        cerceve.append(xf(ic.offset(1.0, JoinType.Round, 2.0, 24).extrude(2.0).translate([0, 0, -1.2]), M))
    if kabart is not None:
        dis = ic.offset(.95, JoinType.Round, 2.0, 24)
        kabart.append(xf(hull(dis.extrude(.01).translate([0, 0, -.5]), dis.extrude(.01),
                              dis.offset(-.2, JoinType.Round, 2.0, 24).extrude(.01).translate([0, 0, .35])), M))


def duzlemde(a, b, c, pts, k):
    """(s,z) kose listesini a,b,c duzlemine yerlestirir"""
    return [(s, k*duzlem_y(a, b, c, (s, 0, z))[1], z) for s, z in pts]


CAM_ON = [(1.22, 1.66), (1.80, 2.18), (2.48, 2.34), (2.68, 2.23), (2.68, 1.87), (2.44, 1.81)]
CAM_ARKA = [(2.96, 2.00), (3.95, 2.08), (4.36, 2.28), (4.44, 2.60), (4.25, 2.80), (3.64, 2.80), (3.34, 2.54)]
KABART = []
sim = lambda a, b: [a, AYNA(a), AYNA(b), b]
pano(sim(N, T1), 0.65, 0.45, CAMLAR, CERCEVE_ON, KABART)          # on cam
pano(sim(T1, T2), 0.55, 0.45, CAMLAR, CERCEVE_ON, KABART)         # on tavan
pano(sim(F1, F2), 0.60, 0.45, CAMLAR, CERCEVE_ARKA, KABART)       # arka on cam
pano(sim(F2, F3), 0.55, 0.45, CAMLAR, CERCEVE_ARKA, KABART)       # arka tavan
for k in (1, -1):
    pano(duzlemde(A, B, T2, CAM_ON, k), 0, 0.45, CAMLAR, CERCEVE_ON, KABART)
    pano(duzlemde(E, GK, F3, CAM_ARKA, k), 0, 0.45, CAMLAR, CERCEVE_ARKA, KABART)

KOKPIT = ON_K + ARKA_K + union(KABART)
for kes, _ in CAMLAR:
    KOKPIT = KOKPIT - kes


def silecek(a, b, y):
    """a-b egimli on camda silecek izi; 0.4 mm kabartisi basilamadigi icin yalniz boya"""
    p = lambda f: np.array([a[0] + (b[0] - a[0])*f, y*(1 - .35*f), a[2] + (b[2] - a[2])*f])
    return hull_pts([P(*p(f)) + np.array([0, e, d]) for f in (.02, .72) for e in (-.3, .3) for d in (-.9, .2)])


SILECEK = silecek(N, T1, .12) + silecek(N, T1, -.12) + silecek(F1, F2, .13) + silecek(F1, F2, -.13)

# yan yanaklar: burundaki muhimmat kanalindan kanat kokune yukselen cikinti
def yanak(k):
    st = [(0.95, .30, 1.22, 1.42), (1.35, .55, 1.25, 1.48), (2.20, .66, 1.30, 1.55), (2.90, .68, 1.40, 1.70),
          (3.60, .66, 1.58, 1.88), (4.60, .645, 1.55, 1.84), (5.80, .62, 1.52, 1.78), (6.60, .45, 1.55, 1.70)]
    halka = [[P(s, 0, z0 - .12), P(s, k*(w - .10), z0), P(s, k*w, z0 + .06), P(s, k*w, z1 - .06), P(s, k*(w - .10), z1),
              P(s, 0, z1)] for s, w, z0, z1 in st]
    return union([hull_pts(a + b) for a, b in zip(halka, halka[1:])])


YANAK = yanak(1) + yanak(-1)


def serit_yolu(st, pah=.05):
    """(s, dis_y, z_alt, z_ust): ortadan sol yana dolu kanal"""
    halka = [[P(s, 0, z0 - .06), P(s, w - pah, z0), P(s, w, z0 + pah), P(s, w, z1 - pah), P(s, w - pah, z1),
              P(s, 0, z1)] for s, w, z0, z1 in st]
    return union([hull_pts(a + b) for a, b in zip(halka, halka[1:])])


KANAL = serit_yolu([(1.55, .64, 1.14, 1.38), (2.20, .84, 1.16, 1.40), (2.90, .89, 1.23, 1.47), (3.35, .89, 1.39, 1.65),
                    (3.75, .86, 1.60, 1.84), (4.20, .80, 1.65, 1.87), (4.58, .66, 1.66, 1.84)])
# kanalin altindaki destek dudagi: yandan bakista golge cizgisi verir
KANAL = KANAL + serit_yolu([(1.70, .66, 1.08, 1.20), (2.20, .74, 1.09, 1.21), (2.90, .77, 1.16, 1.28),
                            (3.35, .77, 1.31, 1.45), (3.75, .72, 1.52, 1.66)], .03)

# rotor kaidesi (sanziman kaportasi)
KAIDE = hull_pts([P(s, k*w, z) for s, w, z in ((4.45, .30, 2.05), (4.75, .26, 2.88), (5.55, .26, 2.92),
                                              (6.20, .28, 2.55), (7.40, .14, 2.15), (7.60, .12, 1.75), (4.45, .34, 1.7))
                  for k in (1, -1)])

# ------------------------------------------------------------ motorlar
MY, MZ = .74, 2.26


CIKIS_S, CIKIS_Y, EGIM = 8.18, .95, .38       # egzoz agzi disa donuk


def kesit(s, a, b, y, k, egim=0.0, us=2.0, n=48):
    out = []
    for f in np.linspace(0, 2*np.pi, n, endpoint=False):
        c, d = np.cos(f), np.sin(f)
        dy = a*np.sign(c)*abs(c)**(2/us)
        out.append(P(s - egim*dy, k*(y + dy), MZ + b*np.sign(d)*abs(d)**(2/us)))
    return out


def motor(k):
    #      s     yari_en yari_yuk  y     us
    st = [(5.05, .40, .40, MY, 2), (5.20, .44, .44, MY, 2), (5.95, .44, .44, MY, 2), (6.55, .42, .39, MY, 2.3),
          (7.05, .39, .31, .79, 2.8), (7.60, .34, .27, .86, 2.8)]
    dis = union([hull_pts(kesit(a[0], a[1], a[2], a[3], k, 0, a[4]) + kesit(b[0], b[1], b[2], b[3], k, 0, b[4]))
                 for a, b in zip(st, st[1:])])
    agiz = (CIKIS_S, .30, .27, CIKIS_Y)
    dis = dis + hull_pts(kesit(7.60, .34, .27, .86, k, 0, 2.8) + kesit(agiz[0], agiz[1], agiz[2], agiz[3], k, EGIM, 2.4))
    dis = dis + hull_pts(kesit(CIKIS_S - .12, .315, .285, CIKIS_Y - .02, k, EGIM, 2.4)
                         + kesit(CIKIS_S, .325, .295, CIKIS_Y, k, EGIM, 2.4))
    # merkeze dolgu: yarim govde baskisinda motorun alti bosta kalmasin
    orta = lambda s, b, a, y, us: kesit(s, a, b, y, k, 0, us) + kesit(s, a, b*.55, 0, 1, 0, us)
    ic = union([hull_pts(orta(a[0], a[2], a[1], a[3], a[4]) + orta(b[0], b[2], b[1], b[3], b[4]))
                for a, b in zip(st, st[1:])])
    ic = ic + hull_pts(orta(7.60, .27, .34, .86, 2.8) + kesit(CIKIS_S - .1, .30, .27, CIKIS_Y, k, EGIM, 2.4)
                       + kesit(CIKIS_S - .3, .2, .10, 0, 1))
    return dis + ic


MOTOR = motor(1) + motor(-1)


def motor_oyuk(k, ek=0.0):
    c = lambda s0, s1, r: cub((s0, k*MY, MZ), (s1, k*MY, MZ), r*S, 40)
    giris = c(4.8, 5.23 + ek/S, .30 + ek/S) - c(4.9, 5.6, .13 - ek/S)       # halka giris agzi, ortada gobek
    e = ek/S
    egzoz = hull_pts(kesit(7.72, .17 + e, .16 + e, .86, k) + kesit(CIKIS_S + e, .235 + e, .205 + e, CIKIS_Y, k, EGIM, 2.4)
                     + kesit(CIKIS_S + .2, .25 + e, .22 + e, CIKIS_Y + .03, k, EGIM, 2.4))
    return giris + egzoz


MOTOR_OYUK = motor_oyuk(1) + motor_oyuk(-1)
# agiz fotograftaki gibi butunuyle koyu: ortadaki gobek de boyanir
MOTOR_KARA = (motor_oyuk(1, .3) + motor_oyuk(-1, .3)
              + union([cub((4.9, k*MY, MZ), (5.6, k*MY, MZ), .16*S, 40) for k in (1, -1)]))
AGIZ_DUDAK = union([cub((5.02, k*MY, MZ), (5.34, k*MY, MZ), .43*S + .1, 40) - cub((4.9, k*MY, MZ), (5.5, k*MY, MZ), .28*S, 40)
                    for k in (1, -1)])
EGZOZ_BOYA = union([kutu(7.02, 8.6, k*.40, k*1.35, MZ - .34, MZ + .34) for k in (1, -1)])


def panjur(k):
    """motor kaportasi yan havalandirma yariklari"""
    out = Manifold()
    for i in range(5):
        s = 5.75 + i*.16
        out = out + kutu(s, s + .06, k*(MY + .30), k*(MY + .9), MZ - .10, MZ + .20)
    for s in (6.85, 7.0):
        out = out + kutu(s, s + .05, k*(MY + .24), k*(MY + .9), MZ - .12, MZ + .12)
    return out


# ------------------------------------------------------------ burun: kamera tareti
TS, TZ, TR = .39, 1.72, .33
ON = .15                                      # duz on kapak
TARET = ball(P(TS, 0, TZ), TR*S, 72) ^ kutu(ON, 1.2, -.30, .30, 0, 3)
# yuvarlak yuva: kure buna oturur
TARET = TARET + cyl(P(TS + .02, 0, 1.28), P(TS + .02, 0, 1.52), .22*S, .27*S, 56)
TARET = TARET + hull(cyl(P(TS + .08, 0, 1.30), P(TS + .08, 0, 1.55), .21*S, .25*S, 48),
                     kutu(.85, 1.10, -.22, .22, 1.30, 1.55))
# on yuz pencereleri (y, z, r): altta buyuk, ustte iki kucuk
PENCERE = ((0.0, TZ - .08, .11), (-.09, TZ + .11, .055), (.098, TZ + .11, .05))


def pencere(ek, d):
    return union([cub((ON - .1, y, z), (ON + d, y, z), (r + ek)*S, 48) for y, z, r in PENCERE])


TARET_OYUK = pencere(0, .045)
# yan yuzlerde yuvarlak kapak izi
for k in (1, -1):
    TARET_OYUK = TARET_OYUK + (cub((TS + .03, k*.28, TZ), (TS + .03, k*.45, TZ), .18*S, 48)
                               - cub((TS + .03, k*.25, TZ), (TS + .03, k*.5, TZ), .18*S - .45, 48))
# boyun: taret altinda govde burnu
BOYUN = hull(kutu(.22, .9, -.20, .20, 1.22, 1.36), kutu(.50, 1.2, -.27, .27, 1.02, 1.40))

# ------------------------------------------------------------ burun alti top
TOP = cyl(P(.58, 0, .70), P(.58, 0, 1.15), .20*S, .24*S, 40)                  # taret mili
TOP = TOP + hull(kutu(.12, .80, -.17, .17, .66, .90), kutu(.30, .68, -.20, .20, .60, .96))
TOP = TOP + kutu(.62, .84, -.13, .13, .42, .70) + kutu(.36, .60, -.09, .09, .55, .70)
for z in (.80, .665):                                                          # namlular
    TOP = TOP + cub((.3, 0, z), (-.90, 0, z), .62, 20)
for s, r in ((-.90, .95), (-.42, .85), (-.05, .85)):                           # namlu bilezikleri
    TOP = TOP + hull(cub((s, 0, .665), (s + .07, 0, .665), r), cub((s, 0, .80), (s + .07, 0, .80), r))
TOP = TOP + yan_prizma([(.14, .66), (-.38, .58), (-.38, .53), (.3, .56)], -.05, .05)   # namlu alti destek
# hortum halkasi
TOP = TOP + (yan_prizma([(.80, .55), (1.02, .55), (1.02, 1.02), (.80, 1.02)], -.04, .04)
             - yan_prizma([(.86, .62), (.96, .62), (.96, 1.0), (.86, 1.0)], -1, 1))
# korukli muhimmat besleme olugu: sol yandan tarete kivrilir
OLUK_YOLU = [(1.75, .64, 1.17, 1.37), (1.35, .57, 1.12, 1.33), (1.05, .46, 1.05, 1.27), (.86, .37, .92, 1.17),
             (.74, .30, .76, 1.02), (.70, .26, .62, .88)]
OLUK = serit_yolu(OLUK_YOLU, .03)
for a, b in zip(OLUK_YOLU, OLUK_YOLU[1:-1]):     # son parca kisa, kaburgasi 0.14 mm kalirdi
    a, b = np.array(a), np.array(b)
    for f in (.2, .7):
        d = (b - a)*.13
        m_ = a + (b - a)*f
        u_ = lambda q: (q[0], q[1] + .055, q[2] - .015, q[3] + .015)
        OLUK = OLUK + serit_yolu([u_(m_ - d), u_(m_ + d)], .03)
# burun alti muhimmat/elektronik kutusu
KARIN = hull(kutu(1.00, 1.75, -.20, .20, .60, .90), kutu(.90, 1.90, -.24, .24, .80, 1.0))
# burun yanlarindaki kucuk ok bicimli kanatciklar
def biyik(k):
    return ust_prizma([(.34, 0), (.62, k*.46), (.74, k*.46), (.72, 0)], 1.13, 1.19)


BIYIK = biyik(1) + biyik(-1)

# ------------------------------------------------------------ kuyruk
FIN_P = [(11.15, 1.35), (12.25, 2.62), (12.95, 2.66), (12.62, 1.20), (12.0, 1.15)]
FIN = hull(yan_prizma(FIN_P, -.075, .075), yan_prizma([(11.35, 1.38), (12.3, 2.52), (12.82, 2.56), (12.5, 1.25)], -.11, .11))
DISLI = hull(ball(P(12.42, 0, 2.66), .17*S), ball(P(12.90, 0, 2.66), .13*S), ball(P(12.62, 0, 2.54), .15*S))
ALT_FIN = hull(yan_prizma([(11.20, 1.15), (12.30, 1.15), (12.05, .52), (11.55, .52)], -.07, .07))
KTY, KTZ = .42, 2.55                              # kuyruk rotoru merkezi (sol taraf)
KTS = 12.66
KTR = 1.17
KT_Y = (KTY - .05)*S                              # gobegin govdeye bakan yuzu (mm)
KUYRUK_PIMI = cyl((X(KTS), 0, KTZ*S), (X(KTS), KT_Y - .1, KTZ*S), 1.7, 1.7, 32) \
              + cyl((X(KTS), KT_Y - .2, KTZ*S), (X(KTS), KT_Y + 1.6, KTZ*S), 1.0, 1.0, 32) \
              + cyl((X(KTS), KT_Y + 1.6, KTZ*S), (X(KTS), KT_Y + 1.9, KTZ*S), 1.0, .75, 32)

# kuyruk tekeri (yarim govdelerle basilir)
TKS, TKZ, TKR = 11.62, .19, .19
TEKER_K = cub((TKS, -.085, TKZ), (TKS, .085, TKZ), TKR*S, 48)
CATAL = hull(yan_prizma([(11.46, .56), (11.66, .56), (11.66, .45), (11.46, .45)], -.06, .06),
             yan_prizma([(TKS - .07, TKZ), (TKS + .07, TKZ), (TKS + .07, TKZ + .1), (TKS - .07, TKZ + .1)], -.06, .06))
TEKER_K = TEKER_K + CATAL + cub((11.95, 0, .56), (TKS, 0, TKZ + .02), .75)

# ------------------------------------------------------------ antenler ve kucuk donanim
ANT = Manifold()
# govde alti HF anteni (kuyruk boyunca cubuk)
ANT = ANT + cub((8.55, 0, .56), (11.45, 0, .62), .60)
for s, z in ((8.55, .84), (9.9, .92), (11.3, .97)):
    ANT = ANT + yan_prizma([(s - .02, z + .1), (s + .12, z + .1), (s + .08, .57), (s - .01, .57)], -.045, .045)
for s, z0, h in ((6.9, .76, .30), (9.0, .90, .22)):                 # karin bicak antenleri
    ANT = ANT + yan_prizma([(s, z0), (s + .34, z0 + .02), (s + .32, z0 - h), (s + .18, z0 - h)], -.05, .05)
# kuyruk ustunde kutu sensor
ANT = ANT + yan_prizma([(9.55, 1.50), (9.95, 1.50), (9.90, 1.86), (9.62, 1.86)], -.07, .07)
ANT = ANT + kutu(9.56, 9.96, -.10, .10, 1.82, 1.90)
# on kokpit tavaninda tel kesici, motorlar arasinda kucuk anten
ANT = ANT + yan_prizma([(2.62, 2.38), (2.90, 2.40), (2.40, 2.64), (2.32, 2.59)], -.045, .045)
ANT = ANT + yan_prizma([(1.30, .82), (1.55, .80), (1.30, .48), (1.20, .52)], -.045, .045)       # alt tel kesici
ANT = ANT + yan_prizma([(6.55, 2.35), (6.85, 2.30), (6.80, 2.74), (6.68, 2.74)], -.05, .05)

# ------------------------------------------------------------ inis takimi ve kanat yuvalari
PAD_T = Manifold()     # ana takim kaidesi
PAD_K = Manifold()     # kanat koku kaidesi
for k in (1, -1):
    PAD_T = PAD_T + hull(kutu(3.55, 5.20, 0, k*.60, .755, 1.40), kutu(3.35, 5.45, 0, k*.45, .70, 1.48))
    PAD_K = PAD_K + hull(kutu(4.60, 5.75, 0, k*.66, 1.50, 1.78), kutu(4.35, 6.0, 0, k*.50, 1.45, 1.82))

# ------------------------------------------------------------ rotor mili
MS, ROT_Z = 5.20, 3.05                       # mil ekseni ve pala alt yuzu
MIL = cub((MS, 0, 2.80), (MS, 0, ROT_Z), .15*S, 32)
MIL = MIL + cub((MS, 0, 2.93), (MS, 0, 2.99), .30*S, 40)                        # yalpa cemberi
for dy, ds in ((.2, 0), (-.2, 0), (0, .22), (0, -.22)):                          # pala kumanda cubuklari
    MIL = MIL + cub((MS + ds, dy, 2.84), (MS + ds*.85, dy*.85, ROT_Z), .55, 12)
MIL = MIL ^ box([-999, -99, 0], [999, 99, ROT_Z*S])                              # pala altina degmesin
PZ0 = ROT_Z*S
MIL_PIMI = cyl((X(MS), 0, PZ0 - .5), (X(MS), 0, PZ0 + 2.6), 1.6, 1.6, 40) \
           + cyl((X(MS), 0, PZ0 + 2.6), (X(MS), 0, PZ0 + 3.0), 1.6, 1.25, 40)

# ------------------------------------------------------------ govde toplami
GOVDE = union([GOV, KOKPIT, YANAK, KANAL, KAIDE, MOTOR, TARET, BOYUN, TOP, OLUK, KARIN, BIYIK, FIN, DISLI, ALT_FIN,
               PAD_T, PAD_K, MIL])
GOVDE = GOVDE - MOTOR_OYUK - TARET_OYUK
def yazi_yan(metin, s0, s1, z, boy):
    """govde yanina iki yuzden de duz okunan yazi; s0..s1 araligina sigdirilir"""
    c, g = yazi(metin, boy, .12)
    en = X(s0) - X(s1)
    olcek = min(1.0, en/g)
    c = c.scale([olcek, 1.0]); g *= olcek
    q = c.extrude(14.0)
    orta = (X(s0) + X(s1))/2
    sol = xf(q, [[-1, 0, 0, orta + g/2], [0, 0, 1, 0], [0, 1, 0, z*S]])
    sag = xf(q, [[1, 0, 0, orta - g/2], [0, 0, -1, 0], [0, 1, 0, z*S]])
    return sol + sag


yazi_m = yazi_yan("TÜRK KARA KUVVETLERİ", 8.05, 10.75, 1.11, 2.3)
# TEHLIKE oku kuyruk rotorunu gosterir (geriye)
ok_k = yan_prizma([(11.44, 1.24), (11.30, 1.31), (11.30, 1.28), (10.80, 1.28), (10.80, 1.16), (11.30, 1.16),
                   (11.30, 1.11)], -20/S, 20/S)
teh = yazi_yan("TEHLİKE", 10.82, 11.28, 1.185, 1.0)

# panel cizgileri ve kapaklar
def cerceve_cizgi(s0, s1, z0, z1):
    return yan_cizgi([(s0, z0), (s1, z0), (s1, z1), (s0, z1), (s0, z0)])


oluk = union([yan_cizgi([(s, .6), (s, 2.0)]) for s in (6.95, 8.35)]
             + [yan_cizgi([(s, a), (s, b)]) for s in (9.55, 10.95) for a, b in ((.6, 1.0), (1.42, 2.0))]
             + [cerceve_cizgi(*k) for k in ((2.0, 2.75, .92, 1.22), (3.0, 3.45, .86, 1.20), (5.55, 6.7, .90, 1.38),
                                            (7.2, 7.95, 1.05, 1.50))]
             + [yan_cizgi([(2.82, 1.62), (2.86, 1.95), (3.05, 2.45)]), yan_cizgi([(8.35, 1.44), (11.1, 1.37)]),
                yan_cizgi([(11.55, 1.45), (12.45, 2.52)]), cerceve_cizgi(5.45, 6.7, 2.02, 2.52)])
# perde izgarasi, el tutamagi, basamak delikleri
oluk = oluk + union([yan_cizgi([(2.15 + i*.14, .99), (2.15 + i*.14, 1.15)], .4) for i in range(4)])
oluk = oluk + union([yan_prizma([(s, z), (s + .14, z), (s + .14, z + .16), (s, z + .16)], -40/S, 40/S)
                     for s, z in ((3.95, 1.95), (6.1, 1.10), (8.75, 1.15))])
# motor kaportasi ek yerleri, basamak altindaki hava izgarasi, kapi kulplari
oluk = oluk + union([yan_cizgi([(s, 1.9), (s, 2.75)]) for s in (6.15, 6.9)])
oluk = oluk + union([yan_cizgi([(3.05 + i*.13, .84), (3.11 + i*.13, 1.04)], .4) for i in range(5)])
oluk = oluk + union([yan_prizma([(s, z), (s + .16, z), (s + .16, z + .06), (s, z + .06)], -90/S, 90/S)
                     for s, z in ((2.55, 1.60), (4.30, 1.93))])
# percin siralari
def percin(a, b, adim=.11):
    a, b = np.array(a, float), np.array(b, float)
    n = max(int(np.linalg.norm(b - a)/adim), 1)
    return [a + (b - a)*i/n for i in range(n + 1)]


HAT = [((2.95, 1.55), (4.45, 1.80)), ((3.05, 1.00), (3.05, 1.50)), ((5.0, .90), (6.6, .90)), ((7.05, .95), (7.05, 1.95)),
       ((8.5, .99), (10.9, 1.02)), ((11.65, 1.60), (12.45, 2.42)), ((1.2, 1.12), (2.2, 1.02))]
delikler = CrossSection()
for a_, b_ in HAT:
    for s_, z_ in percin(a_, b_):
        delikler = delikler + CrossSection.circle(.28, 10).translate([X(s_), z_*S])
oluk = oluk + delikler.extrude(80).rotate([90, 0, 0]).translate([0, 40, 0])
# yazi ve bayragin ustunden cizgi gecmesin
oluk = oluk - kutu(8.00, 10.78, -99, 99, 1.06, 1.36) - kutu(12.10, 12.64, -99, 99, 1.90, 2.27)
GOVDE = oyuk(GOVDE, oluk, 0.3)
# govde yazisi 0.3 mm kabartma
GOVDE = GOVDE + union([(GOVDE.translate([0, k*.3, 0]) - GOVDE) ^ yazi_m for k in (1, -1)])
for k in (1, -1):
    GOVDE = GOVDE - (panjur(k) ^ (MOTOR - MOTOR.translate([0, -k*.45, 0])))
    # pilot kapisi onu yuvarlak isik yuvalari (kabarik)
    for s, z in ((2.90, 1.98), (4.92, 2.05)):
        w = .55 if s > 4 else .45
        GOVDE = GOVDE + hull(kutu(s, s + .10, 0, k*(w + .03), z - .12, z + .12), kutu(s + .02, s + .08, 0, k*w, z - .15, z + .15))
# merdiven/tutamak cubugu arka kokpit arkasinda
for k in (1, -1):
    GOVDE = GOVDE + yan_prizma([(4.72, 1.80), (4.80, 1.80), (4.72, 2.55), (4.64, 2.55)], min(0, k*.62), max(0, k*.62))
GOVDE = GOVDE + TEKER_K + ANT
# kapi menteseleri, motor ustunde ikaz lambasi
for k in (1, -1):
    for a, b, c, liste in ((A, B, T2, ((1.95, 2.33), (2.45, 2.45))), (E, GK, F3, ((3.75, 2.90), (4.25, 2.90)))):
        for s, z in liste:
            y = abs(duzlem_y(a, b, c, (s, 0, z - .06))[1])
            GOVDE = GOVDE + hull(kutu(s, s + .14, 0, k*(y - .02), z - .12, z - .03),
                                 kutu(s + .02, s + .12, 0, k*(y + .03), z - .10, z - .05))
GOVDE = GOVDE + cyl(P(6.05, 0, 2.55), P(6.05, 0, 2.74), 1.0, 1.0, 24) + ball(P(6.05, 0, 2.74), 1.0, 24)
# tekerlek gobegi
GOVDE = GOVDE - (cub((TKS, .06, TKZ), (TKS, .2, TKZ), .09*S) - cub((TKS, 0, TKZ), (TKS, .3, TKZ), .04*S))
GOVDE = GOVDE - (cub((TKS, -.2, TKZ), (TKS, -.06, TKZ), .09*S) - cub((TKS, -.3, TKZ), (TKS, 0, TKZ), .04*S))

SOL, SAG = "1_govde_sol", "2_govde_sag"
KAMA, ANAR, KUYR, YATAY = "3_govde_kamalari", "4_ana_rotor", "5_kuyruk_rotoru", "6_yatay_kuyruk"
KSOL, KSAG, TAKIM, TABAN = "7_kanatcik_sol", "8_kanatcik_sag", "9_ana_takim", "10_stand_tabani"
yari = lambda k: box([-999, 0, -999], [999, 999, 999]) if k > 0 else box([-999, -999, -999], [999, 0, 999])
PR = {SOL: GOVDE ^ yari(1), SAG: GOVDE ^ yari(-1)}
PR[SOL] = PR[SOL] + KUYRUK_PIMI
PR[KAMA] = Manifold()

# ------------------------------------------------------------ yatay kuyruk
HS0, HS1, HZ, HY = 11.45, 12.22, 1.22, 1.45
HT = 1.3                                      # kalinlik mm
hz0 = HZ*S - HT/2
st_ = prism_xy([(X(HS0 + .14), 0), (X(HS0 + .14), 0.5*S), (X(HS0 + .02), HY*S), (X(HS1), HY*S), (X(HS1), 0)], hz0, hz0 + HT)
st_ = st_ + st_.mirror([0, 1, 0])
for k in (1, -1):                             # uc levhalari
    uc = [(HS0 + .02, HZ + .03), (HS1, HZ + .03), (HS1 + .06, HZ + .32), (HS1 - .24, HZ + .32)]
    levha = prism_xz([(X(s), z*S) for s, z in uc], -.6, .6)
    st_ = st_ + (levha + kutu(HS0 + .02, HS1, -.6/S, .6/S, HZ - HT/2/S, HZ + .04)).translate([0, k*HY*S, 0])
PR[YATAY] = st_ - union([GOVDE] + [GOVDE.translate([0, .13*np.cos(a), .13*np.sin(a)])
                                   for a in np.radians(range(0, 360, 45))])

# ------------------------------------------------------------ rotorlar
RT = 0.9                                       # pala kalinligi mm
R = 5.95*S
CHORD = .36*S


def ana_pala():
    """+X yonunde tek pala, alt yuzu z=0"""
    pts = [(.30*S, -1.1), (.95*S, -1.1), (1.25*S, -CHORD/2), (R - 3.4, -CHORD/2), (R - .9, -CHORD/2 - .5),
           (R, -CHORD/2 - .5), (R, CHORD/2 - 1.2), (R - 3.4, CHORD/2), (1.25*S, CHORD/2), (.95*S, 1.1), (.30*S, 1.1)]
    m = hull_pts([(x, y, 0) for x, y in pts[:3] + pts[-3:]] + [(x, y, RT + .5) for x, y in pts[:3] + pts[-3:]])
    govde_ = cs(pts).extrude(RT - .3) + cs(pts).offset(-.3, JoinType.Miter).extrude(RT)
    m = m + govde_
    # baglanti catali ve damper
    m = m + box([.34*S, -1.7, 0], [.52*S, 1.7, 1.6]) + box([.68*S, -1.45, 0], [.82*S, 1.45, 1.6])
    m = m + cyl((.30*S, 2.0, .5), (1.0*S, 1.0, .5), .5, .5, 12)
    # hatve kolu ve baglanti civatalari
    m = m + box([.36*S, -2.9, 0], [.48*S, -1.5, 1.0]) + cyl((.42*S, -2.6, 0), (.42*S, -2.6, 2.0), .55, .55, 16)
    for x in (.43*S, .75*S):
        m = m + cyl((x, 0, 1.5), (x, 0, 2.05), .6, .6, 16)
    return m


rot_ = cyl((0, 0, 0), (0, 0, 1.9), .40*S, .40*S, 60) + cyl((0, 0, 1.9), (0, 0, 2.5), .33*S, .24*S, 60)
rot_ = rot_ + cyl((0, 0, 0), (0, 0, 3.0), 2.9, 2.9, 48) + cyl((0, 0, 3.0), (0, 0, 4.2), 2.9, 4.1, 64) \
       + cyl((0, 0, 4.2), (0, 0, 4.6), 4.1, 4.1, 64) + cyl((0, 0, 4.6), (0, 0, 5.2), 4.1, 3.0, 64) \
       + cyl((0, 0, 5.2), (0, 0, 5.5), 3.0, 1.4, 64)
for i in range(5):
    rot_ = rot_ + turn(ana_pala(), (0, 0, 1), 180 + 72*i + 36)
ROT_M = mat(I, (X(MS), 0, ROT_Z*S))
rot_ = xf(rot_, ROT_M)
# mil yuvasi: kor delik, ucu konik (desteksiz)
delik = cyl((X(MS), 0, PZ0 - 2), (X(MS), 0, PZ0 + 3.2), 1.6 + .16, 1.6 + .16, 40) \
        + cyl((X(MS), 0, PZ0 + 3.2), (X(MS), 0, PZ0 + 4.2), 1.6 + .16, .5, 40) \
        + cyl((X(MS), 0, PZ0 - .01), (X(MS), 0, PZ0 + .35), 1.76 + .35, 1.76, 40)
PR[ANAR] = rot_ - delik

# kuyruk rotoru: y duzleminde, 4 pala (iki cift, X dizilisi)
KT_T = 1.0
kt = cyl((0, 0, 0), (0, 0, 1.6), 2.6, 2.6, 40) + cyl((0, 0, 1.6), (0, 0, 3.0), 2.2, 1.6, 40)
for a in (40, 140, 220, 320):
    pala = cs([(1.6, -.75), (4.2, -.75), (5.0, -1.45), (KTR*S, -1.45), (KTR*S, 1.45), (5.0, 1.45), (4.2, .75), (1.6, .75)])
    kt = kt + turn(pala.extrude(KT_T), (0, 0, 1), a)
for a in (90, 270):                            # hatve kollari
    kt = kt + turn(box([0, -.55, 0], [3.4, .55, 1.5]) + cyl((3.3, 0, 0), (3.3, 0, 1.9), .7, .7, 16), (0, 0, 1), a + 12)
kt = kt - cyl((0, 0, -1), (0, 0, 2.1), 1.0 + .15, 1.0 + .15, 32) - cyl((0, 0, -.01), (0, 0, .3), 1.45, 1.15, 32)
# yerel z -> +Y, yerel x -> -X (arka)
KT_M = mat([[-1, 0, 0], [0, 0, 1], [0, 1, 0]], (X(KTS), KT_Y, KTZ*S))
PR[KUYR] = xf(kt, KT_M)

# ------------------------------------------------------------ kanatciklar ve yukler
TE = 5.62                                      # kanat firar kenari / tablaya gelen arka yuz (s)
WY0, WY1 = .66, 1.66                           # kok ve uc (m)


def kanatcik(k):
    zk = lambda y: 1.66 - .07*(y - WY0)/(WY1 - WY0)        # hafif asagi
    prof = lambda s_on, y: [P(s_on, k*y, zk(y)), P(s_on + .12, k*y, zk(y) + .075), P(s_on + .45, k*y, zk(y) + .08),
                            P(TE, k*y, zk(y) + .035), P(TE, k*y, zk(y) - .06), P(s_on + .12, k*y, zk(y) - .065)]
    m = hull_pts(prof(4.62, WY0) + prof(4.82, WY1))
    # uc kutusu: onde mercekli sensor
    m = m + hull(kutu(4.62, TE, k*1.62, k*1.82, 1.52, 1.72), kutu(4.70, TE, k*1.62, k*1.84, 1.55, 1.69))
    m = m - cub((4.55, k*1.72, 1.62), (4.68, k*1.72, 1.62), .06*S)
    # ic istasyon: roket podu
    y, z = k*1.06, 1.24
    pod = cub((4.30, y, z), (TE, y, z), .215*S, 48) + cub((4.22, y, z), (4.31, y, z), .196*S, 48)
    delikler = [(0, 0)] + [(.0725*np.cos(a), .0725*np.sin(a)) for a in np.radians(range(0, 360, 60))] \
               + [(.1445*np.cos(a), .1445*np.sin(a)) for a in np.radians(range(0, 360, 30))]
    for dy, dz in delikler:
        pod = pod - cub((4.1, y + dy, z + dz), (4.34, y + dy, z + dz), .30, 12)   # ara duvar 0.4 mm
    pod = pod - (cub((4.55, y, z), (4.60, y, z), .25*S) - cub((4.5, y, z), (4.65, y, z), .215*S - .3))
    for s in (4.55, 5.25):                                     # pod bantlari
        pod = pod - (cub((s, y, z), (s + .05, y, z), .25*S) - cub((s - .1, y, z), (s + .2, y, z), .215*S - .3))
    m = m + pod + yan_prizma([(4.80, 1.30), (TE, 1.30), (TE, 1.63), (4.92, 1.63)], y/1 - .06, y/1 + .06)
    m = m + hull(kutu(4.82, TE, y - .11, y + .11, 1.50, 1.62), kutu(4.70, TE, y - .05, y + .05, 1.54, 1.62))
    # dis istasyon: 4 tuplu lancer (genel bicim)
    y, z = k*1.50, 1.26
    govde_ = kutu(4.72, TE, y - .07, y + .07, z - .10, z + .12)
    for dy in (-.095, .095):
        for dz in (-.095, .095):
            tup = cub((4.45, y + dy, z + dz), (TE, y + dy, z + dz), .092*S, 24)
            tup = tup - cub((4.3, y + dy, z + dz), (4.52, y + dy, z + dz), .050*S, 16)
            govde_ = govde_ + tup
    m = m + hull(kutu(4.90, TE, y - .11, y + .11, 1.50, 1.60), kutu(4.80, TE, y - .05, y + .05, 1.53, 1.60))
    m = m + govde_ + yan_prizma([(4.92, 1.30), (TE, 1.30), (TE, 1.62), (5.02, 1.62)], y - .05, y + .05)
    return m


PR[KSOL], PR[KSAG] = kanatcik(1), kanatcik(-1)

# ------------------------------------------------------------ ana inis takimi
AY, AS, AR = 1.04, 4.12, .31                   # teker orta duzlemi, istasyon, yaricap
DY0, DY1 = AY*S - 1.5, AY*S + 1.5              # dikme: dis yuzu teker ile ayni (tablaya gelir)


def takim(k):
    dis = DY1
    w = cyl((X(AS), dis - 3.3, AR*S), (X(AS), dis, AR*S), AR*S, AR*S, 64)
    w = w - (cyl((X(AS), dis - .45, AR*S), (X(AS), dis + 1, AR*S), 2.7, 2.7, 48)
             - cyl((X(AS), dis - 1, AR*S), (X(AS), dis + 2, AR*S), 1.3, 1.3, 32))
    w = w + cyl((X(AS), dis - 3.8, AR*S), (X(AS), dis - 3.2, AR*S), 1.6, 1.6, 32)
    for a_ in np.radians(range(0, 360, 60)):
        c_ = (X(AS) + 2.0*np.cos(a_), AR*S + 2.0*np.sin(a_))
        w = w - cyl((c_[0], dis - .9, c_[1]), (c_[0], dis + 1, c_[1]), .42, .42, 12)
    y0, y1 = (dis - 2.2)/S, dis/S

    def kiris(a, b, r):
        d = lambda p: cyl((X(p[0]), dis - 2.2, p[1]*S), (X(p[0]), dis, p[1]*S), r, r, 20)
        return hull(d(a), d(b))
    w = w + kiris((AS, AR), (4.00, 1.22), 1.25)                   # amortisor
    w = w + kiris((AS, AR), (4.70, .52), 1.0) + kiris((4.70, .52), (4.82, .90), 1.0)     # salincak kol
    w = w + kiris((4.02, .80), (4.70, .52), .65)
    w = w + kiris((3.78, 1.02), (4.00, .62), .6) + kiris((3.78, 1.02), (4.00, 1.12), .6)  # makas
    w = w + kutu(3.72, 3.98, y0, y1, .92, 1.10)                   # amortisor yani kutu
    w = w + kiris((3.55, 1.02), (3.80, 1.02), .6)                  # basamak
    w = w - union([kutu(s, s + .035, (dis - .4)/S, (dis + 1)/S, .93, 1.09) for s in (3.78, 3.86)])
    if k < 0:
        w = w.mirror([0, 1, 0])
    return w


PIM_UC = 0.60*S                                # kaide yuzu
takimlar = [takim(1), takim(-1)]

# ------------------------------------------------------------ gecmeler
G = []
for ad, s, z, poly in (("on kama", 2.25, 1.20, dikdortgen(3.4, 3.4, 1.1)),
                       ("arka kama", 7.00, 1.38, dikdortgen(2.6, 4.6, .9))):
    for k, hedef in ((1, SOL), (-1, SAG)):
        ky = poly if k > 0 else [(a, -b) for a, b in poly][::-1]
        G.append(Gecme(f"{ad} ({'sol' if k > 0 else 'sag'})", (X(s), 0, z*S), (0, k, 0), (0, 0, 1), ky, 2.4,
                       [KAMA], [hedef], kok=0.6, uc=0.3))
KY = WY0*S
for k, ad, hedef, t, gen in ((1, KSOL, SOL, 1.7, 6.0), (-1, KSAG, SAG, 2.1, 5.0)):
    merkez = X(TE) + gen/2                     # dil arka yuzden baslar: baskida tablaya oturur
    G.append(Gecme(f"kanatcik {'sol' if k > 0 else 'sag'}", (merkez, k*KY, 1.655*S), (0, -k, 0), (1, 0, 0),
                   dikdortgen(gen, t), 4.0, [ad], [hedef], kok=0.8, uc=0.3))
# sol dil dar ve kalin, sag dil genis ve ince, birer kosesi kirik: ters yuvaya ya da bas asagi girmez
for k, hedef, sc, boyu, kal, pah in ((1, SOL, 11.64, 3.4, HT, .7), (-1, SAG, 11.98, 4.0, .9, .7)):
    G.append(Gecme(f"yatay kuyruk {'sol' if k > 0 else 'sag'}", (X(sc), k*.16*S, HZ*S), (0, -k, 0), (1, 0, 0),
                   dikdortgen(boyu, kal, pah), 1.35, [YATAY], [hedef], kok=1.4, uc=0.2))
for k, hedef, p1, sira in ((1, SOL, dikdortgen(2.6, 3.2, .9), "sol"), (-1, SAG, dikdortgen(3.2, 2.6, .9), "sag")):
    G.append(Gecme(f"takim dikmesi {sira}", (X(4.02), k*PIM_UC, 1.17*S), (0, -k, 0), (1, 0, 0), p1, 3.2,
                   [TAKIM], [hedef], kok=0.3, uc=0.3))
    G.append(Gecme(f"takim kolu {sira}", (X(4.80), k*PIM_UC, .91*S), (0, -k, 0), (1, 0, 0),
                   d_kesit(.95, .7), 3.0, [TAKIM], [hedef], kok=0.3, uc=0.3))
# dikmeden kaideye kol
for i, k in enumerate((1, -1)):
    for s, z, en, boy in ((4.02, 1.17, 3.4, 3.6), (4.80, .91, 2.2, 2.2)):
        kol = box([X(s) - en/2, PIM_UC + .0, z*S - boy/2], [X(s) + en/2, DY0 + 1.0, z*S + boy/2])
        takimlar[i] = takimlar[i] + (kol if k > 0 else kol.mirror([0, 1, 0]))
PR[TAKIM] = takimlar[0] + takimlar[1]
for g in G:
    if g.pim == [TAKIM]:
        for k in g.soket:
            PR[k] = PR[k] - g.soket_m()
    else:
        gecmeleri_uygula(PR, [g])
for g in G:
    if g.pim == [TAKIM]:
        i = 0 if g.u[1] < 0 else 1
        takimlar[i] = takimlar[i] + g.pim_m()
PR[TAKIM] = takimlar[0] + takimlar[1]
# mil pimi iki yarida
for k, ad in ((1, SOL), (-1, SAG)):
    PR[ad] = PR[ad] + (MIL_PIMI ^ yari(k))

# ------------------------------------------------------------ stand
tx = (X(-0.45) + X(12.25))/2
tL, tW = X(-0.45) - X(12.25), 46.0
TH = 8.5
tb = taban("T129 ATAK", tL, tW, TH).rotate([0, 0, 180]).translate([tx, 0, 0])       # yazi sol yana bakar
YUVA = 0.8
tb = tb.translate([0, 0, YUVA])          # tekerlekler 0.8 mm yuvaya oturur
teker_yuva = Manifold()
for k in (1, -1):
    y1, y0 = k*DY1, k*(DY1 - 3.3)
    teker_yuva = teker_yuva + cyl((X(AS), min(y0, y1) - .2, AR*S), (X(AS), max(y0, y1) + .2, AR*S), AR*S + .15, AR*S + .15, 64)
teker_yuva = teker_yuva + cub((TKS, -.085 - .2/S, TKZ), (TKS, .085 + .2/S, TKZ), TKR*S + .15, 48)
PR[TABAN] = tb - teker_yuva

# ------------------------------------------------------------ boya (yalniz renkli dosyalar)
YESIL, TABA, KOYU, CAM, SIYAH = "zeytin", "taba", "koyu", "cam", "siyah"
KIRMIZI, BEYAZ, METAL, TABLA = "kirmizi", "beyaz", "metal", "tabla"
renkler = {YESIL: (0.075, 0.095, 0.040), TABA: (0.36, 0.19, 0.045), KOYU: (0.022, 0.025, 0.020),
           CAM: (0.012, 0.030, 0.055), SIYAH: (0.008, 0.008, 0.009), KIRMIZI: (0.50, 0.004, 0.006),
           BEYAZ: (0.82, 0.82, 0.81), METAL: (0.09, 0.095, 0.10), TABLA: (0.30, 0.31, 0.33)}

yama = lambda pts: yan_prizma(pts, -90/S, 90/S)
taba = union([
    yama([(3.55, .5), (4.45, .5), (4.95, 1.2), (4.55, 1.9), (4.85, 2.3), (4.75, 3.05), (5.75, 3.05), (6.05, 2.45),
          (5.55, 1.9), (5.90, 1.35), (5.35, .5)]),
    yama([(8.15, .4), (9.55, .4), (9.85, 1.0), (9.45, 2.0), (8.55, 2.0), (8.00, 1.3)]),
    yama([(10.95, .4), (12.95, .4), (12.95, 1.95), (12.05, 1.90), (11.55, 1.55), (11.15, 1.15)]),
    yama([(5.95, 1.95), (6.55, 1.95), (6.35, 2.8), (5.75, 2.8)])])
koyu = union([
    yama([(1.25, .5), (2.55, .5), (3.25, 1.1), (3.05, 1.45), (1.9, 1.30)]),
    yama([(2.75, 1.55), (3.6, 1.78), (4.45, 1.95), (4.75, 2.6), (4.55, 3.0), (2.78, 2.6)]),
    yama([(5.6, .5), (7.5, .5), (8.02, 1.25), (7.6, 1.95), (6.5, 1.75), (5.95, 1.35)]),
    yama([(6.6, 1.85), (8.6, 1.85), (8.6, 2.8), (6.4, 2.8)]),
    yama([(11.9, 2.15), (13.2, 2.15), (13.2, 3.2), (11.6, 3.2)])])

# dikey kuyrukta bayrak (iki yuz)
def bayrak():
    cx, cz = X(12.37), 2.08*S
    w, h = 6.4, 4.3
    r = h*.34
    ay = CrossSection.circle(r, 48) - CrossSection.circle(r*.8, 48).translate([r*.28, 0])
    yld = cs([(r*1.12 + (r*.55 if i % 2 == 0 else r*.21)*np.cos(np.radians(180 + 36*i)),
               (r*.55 if i % 2 == 0 else r*.21)*np.sin(np.radians(180 + 36*i))) for i in range(10)])
    sekil = (ay + yld).translate([-r*.35, 0])
    ek = lambda c: c.extrude(30).rotate([90, 0, 0])
    kare = CrossSection.square([w, h]).translate([cx - w/2, cz - h/2])
    # sol yuzden bakinca -X sagda kalir, sekil orada aynalanir
    isaret = ek(sekil.mirror([1, 0]).translate([cx, cz])).translate([0, 30, 0]) + ek(sekil.translate([cx, cz]))
    return ek(kare).translate([0, 30, 0]) + ek(kare), isaret


bay_zemin, bay_ay = bayrak()


cam_m = union([c for _, c in CAMLAR])
cer_arka = union(CERCEVE_ARKA) ^ ARKA_K
cer_on = union(CERCEVE_ON) ^ KOKPIT
goz = pencere(.01, .06)
silah_m = TOP + (kutu(-1.2, 1.1, -.25, .25, .30, .93)) + OLUK
silah_m = silah_m + union([kutu(s - .03, s + .16, -.07, .07, .50, z) for s, z in ((8.55, .80), (9.9, .88), (11.3, .93))])
antenler_m = ANT - GOV
egzoz_m = EGZOZ_BOYA
lastik = lambda s, z, r, y0, y1: cub((s, y0, z), (s, y1, z), r*S + .2, 48) - cub((s, y0 - .5, z), (s, y1 + .5, z), r*S*.56)
tk_lastik = lastik(TKS, TKZ, TKR, -.12, .12)

govde_boya = [(SIYAH, MOTOR_KARA), (CAM, goz), (SIYAH, silah_m), (SIYAH, antenler_m), (SIYAH, tk_lastik),
              (SIYAH, SILECEK), (CAM, cam_m), (YESIL, KANAL), (KOYU, cer_arka), (YESIL, cer_on), (KOYU, AGIZ_DUDAK), (KOYU, egzoz_m),
              (SIYAH, MIL_PIMI + MIL)]
# isaretler yalniz dis yuzeyde 0.45 mm
isaretler = [(BEYAZ, bay_ay), (KIRMIZI, bay_zemin), (BEYAZ, teh ^ ok_k), (KIRMIZI, ok_k), (KOYU, yazi_m)]
# kamuflaj
camo = [(TABA, taba), (KOYU, koyu)]


boya = {}
for ad in (SOL, SAG):
    # isaret maskesinden parcanin 0.45 mm ice kaymis kopyasi cikinca yalniz dis yan yuz kalir
    ic_ = PR[ad].translate([0, -.45 if ad == SOL else .45, 0])
    boya[ad] = [(YESIL, None)] + govde_boya \
               + [(r, m - ic_) for r, m in isaretler] + camo
boya[KAMA] = [(METAL, None)]
boya[ANAR] = [(SIYAH, None)]
boya[KUYR] = [(SIYAH, None), (KOYU, cyl((X(KTS), 0, KTZ*S), (X(KTS), 30, KTZ*S), 2.7, 2.7, 32))]
boya[YATAY] = [(TABA, None), (YESIL, box([-999, .85*S, -999], [999, 999, 999]) + box([-999, -999, -999], [999, -.85*S, 999]))]
for k, ad in ((1, KSOL), (-1, KSAG)):
    mercek = cub((4.45, k*1.72, 1.62), (4.75, k*1.72, 1.62), .07*S)
    delik_m = kutu(4.0, 4.55, k*.8, k*1.75, .9, 1.45)
    boya[ad] = [(YESIL, None), (CAM, mercek), (METAL, delik_m), (KOYU, kutu(4.0, TE, k*.8, k*1.75, .9, 1.47))]
lastikler = union([lastik(AS, AR, AR, -90/S, 90/S)])
boya[TAKIM] = [(METAL, None), (SIYAH, lastikler), (YESIL, box([-999, -DY0 + .4, 14], [999, DY0 - .4, 99]))]
tb_yazi = box([-999, tW/2 + .01, -999], [999, 999, 999])
boya[TABAN] = [(KOYU, None), (BEYAZ, tb_yazi)]
# yuva icleri govde renginde kalsin
for g in G:
    ic = xf(hull(g._dilim(-g.kok - .5, BOSLUK + .35), g._dilim(g.derin + .6, BOSLUK + .35)), g._M())
    for k in g.soket:
        boya[k].insert(1, (boya[k][0][0], ic))

# ------------------------------------------------------------ baski yonleri
orient = {
    SOL: Rx(90), SAG: Rx(-90), KAMA: [I, I], ANAR: I,
    KUYR: np.array(KT_M)[:, :3].T,
    YATAY: [I, I], KSOL: Ry(-90), KSAG: Ry(-90),
    TAKIM: [Rx(90), Rx(-90)], TABAN: I,
}
sira = [SOL, KAMA, YATAY, SAG, ANAR, KUYR, KSOL, KSAG, TAKIM, TABAN]


def etrafinda(R_, c):
    c = np.array(c, float)
    return mat(R_, c - R_ @ c).tolist()


ters = [
    ["sol kanatcik saga", KSOL, etrafinda(Rx(180), (0, 0, 1.655*S))],
    ["sag kanatcik sola", KSAG, etrafinda(Rx(180), (0, 0, 1.655*S))],
    ["yatay kuyruk yarilari yer degisik", YATAY, etrafinda(Rx(180), (0, 0, HZ*S))],
    ["yatay kuyruk yarilari ters cevrik", YATAY, etrafinda(Rx(180)@np.diag([-1., -1, 1]), (X((HS0 + HS1)/2), 0, HZ*S))],
]
ix = {g.ad: i for i, g in enumerate(G)}
kesitler = [("ön kama", ix["on kama (sol)"], (1, 0, 0)), ("arka kama", ix["arka kama (sol)"], (1, 0, 0)),
            ("kanatçık dili", ix["kanatcik sol"], (1, 0, 0)), ("takım dikmesi", ix["takim dikmesi sol"], (1, 0, 0)),
            ("takım kolu", ix["takim kolu sol"], (1, 0, 0)),
            ("yatay kuyruk", ix["yatay kuyruk sol"], (0, 0, 1))]
patlat = {SOL: [0, 26, 0], SAG: [0, -26, 0], KAMA: [0, 0, 0], ANAR: [0, 0, 28], KUYR: [-6, 48, 0],
          YATAY: [-22, 0, 0], KSOL: [0, 52, 0], KSAG: [0, -52, 0], TAKIM: [0, 0, -16], TABAN: [0, 0, -34]}

if __name__ == "__main__":
    kok = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__)))
    aktar(kok, dict(model="atak", parts=PR, orient=orient, boyalar=boya, renkler=renkler, gecmeler=G, sira=sira,
                    ters=ters, kesitler=kesitler, patlat=patlat,
                    gorunum=dict(ad="atak", merkez=[-80.0, 0.0, 20.0], boy=200.0, egim=0.0, h0=0.0,
                                 stand=[TABAN], dosya="0_atak_tamami")))
