import pandas as pd

def get_corners(ev):
    corners = ev[ev.pass_type == "Corner"].copy()
    corners["side"] = "Right"
    corners.loc[corners.y < 40, "side"] = "Left"
    return corners

def get_shots(ev):
    shots = ev[ev.type == "Shot"].copy()
    shots["goal"] = shots.shot_outcome == "Goal"
    return shots

def corner_outcomes(corners, shots, max_delay = 10):
    corners_timed = corners[["match_id", "possession", "t"]].rename(columns={"t": "corner_t"})
    shot_from_corners = pd.merge(shots, corners_timed, on = ["match_id", "possession"], how = "inner")
    shot_from_corners["delay"] = shot_from_corners.t - shot_from_corners.corner_t
    shot_from_corners = shot_from_corners[shot_from_corners.delay <= max_delay]
    resume = shot_from_corners.groupby(["match_id", "possession"]).agg(shots=("type", "size"), shot_xg=("xg", "sum"), goals=("goal", "sum"))
    c = corners.merge(resume, on=["match_id", "possession"], how="left").fillna({"shots": 0, "shot_xg": 0, "goals": 0})
    c["has_shot"] = c.shots > 0
    return c.groupby(c.length < 15).agg(n=("type", "size"), shot_share=("has_shot", "mean"), xg=("shot_xg", "sum"), goals=("goals", "sum"))

def takers(corners, names):
    c = corners.assign(short=corners.length < 15)
    c["inswing"] = (c.technique == "Inswinging").astype(float).where(~c.short)  # NaN for short corners: mean skips them
    return (c.groupby("player").agg(n=("id", "size"), short=("short", "mean"), inswing=("inswing", "mean"))
            .rename(index=names).sort_values("n", ascending=False))


def delivery_zones(corners):
    crosses = corners[corners.length >= 15]
    depth = crosses.end_y.where(crosses.side == "Left", 80 - crosses.end_y)  # mirror right corners
    zone = pd.cut(depth, bins=[0, 36, 44, 80], labels=["1er poteau", "Centre", "2e poteau"]).rename("zone")
    return pd.crosstab(crosses.side, zone, normalize="index")


def plot_deliveries(corners, ax, pitch, colors=("#1f77b4", "#ff7f0e", "black")):
    crosses = corners[corners.length >= 15]
    for technique, color in zip(["Inswinging", "Outswinging", "Straight"], colors):
        sub = crosses[crosses.technique == technique]
        pitch.scatter(sub.end_x, sub.end_y, ax=ax, color=color, label=technique, alpha=0.8, edgecolors="white")
    ax.legend(loc="lower left")
