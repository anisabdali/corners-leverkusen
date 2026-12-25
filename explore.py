# %%
import pandas as pd
from mplsoccer import VerticalPitch
from data import get, events, nicknames
from corners import get_corners, get_shots, corner_outcomes, takers, delivery_zones, plot_deliveries
m = pd.json_normalize(get("matches/9/281.json"))   # Bundesliga 2023/2024 : les 34 matchs de Leverkusen
ev = events(m.match_id)
names = nicknames(m.match_id)
lev = ev[ev.team == "Bayer Leverkusen"]
opp = ev[ev.team != "Bayer Leverkusen"]

# %%
print(corner_outcomes(get_corners(lev), get_shots(lev)))   # Leverkusen en attaque
print(corner_outcomes(get_corners(opp), get_shots(opp)))   # ce que Leverkusen concède

# %%
corners = get_corners(lev)
print(takers(corners, names))
print(delivery_zones(corners))

# %%
pitch = VerticalPitch(half=True)
fig, axs = pitch.draw(nrows=1, ncols=2)
for ax, side in zip(axs, ["Left", "Right"]):
    ax.set_title(side)
    plot_deliveries(corners[corners.side == side], ax, pitch)

# %%
import matplotlib.pyplot as plt
fig, axs = plt.subplot_mosaic(
    [["Left", "Right", "takers"],
     ["Left", "Right", "balance"]],
    figsize=(14, 6), layout="constrained", width_ratios=[1, 1, 1.2])

for side in ["Left", "Right"]:
    pitch.draw(ax=axs[side])
    axs[side].set_title(side)
    plot_deliveries(corners[corners.side == side],  axs[side], pitch)

t = takers(corners, names).head(3)
ax = axs["takers"]
ax.barh(t.index, t.n)
ax.bar_label(ax.containers[0], labels = [f"{s:.0%} courts" for s in t.short])
ax.invert_yaxis()
ax.set_title("Tireurs")

ax = axs["balance"]
c_lev = corner_outcomes(get_corners(lev), get_shots(lev)).sum()
c_opp = corner_outcomes(get_corners(opp), get_shots(opp)).sum()
ax.barh(["Bayer Leverkusen", "Opponents"], [c_lev.xg / c_lev.n, c_opp.xg / c_opp.n])
ax.bar_label(ax.containers[0], labels = [f"{c.n:.0f} corners, {c.goals:.0f} buts" for c in [c_lev, c_opp]])
ax.set_title("Bilan")
ax.invert_yaxis()

fig.suptitle("Corners du Bayer Leverkusen (Bundesliga 2023/2024)")
fig.savefig("corners.png", dpi=150)
# %%
