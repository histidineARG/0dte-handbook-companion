"""Fig 3-03 (1st ed. image4): comparison of investment strategies (table from Ch. 3
"Summary"). Same content as the original, re-typeset. Better: use a native Word table."""
from common import *
cols = ["Strategy", "Statistically\nfavorable", "Repeatable", "Scalable", "Trackable", "Movement\nhypothesis", "Skill\nor luck?"]
rows = [
    ["Value investing", "50%", "difficult", "difficult", "difficult", "Fundamental\nanalysis", "Skill & luck"],
    ["Growth investing", "50%", "difficult", "difficult", "difficult", "Fundamental\nanalysis", "Skill & luck"],
    ["Momentum investing", "50%", "difficult", "difficult", "difficult", "Technical\nanalysis", "Skill & luck"],
    ["Income investing", "historically\n>50%", "easy", "easy", "easy", "–", "Skill"],
    ["Index investing", "historically\n>50%", "easy", "easy", "easy", "EMH /\nrandom walk", "Skill"],
    ["Delta neutral", "historically\n>50%", "easy", "easy", "easy", "EMH /\nrandom walk", "Skill"],
]
fig, ax = new(FULL, 3.3)
ax.axis("off")
t = ax.table(cellText=rows, colLabels=cols, loc="center", cellLoc="center",
             colWidths=[0.25, 0.15, 0.12, 0.105, 0.115, 0.14, 0.125])
t.auto_set_font_size(False); t.set_fontsize(6.1); t.scale(1, 2.1)
for (r, c), cell in t.get_celld().items():
    cell.set_linewidth(0.4)
    if r == 0:
        cell.set_facecolor(D3); cell.set_text_props(weight="bold")
    elif r >= 4:
        cell.set_facecolor("0.94")
    if c == 0 and r > 0:
        cell.set_text_props(weight="bold", ha="left"); cell.PAD = 0.04
fig.suptitle("Investment strategies compared", fontsize=9, y=0.98)
save(fig, "fig3-03_strategy_comparison_table", "Shaded rows: the three strategies the book builds on.")
