import pandas as pd, numpy as np, math, os
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyBboxPatch, FancyArrowPatch, Rectangle
from matplotlib.colors import LinearSegmentedColormap
D = '/home/claude/proj/data/'; O = '/home/claude/figs/'; os.makedirs(O, exist_ok=True)
SAF, WHT, GRN, NAV = '#FF9933', '#FFFFFF', '#138808', '#000080'; SAFL, GRNL, NAVL = '#FFD3A1', '#A8D8A3', '#9999CC'
plt.rcParams.update({'font.family': 'DejaVu Sans', 'axes.edgecolor': NAV, 'axes.labelcolor': NAV, 'xtick.color': NAV, 'ytick.color': NAV, 'text.color': NAV, 'axes.spines.top': False, 'axes.spines.right': False})
F = pd.read_csv(D + 'films.csv').fillna(''); C = pd.read_csv(D + 'characters.csv').fillna(''); K = pd.read_csv(D + 'cast_crew.csv')
def band(ax):  # thin tricolor rule on top of figure
    for i, c in enumerate([SAF, WHT, GRN]):
        ax.add_patch(Rectangle((0, 0.985 - i * 0.012), 1, 0.012, transform=ax.figure.transFigure, color=c, ec=NAV if c == WHT else c, lw=0.3, clip_on=False))
def chakra(ax, x, y, r, lw=1.2):
    ax.add_patch(Circle((x, y), r, fill=False, ec=NAV, lw=lw))
    ax.add_patch(Circle((x, y), r * 0.12, color=NAV))
    for k in range(24):
        a = math.radians(k * 15); ax.plot([x + r * .14 * math.cos(a), x + r * math.cos(a)], [y + r * .14 * math.sin(a), y + r * math.sin(a)], color=NAV, lw=lw * .5)
cmap = LinearSegmentedColormap.from_list('tri', [SAFL, SAF, '#FFFFFF', GRNL, GRN])
cmap2 = LinearSegmentedColormap.from_list('trh', ['#FFFFFF', SAFL, SAF, '#B85C00'])
# 1 timeline
fig, ax = plt.subplots(figsize=(10, 4.2)); band(ax)
yc = F.groupby('year').size().reindex(range(1975, 2027), fill_value=0)
bounds = [(1975, 1977.5, 'I'), (1977.5, 1982.5, 'II'), (1982.5, 1989.5, 'III Crossover'), (1989.5, 1999.5, 'IV Mass-hero peak'), (1999.5, 2016.5, 'V Global / techno'), (2016.5, 2026.5, 'VI Elder statesman')]
for i, (a, b, t) in enumerate(bounds):
    ax.axvspan(a, b, color=[SAFL, '#FFFFFF', GRNL][i % 3], alpha=.45, lw=0); ax.text((a + b) / 2, yc.max() * 1.12, t, ha='center', fontsize=7.5, color=NAV)
ax.bar(yc.index, yc.values, color=SAF, ec=NAV, lw=.4); ax.set_ylim(0, yc.max() * 1.22)
ax.set_ylabel('Productions per year'); ax.set_title('Film productions per year, 1975-2026 (n = 180)', loc='left', fontweight='bold', pad=14)
ax.annotate(f'1978: {yc[1978]} productions in one year', (1978, yc[1978]), (1985, yc.max() * .93), arrowprops=dict(arrowstyle='->', color=NAV), fontsize=8)
fig.savefig(O + 'f1_timeline.png', dpi=200, bbox_inches='tight'); plt.close()
# 2 language donut
lc = F.language.value_counts(); fig, ax = plt.subplots(figsize=(5.6, 4.2)); band(ax)
cols = [SAF, GRN, NAV, SAFL, GRNL, NAVL][:len(lc)]
w, t = ax.pie(lc.values, colors=cols, startangle=90, counterclock=False, wedgeprops=dict(width=.38, ec='white', lw=1.5))
chakra(ax, 0, 0, .52, 1); ax.legend(w, [f'{k} ({v})' for k, v in lc.items()], loc='center left', bbox_to_anchor=(1, .5), frameon=False, fontsize=8)
ax.set_title('Primary language of production', loc='left', fontweight='bold'); fig.savefig(O + 'f2_language.png', dpi=200, bbox_inches='tight'); plt.close()
# 3 alignment by phase
ct = pd.crosstab(F.phase, F.rajini_alignment); ct = ct[[c for c in ['Hero', 'Antihero', 'Supporting', 'Villain', 'Cameo / guest'] if c in ct]]
fig, ax = plt.subplots(figsize=(9, 4)); band(ax); bot = np.zeros(len(ct))
for c, colr in zip(ct.columns, [SAF, '#E07B00', GRN, NAV, '#BBBBBB']):
    ax.barh([p[2:].split(' (')[0] for p in ct.index], ct[c], left=bot, color=colr, ec='white', label=c); bot += ct[c].values
ax.invert_yaxis(); ax.legend(frameon=False, ncol=5, fontsize=8, loc='lower right'); ax.set_xlabel('Productions')
ax.set_title("From antagonist to leading man: Rajinikanth's role alignment by career phase", loc='left', fontweight='bold'); fig.savefig(O + 'f3_alignment.png', dpi=200, bbox_inches='tight'); plt.close()
# 4 occupations (established only)
E = C[~C.occupation_category.isin(['Not established'])]; oc = E.occupation_category.value_counts()
fig, ax = plt.subplots(figsize=(8, 4.3)); band(ax)
colors = [cmap(0.0 + .9 * i / max(len(oc) - 1, 1)) for i in range(len(oc))]
ax.barh(oc.index[::-1], oc.values[::-1], color=[SAF if i % 2 == 0 else GRN for i in range(len(oc))][::-1], ec=NAV, lw=.4)
for i, v in enumerate(oc.values[::-1]): ax.text(v + .15, i, str(v), va='center', fontsize=8)
ax.set_title(f'What his characters do for a living (n = {len(E)} characters with established occupation)', loc='left', fontweight='bold', fontsize=10); ax.set_xlabel('Characters')
fig.savefig(O + 'f4_occupations.png', dpi=200, bbox_inches='tight'); plt.close()
# 5 heatmap phase x occupation
H = E.merge(F[['film_id', 'phase']], on='film_id'); hm = pd.crosstab(H.phase, H.occupation_category)
fig, ax = plt.subplots(figsize=(9.5, 4)); band(ax)
im = ax.imshow(hm.values, cmap=cmap2, aspect='auto'); ax.set_xticks(range(hm.shape[1])); ax.set_xticklabels(hm.columns, rotation=40, ha='right', fontsize=7.5)
ax.set_yticks(range(hm.shape[0])); ax.set_yticklabels([p[2:].split(' (')[0] for p in hm.index], fontsize=8)
for i in range(hm.shape[0]):
    for j in range(hm.shape[1]):
        if hm.values[i, j]: ax.text(j, i, hm.values[i, j], ha='center', va='center', color=NAV if hm.values[i, j] < 5 else 'white', fontsize=8)
ax.set_title('Occupation archetypes by career phase (established occupations only)', loc='left', fontweight='bold'); ax.spines[:].set_visible(False)
fig.savefig(O + 'f5_heatmap.png', dpi=200, bbox_inches='tight'); plt.close()
# 6 collaboration network
cnt = K[K.role.isin(['Director', 'Music director'])].groupby(['person', 'role']).film_id.nunique().reset_index(name='n').sort_values('n', ascending=False)
top = cnt[cnt.n >= 2].head(14); print(top.to_string())
fig, ax = plt.subplots(figsize=(7.6, 6.2)); band(ax); ax.set_xlim(-1.8, 1.8); ax.set_ylim(-1.5, 1.5); ax.set_aspect('equal'); ax.axis('off')
n = len(top)
for i, r in enumerate(top.itertuples()):
    a = 2 * math.pi * i / n + .3; x, y = 1.0 * math.cos(a), .95 * math.sin(a); colr = SAF if r.role == 'Director' else GRN
    ax.plot([0, x], [0, y], color=colr, lw=.8 + r.n * .45, alpha=.7, zorder=1)
    ax.add_patch(Circle((x, y), .05 + r.n * .006, color=colr, ec=NAV, lw=.8, zorder=2))
    ax.text(x * 1.32, y * 1.3, f'{r.person}\n({r.n} films)', ha='center', va='center', fontsize=7)
ax.add_patch(Circle((0, 0), .24, color=WHT, ec=NAV, lw=1.5, zorder=3)); chakra(ax, 0, 0, .2, .8); ax.text(0, -.31, 'Rajinikanth', ha='center', fontsize=9, fontweight='bold')
ax.text(-1.55, 1.38, 'Recurring collaborators (enriched subset)', fontweight='bold', fontsize=10); ax.text(-1.55, 1.28, 'saffron = director   green = music director', fontsize=7.5)
fig.savefig(O + 'f6_network.png', dpi=200, bbox_inches='tight'); plt.close()
# 7 ER diagram
fig, ax = plt.subplots(figsize=(9.5, 4.8)); band(ax); ax.set_xlim(0, 10); ax.set_ylim(0, 5.2); ax.axis('off')
boxes = {'films': (3.9, 2.6, 'film_id PK\nyear, title, language\ndirector, music_director\nphase, alignment\nconfidence', SAF), 'characters': (7.2, 3.3, 'character_id PK\nfilm_id FK\ncharacter_name\noccupation, category\nalignment', GRN),
 'cast_crew': (7.2, .7, 'film_id FK\nperson\nrole (director,\nmusic, co-star)', GRN), 'source_credits': (.5, 3.5, 'credit_id PK (v4)\nfilm_id FK\nsource_id FK', NAV),
 'people': (3.9, .1, 'person\nfilms, roles\nfirst/last year', SAFL), 'sources': (.5, 1.9, 'source_id PK\npublisher, url\ncaveats', NAVL), 'awards / milestones /\nbox_office / projects': (.5, .3, 'year, claim,\nsource_id FK,\nverification_status', GRNL)}
pos = {}
for k, (x, y, t, c) in boxes.items():
    h = 1.5 if k == 'films' else 1.2; w = 2.4
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle='round,pad=0.03', fc=c, ec=NAV, lw=1.2, alpha=.92)); ax.text(x + w / 2, y + h - .17, k, ha='center', va='top', fontsize=8.5, fontweight='bold', color=WHT if c in (NAV, GRN) else NAV)
    ax.text(x + w / 2, y + h - .45, t, ha='center', va='top', fontsize=6.8, color=WHT if c in (NAV, GRN) else NAV); pos[k] = (x + w / 2, y + h / 2)
for a, b in [('films', 'characters'), ('films', 'cast_crew'), ('source_credits', 'films'), ('cast_crew', 'people')]:
    ax.add_patch(FancyArrowPatch(pos[a], pos[b], arrowstyle='-|>', mutation_scale=9, color=NAV, lw=1, shrinkA=40, shrinkB=40))
for (x1,y1,x2,y2) in [(1.7,3.1,1.7,3.5),(1.7,1.5,1.7,1.9)]: ax.add_patch(FancyArrowPatch((x1,y1),(x2,y2), arrowstyle='-|>', mutation_scale=9, color=NAV, lw=1))
ax.set_title('Relational design of the dataset (CSV tables share film_id and source_id keys)', loc='left', fontweight='bold', fontsize=10, y=1.0)
fig.savefig(O + 'f7_er.png', dpi=200, bbox_inches='tight'); plt.close()
# 8 persona arc model
fig, ax = plt.subplots(figsize=(10, 3.9)); band(ax); ax.set_xlim(0, 12); ax.set_ylim(0, 4.4); ax.axis('off')
ph = [('1975-77', 'Apprentice', 'Antagonist /\nsupporting', 'rowdies, husbands,\nvillains'), ('1978-82', 'Rise', 'Working-class\nhero + doubles', 'winch operator,\nsmuggler, cop'),
      ('1983-89', 'Crossover', 'Hindi + Telugu\nstar, saint, cop', 'Raghavendra,\npolice inspectors'), ('1990-99', 'Mass-hero peak', 'Self-made\nunderdog', 'milkman, auto-driver,\nzamindar'),
      ('2000-16', 'Global / techno', 'Scientist, king,\nrobot', 'Chitti, psychiatrist,\nanimated king'), ('2017-26', 'Elder statesman', 'Community leader,\ncop, patriarch', 'Kabali, Kaala,\njailer')]
for i, (yrs, nm, per, ex) in enumerate(ph):
    x = .2 + i * 1.95; c = [SAF, WHT, GRN][i % 3]
    ax.add_patch(FancyBboxPatch((x, 1.2), 1.75, 2.4, boxstyle='round,pad=0.04', fc=c, ec=NAV, lw=1.2))
    tc = WHT if c == GRN else NAV
    ax.text(x + .875, 3.45, yrs, ha='center', fontsize=8, color=tc, fontweight='bold'); ax.text(x + .875, 3.1, nm, ha='center', fontsize=8.5, color=tc, fontweight='bold')
    ax.text(x + .875, 2.4, per, ha='center', fontsize=7.5, color=tc); ax.text(x + .875, 1.55, ex, ha='center', fontsize=6.8, color=tc, style='italic')
    if i < 5: ax.add_patch(FancyArrowPatch((x + 1.78, 2.4), (x + 1.95, 2.4), arrowstyle='-|>', mutation_scale=9, color=NAV))
chakra(ax, 6, .55, .4, 1)
ax.text(6.6, .55, 'Persona-arc model: six phases, one recurring figure - the self-made underdog', va='center', fontsize=8.5, fontweight='bold')
fig.savefig(O + 'f8_arc.png', dpi=200, bbox_inches='tight'); plt.close()
# cover chakra
fig, ax = plt.subplots(figsize=(3, 3)); ax.set_aspect('equal'); ax.axis('off'); ax.set_xlim(-1.1, 1.1); ax.set_ylim(-1.1, 1.1); chakra(ax, 0, 0, 1, 2.4)
fig.savefig(O + 'chakra.png', dpi=250, transparent=True, bbox_inches='tight'); plt.close()
print(yc.idxmax(), yc.max(), F.groupby('phase').size().to_dict())
