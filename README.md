# Bayer Leverkusen corners, Bundesliga 2023/24

Analysis of Bayer Leverkusen's corners in the 2023/24 Bundesliga with StatsBomb open data: who takes them, with which technique, where the crosses land and what chances they create, for Leverkusen and their opponents.

![Corner analysis](corners-leverkusen-en.png)

Case study: https://anisabdali.github.io/en/corners.html

## Method

- Corners are classified by side and delivery technique (inswinging, outswinging, straight). A corner is short when the first pass is under 15 m.
- Cross landing points are split into three zones bounded by the posts.
- Each corner is linked to the shots that follow within 10 seconds in the same possession, to measure the xG it creates directly.

## Files

| File | Role |
|---|---|
| `data.py` | Downloads (once) and loads the StatsBomb open data |
| `corners.py` | Corner extraction, outcomes, takers, delivery zones and pitch plot |
| `explore.py` | Exploration notebook (VS Code `# %%` cells) |
| `page.py` | Builds the summary image: `python page.py` (French) or `python page.py en` |

## Run

```
pip install -r requirements.txt
python page.py en
```

Data: [StatsBomb open data](https://github.com/statsbomb/open-data). Fonts: Barlow (SIL Open Font License).
