"""Build the one-page corners report: python page.py [fr|en] -> corners-leverkusen[-en].png"""
import sys
from pathlib import Path
import pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from matplotlib.patches import Rectangle
from mplsoccer import VerticalPitch
from data import get, events, nicknames
from corners import get_corners, get_shots, corner_outcomes, takers, delivery_zones, plot_deliveries
HERE = Path(__file__).parent
for f in (HERE / "fonts").glob("*.ttf"): fm.fontManager.addfont(f)

m = pd.json_normalize(get("matches/9/281.json")); ev = events(m.match_id); names = nicknames(m.match_id)
lev = ev[ev.team == "Bayer Leverkusen"]; opp = ev[ev.team != "Bayer Leverkusen"]
corners = get_corners(lev)
t = takers(corners, names).head(3)
c_lev = corner_outcomes(corners, get_shots(lev)).sum()
c_opp = corner_outcomes(get_corners(opp), get_shots(opp)).sum()
zones = delivery_zones(corners)

EN = sys.argv[1:] == ["en"]
T = dict(title="Bayer Leverkusen: corner analysis", Left="Left corner", Right="Right corner",
         legend=["Inswinging", "Outswinging", "Straight"], short="short", takers="Takers",
         danger="Danger from corners", won="xG per corner won", conceded="xG per corner conceded",
         scored="goals scored", against="goals conceded", of="from",
         notes="Short corners (under 15 m) are not shown on the pitches. xG: expected goals of shots within 10 seconds of the corner. Data: StatsBomb.") if EN else \
    dict(title="Bayer Leverkusen : analyse des corners", Left="Corner gauche", Right="Corner droit",
         legend=["Rentrant", "Sortant", "Tendu"], short="courts", takers="Tireurs",
         danger="Danger sur corner", won="xG par corner obtenu", conceded="xG par corner concédé",
         scored="buts marqués", against="buts encaissés", of="en",
         notes="Corners courts (moins de 15 m) exclus des terrains. xG : expected goals des tirs dans les 10 secondes suivant le corner. Données : StatsBomb.")

BG, BAND, INK, MUTED = "#0E1117", "#161B26", "#F2F2F2", "#8A93A3"
RED, CYAN, SLATE, LINE = "#FF3B47", "#2FD1E0", "#F2B705", "#3A4252"
num = lambda x, d: f"{x:.{d}f}" if EN else f"{x:.{d}f}".replace(".", ",")
pct = lambda x: f"{x * 100:.0f}{'%' if EN else ' %'}"

plt.rcParams.update({"font.family": "Barlow", "text.color": INK, "axes.titlecolor": INK, "ytick.color": INK,
                     "axes.titleweight": "semibold", "axes.titlesize": 13, "axes.titlelocation": "left",
                     "axes.facecolor": BG, "figure.facecolor": BG})
fig, axs = plt.subplot_mosaic([["Left", "Right"], ["takers", "balance"]], figsize=(12, 9),
                              layout="constrained", height_ratios=[1.4, 1])
fig.get_layout_engine().set(rect=(0, 0.04, 1, 0.83), h_pad=0.15)
fig.add_artist(Rectangle((0, 0.885), 1, 0.115, transform=fig.transFigure, color=BAND, zorder=-1))
fig.add_artist(Rectangle((0, 0.885), 0.01, 0.115, transform=fig.transFigure, color=RED))
fig.text(0.03, 0.95, T["title"], fontsize=20, fontweight="semibold", va="center")
fig.text(0.03, 0.91, "Bundesliga 2023/24", fontsize=12, color=MUTED, va="center")

pitch = VerticalPitch(half=True, pitch_color=BG, line_color=LINE, linewidth=1, pad_bottom=-25, pad_top=8)
for side in ["Left", "Right"]:
    ax = axs[side]
    pitch.draw(ax=ax)
    ax.set_title(T[side])
    z = zones.loc[side]
    ys = [30, 40, 50] if side == "Left" else [50, 40, 30]       # near post, centre, far post
    for y, share in zip(ys, z):
        pitch.annotate(pct(share), (95, y), ax=ax, ha="center", va="center", fontsize=12, color=MUTED)
    for y in [36, 44]:                                         # zone limits = posts
        pitch.lines(120, y, 97, y, ax=ax, color=LINE, lw=1, linestyle="--", zorder=0)
    fy = 0 if side == "Left" else 80                           # corner flag
    pitch.lines(120, fy, 125, fy, ax=ax, color=INK, lw=1.5)
    pitch.polygon([[[125, fy], [123, fy], [124, fy + (3 if side == "Left" else -3)]]], ax=ax, color=RED)
    plot_deliveries(corners[corners.side == side], ax, pitch, colors=[RED, CYAN, SLATE])
    leg = ax.get_legend()
    if side == "Left": leg.remove(); continue
    leg.get_frame().set_alpha(0); leg.set_loc("lower right")
    for txt, lab in zip(leg.get_texts(), T["legend"]):
        txt.set_text(lab); txt.set_color(INK)

ax = axs["takers"]
ax.barh(t.index, t.n, color=RED, height=0.5)
ax.bar_label(ax.containers[0], labels=[f"{n} corners · {pct(sh)} {T['short']}" for n, sh in zip(t.n, t.short)],
             padding=5, color=INK, fontsize=10)
ax.set_title(T["takers"])

ax = axs["balance"]
ax.axis("off")
ax.set_title(T["danger"])
for x, c, color, what, goals in [(0.0, c_lev, RED, T["won"], T["scored"]),
                                 (0.5, c_opp, INK, T["conceded"], T["against"])]:
    ax.text(x, 0.62, num(c.xg / c.n, 3), fontsize=44, fontweight="semibold", color=color, transform=ax.transAxes)
    ax.text(x, 0.45, what, fontsize=12, color=INK, transform=ax.transAxes)
    ax.text(x, 0.30, f"{c.goals:.0f} {goals} {T['of']} {c.n:.0f} corners", fontsize=11, color=MUTED, transform=ax.transAxes)

for ax in [axs["takers"]]:
    ax.invert_yaxis(); ax.spines[:].set_visible(False); ax.set_xticks([])
    ax.tick_params(left=False, labelsize=11); ax.margins(x=0.6)

fig.text(0.03, 0.015, T["notes"], fontsize=9, color=MUTED, linespacing=1.5)
fig.savefig(HERE / f"corners-leverkusen{'-en' if EN else ''}.png", dpi=150)
