#import matplotlib.pyplot as plt
#import numpy as np

"""
Discgolfi ketta lennu visualiseerija.

Lennunumbrid (Speed / Glide / Turn / Fade) mõjutavad ketta teed:
  Speed - kui kaugele ja kiiresti ketas lendab
  Glide - kui kaua ketas õhus püsib
  Turn  - kõrge kiiruse faasis kõrvalekalle (negatiivne = paremale PAHKLAKÄE puhul, "understable")
  Fade  - lennu lõpus tagasikaare (0 = sirge, 5 = järsk kaar vasakule)

NB! See on lihtsustatud mudel, mitte täpne aerodünaamika.
Vaikimisi on vaatenurk parempoolse heite (RHBH) jaoks.
"""

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider, RadioButtons, Button


def lennutee(speed, glide, turn, fade, kasi="Parem", n=300):
    """Arvutab ketta tee: x (külgsuunas, m), y (edasi, m), z (kõrgus, m)."""
    t = np.linspace(0, 1, n)

    # Kogu lennukaugus meetrites (speed 12 + glide 5 ~ 130 m)
    kaugus = 15 + 8 * speed + 4 * glide
    y = kaugus * t

    # Kiirem ketas on stabiilsem ja reageerib numbritele tugevamini
    tugevus = 0.5 + speed / 10

    # Turn: toimub lennu alguses/keskel, siis püsib
    s = np.clip(t / 0.65, 0, 1)
    turn_kaar = s * s * (3 - 2 * s)          # sujuv üleminek 0 -> 1
    x_turn = -turn * 4.0 * tugevus * turn_kaar

    # Fade: tugev alles lennu lõpus
    x_fade = -fade * 3.5 * tugevus * t ** 3

    x = x_turn + x_fade
    if kasi == "Vasak":
        x = -x

    # Kõrgus: glide ja speed annavad lennukõrguse
    tipp = 2 + 0.9 * glide + 0.15 * speed
    z = 1.5 * (1 - t) + tipp * np.sin(np.pi * t ** 0.8)

    return x, y, z, kaugus


# ---------- Joonis ----------
fig, (ax_ylalt, ax_kyljelt) = plt.subplots(
    1, 2, figsize=(12, 7), gridspec_kw={"width_ratios": [1, 1.6]}
)
fig.subplots_adjust(bottom=0.32, top=0.90, left=0.06, right=0.97, wspace=0.2)

# Algväärtused (nt Innova Destroyer: 12 / 5 / -1 / 3)
ALGUS = dict(speed=12, glide=5, turn=-1, fade=3)

# Ülalvaade
ax_ylalt.set_title("Ülalvaade")
ax_ylalt.set_xlabel("Külgsuund (m)  ←vasak | parem→")
ax_ylalt.set_ylabel("Edasi (m)")
ax_ylalt.set_xlim(-40, 40)
ax_ylalt.set_ylim(0, 170)
ax_ylalt.set_aspect("equal", adjustable="box")
ax_ylalt.axvline(0, color="gray", ls="--", lw=0.8)
ax_ylalt.grid(alpha=0.3)

# Külgvaade
ax_kyljelt.set_title("Külgvaade")
ax_kyljelt.set_xlabel("Edasi (m)")
ax_kyljelt.set_ylabel("Kõrgus (m)")
ax_kyljelt.set_xlim(0, 170)
ax_kyljelt.set_ylim(0, 16)
ax_kyljelt.axhline(0, color="saddlebrown", lw=2)
ax_kyljelt.grid(alpha=0.3)

x0, y0, z0, k0 = lennutee(**ALGUS)
joon_ylalt, = ax_ylalt.plot(x0, y0, color="tab:blue", lw=2.5)
maandumine_ylalt, = ax_ylalt.plot([x0[-1]], [y0[-1]], "o", color="tab:red", ms=8)
joon_kyljelt, = ax_kyljelt.plot(y0, z0, color="tab:blue", lw=2.5)
maandumine_kyljelt, = ax_kyljelt.plot([y0[-1]], [0], "o", color="tab:red", ms=8)
pealkiri = fig.suptitle("", fontsize=14)

# ---------- Sliderid ----------
def tee_slider(y, nimi, vmin, vmax, vinit, samm):
    ax = fig.add_axes([0.12, y, 0.50, 0.03])
    return Slider(ax, nimi, vmin, vmax, valinit=vinit, valstep=samm)

sl_speed = tee_slider(0.22, "Speed", 1, 15, ALGUS["speed"], 0.5)
sl_glide = tee_slider(0.17, "Glide", 1, 7, ALGUS["glide"], 0.5)
sl_turn = tee_slider(0.12, "Turn", -5, 1, ALGUS["turn"], 0.5)
sl_fade = tee_slider(0.07, "Fade", 0, 5, ALGUS["fade"], 0.5)

# Käe valik
ax_radio = fig.add_axes([0.70, 0.07, 0.12, 0.17])
radio = RadioButtons(ax_radio, ("Parem", "Vasak"))
ax_radio.set_title("Heitekäsi", fontsize=10)

# Nupud
ax_lisa = fig.add_axes([0.85, 0.16, 0.12, 0.06])
nupp_lisa = Button(ax_lisa, "Salvesta joon")
ax_tyhi = fig.add_axes([0.85, 0.08, 0.12, 0.06])
nupp_tyhi = Button(ax_tyhi, "Tühjenda")

salvestatud = []  # hoiab salvestatud võrdlusjooni


def parameetrid():
    return sl_speed.val, sl_glide.val, sl_turn.val, sl_fade.val, radio.value_selected


def uuenda(_=None):
    speed, glide, turn, fade, kasi = parameetrid()
    x, y, z, kaugus = lennutee(speed, glide, turn, fade, kasi)
    joon_ylalt.set_data(x, y)
    maandumine_ylalt.set_data([x[-1]], [y[-1]])
    joon_kyljelt.set_data(y, z)
    maandumine_kyljelt.set_data([y[-1]], [0])
    pealkiri.set_text(
        f"{speed:g} / {glide:g} / {turn:g} / {fade:g}   "
        f"(~{kaugus:.0f} m, lõpp {abs(x[-1]):.1f} m "
        f"{'paremale' if x[-1] > 0 else 'vasakule'})"
    )
    fig.canvas.draw_idle()


def salvesta(_):
    speed, glide, turn, fade, kasi = parameetrid()
    x, y, z, _k = lennutee(speed, glide, turn, fade, kasi)
    silt = f"{speed:g}/{glide:g}/{turn:g}/{fade:g}"
    l1, = ax_ylalt.plot(x, y, lw=1.5, alpha=0.7, label=silt)
    l2, = ax_kyljelt.plot(y, z, lw=1.5, alpha=0.7, color=l1.get_color(), label=silt)
    salvestatud.extend([l1, l2])
    ax_kyljelt.legend(handles=[l2 for l2 in salvestatud[1::2]], title="Salvestatud",
                      loc="upper right", fontsize=8)
    fig.canvas.draw_idle()


def tyhjenda(_):
    for l in salvestatud:
        l.remove()
    salvestatud.clear()
    leg = ax_kyljelt.get_legend()
    if leg:
        leg.remove()
    fig.canvas.draw_idle()


for sl in (sl_speed, sl_glide, sl_turn, sl_fade):
    sl.on_changed(uuenda)
radio.on_clicked(uuenda)
nupp_lisa.on_clicked(salvesta)
nupp_tyhi.on_clicked(tyhjenda)

uuenda()
plt.show()