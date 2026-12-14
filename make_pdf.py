import pandas as pd
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_JUSTIFY, TA_CENTER
from reportlab.platypus import BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer, Image, Table, TableStyle, PageBreak, KeepTogether
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
FD = '/usr/share/fonts/truetype/dejavu/'
for n, f in [('DV', 'DejaVuSans.ttf'), ('DV-B', 'DejaVuSans-Bold.ttf'), ('DV-I', 'DejaVuSans-Oblique.ttf'), ('DVS', 'DejaVuSerif.ttf'), ('DVS-B', 'DejaVuSerif-Bold.ttf'), ('DVS-I', 'DejaVuSerif-Italic.ttf')]:
    pdfmetrics.registerFont(TTFont(n, FD + f))
pdfmetrics.registerFontFamily('DVS', normal='DVS', bold='DVS-B', italic='DVS-I', boldItalic='DVS-B')
pdfmetrics.registerFontFamily('DV', normal='DV', bold='DV-B', italic='DV-I', boldItalic='DV-B')
SAF, GRN, NAV = colors.HexColor('#FF9933'), colors.HexColor('#138808'), colors.HexColor('#000080')
D = '/home/claude/proj/data/'; G = '/home/claude/figs/'
F = pd.read_csv(D + 'films.csv').fillna(''); C = pd.read_csv(D + 'characters.csv').fillna(''); K = pd.read_csv(D + 'cast_crew.csv')
st = lambda **k: ParagraphStyle('x', **k)
body = st(fontName='DVS', fontSize=9.2, leading=13.6, alignment=TA_JUSTIFY, textColor=colors.HexColor('#1a1a2e'), spaceAfter=5)
h1 = st(fontName='DV-B', fontSize=14, leading=18, textColor=NAV, spaceBefore=10, spaceAfter=5)
h2 = st(fontName='DV-B', fontSize=10.5, leading=14, textColor=GRN, spaceBefore=7, spaceAfter=3)
cap = st(fontName='DV-I', fontSize=7.8, leading=10.5, textColor=NAV, spaceAfter=8)
small = st(fontName='DV', fontSize=7.4, leading=10, textColor=colors.HexColor('#222244'))
def P(t, s=body): return Paragraph(t, s)
def fig(n, w, c):
    from PIL import Image as PI
    iw, ih = PI.open(G + n).size
    return KeepTogether([Image(G + n, width=w * mm, height=w * mm * ih / iw), P(c, cap)])
# ---- numbers
n_f = len(F); n_c = len(C); lang = F.language.value_counts(); tam = lang['Tamil'] / n_f * 100
hindi = F[F.language == 'Hindi'].year; est = C[C.occupation != 'Not established']; n_est = len(est)
al = pd.crosstab(F.phase, F.rajini_alignment); ph = F.groupby('phase').size()
ph1 = F[F.phase.str.startswith('1')]; hero1 = (ph1.rajini_alignment == 'Hero').sum()
ph2 = F[F.phase.str.startswith('2')]; hero2 = (ph2.rajini_alignment == 'Hero').sum()
cat = est[est.occupation_category != 'Self / Guest'].occupation_category.value_counts()
dc = K[K.role == 'Director'].groupby('person').film_id.nunique().sort_values(ascending=False)
mc = K[K.role == 'Music director'].groupby('person').film_id.nunique().sort_values(ascending=False)
enr = (F.enrichment_confidence != 'not_enriched').sum()
# ---- page chrome
def chrome(c, d):
    w, h = A4
    for i, col in enumerate([SAF, colors.white, GRN]):
        c.setFillColor(col); c.setStrokeColor(NAV); c.setLineWidth(.3); c.rect(0, h - (i + 1) * 3 * mm, w, 3 * mm, fill=1, stroke=1 if col == colors.white else 0)
    c.setFont('DV', 7); c.setFillColor(NAV); c.drawString(18 * mm, 10 * mm, 'Five Decades of the Self-Made Underdog: a data-driven career tribute to Rajinikanth')
    c.drawRightString(w - 18 * mm, 10 * mm, f'{d.page}'); c.setStrokeColor(SAF); c.setLineWidth(1.2); c.line(18 * mm, 14 * mm, w - 18 * mm, 14 * mm)
def cover(c, d):
    w, h = A4; b = h / 3
    for i, col in enumerate([SAF, colors.white, GRN]):
        c.setFillColor(col); c.rect(0, h - (i + 1) * b, w, b, fill=1, stroke=0)
    c.setStrokeColor(NAV); c.setLineWidth(.6); c.line(0, h - b, w, h - b); c.line(0, h - 2 * b, w, h - 2 * b)
    c.setFillColor(NAV); c.setFont('DVS-B', 27); c.drawCentredString(w / 2, h - 52 * mm, 'Five Decades of the'); c.drawCentredString(w / 2, h - 66 * mm, 'Self-Made Underdog')
    c.setFont('DV', 11); c.drawCentredString(w / 2, h - 82 * mm, 'A data-driven career tribute to Rajinikanth, 1975-2026')
    c.drawImage(G + 'chakra.png', w / 2 - 24 * mm, h - 1.5 * b - 24 * mm, 48 * mm, 48 * mm, mask='auto')
    c.setFillColor(colors.white); c.setFont('DV-B', 10.5); c.drawCentredString(w / 2, h - 2 * b - 28 * mm, 'Research paper accompanying the Rajinikanth Career Tribute Dataset, v5')
    c.setFont('DV', 9.5); c.drawCentredString(w / 2, h - 2 * b - 37 * mm, 'Data status as of 14 December 2026 - a living project for an active artist')
    c.setFont('DV-I', 8.5); c.drawCentredString(w / 2, h - 2 * b - 58 * mm, 'Compiled from a source-indexed filmography, news reporting and recall-based enrichment;')
    c.drawCentredString(w / 2, h - 2 * b - 64 * mm, 'see Section 7 for what is and is not verified.')
doc = BaseDocTemplate('/home/claude/proj/Rajinikanth_Research_Paper.pdf', pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=18 * mm, bottomMargin=20 * mm, title='Five Decades of the Self-Made Underdog', author='Rajinikanth Career Tribute Project')
fr = Frame(18 * mm, 20 * mm, A4[0] - 36 * mm, A4[1] - 38 * mm, id='f')
doc.addPageTemplates([PageTemplate(id='cover', frames=[fr], onPage=cover), PageTemplate(id='main', frames=[fr], onPage=chrome)])
from reportlab.platypus import NextPageTemplate
S = [NextPageTemplate('main'), PageBreak()]
S += [P('Abstract', h1), P(f"This paper turns the public filmography of Rajinikanth, a still-active actor whose career began with <i>Apoorva Raagangal</i> (1975), into a relational dataset and reads it for patterns. After reconciling 186 source-listed credits into <b>{n_f} distinct productions</b> and {n_c} character records, we examine output over time, language, the move from antagonist to leading man, the occupations his characters hold, and the creative partnerships that recur. Three findings stand out. First, output is front-loaded: {ph.iloc[0]+ph.iloc[1]} of {n_f} productions fall in 1975-82, after which he makes fewer, larger films. Second, the antagonist phase is short: of {len(ph1)} productions in 1975-77, only {hero1} are leading-hero credits, while {hero2} of {len(ph2)} in 1978-82 are. Third, among the {n_est} characters whose occupation is established, {cat.index[0].lower()} roles are the largest group ({cat.iloc[0]}), followed by {cat.index[1].lower()} and {cat.index[2].lower()} ({cat.iloc[1]} each), with scientist and royal roles concentrated after 2000. We propose a six-phase persona-arc model and report current status, including the October 2026 release of <i>Jailer 2</i>. Because occupations and cast are recalled rather than citation-backed, all occupational findings are descriptive and should be treated as provisional.", body)]
S += [P('1. Introduction', h1), P("Career tributes usually list highlights. A dataset allows a different question: how did the kinds of people an actor plays change as his stardom changed? Rajinikanth is a useful case because his screen life spans antagonist parts in K. Balachander's films, working-class heroes, devotional and fantasy roles, Hindi-language crossovers, and large-scale science fiction. He is also still working, so this project is explicitly a living record rather than a memorial: new films, awards and box-office results are added as they occur, and every claim carries a verification status.", body),
      P("The work has three aims: (i) build a deduplicated, relational filmography; (ii) attach occupation, alignment and collaborator data to each role; (iii) show the resulting patterns with visuals in the colours of the Indian flag, as a tribute to the audience that has followed him across languages.", body)]
S += [P('2. Data and method', h1), P('2.1 Source reconciliation', h2),
      P(f"The starting point was a v4 workbook with 186 credits listed from a filmography index (S1), with Cinegraph, RajiniFans and IMDb registered for cross-checking. Six credits were alternate-language versions of productions already listed (a Tamil/Malayalam fantasy, a three-language action film, a Tamil/Telugu comedy-drama, and two Telugu versions), and were merged. Two 1978 films made in Kannada and Tamil by the same director were kept separate but linked. One narration credit (<i>Cinema Veeran</i>, 2017) is excluded from acting counts. The result is {n_f} productions; the figure is lower than the 170-plus films cited in official recognition of his career only because of different counting rules, and the dataset keeps both source credits and merged productions so either count can be reproduced.", body),
      P('2.2 Enrichment and confidence', h2),
      P(f"Each production was then enriched with director, music director, genre, principal co-stars and each character's occupation, where known. {enr} of {n_f} productions have enrichment, labelled <i>high</i> or <i>medium</i> confidence; the remaining {n_f-enr} are listing-only and left blank rather than guessed. {n_est} of {n_c} character records ({n_est/n_c*100:.0f}%) have an established occupation; the rest read 'Not established'. The enrichment is recalled, not cited row by row, with the exception of 2026 developments which were checked against news sources. This matters for interpretation: coverage is biased toward his best-known films, so occupation shares describe the <i>documented</i> roles, not every role.", body)]
t = Table([['Table 1. Dataset at a glance', ''], ['Source-listed credits (v4)', '186'], ['Distinct productions', str(n_f)], ['Character records', str(n_c)], ['Characters with established occupation', f'{n_est}'], ['Productions with enrichment', f'{enr}'], ['Co-star / crew links', str(len(K))], ['Tamil-language share of productions', f'{tam:.0f}%']], colWidths=[95 * mm, 30 * mm])
t.setStyle(TableStyle([('FONT', (0, 0), (-1, -1), 'DV', 8), ('FONT', (0, 0), (-1, 0), 'DV-B', 8.5), ('BACKGROUND', (0, 0), (-1, 0), SAF), ('SPAN', (0, 0), (1, 0)), ('TEXTCOLOR', (0, 0), (-1, -1), NAV), ('LINEBELOW', (0, 0), (-1, -1), .3, GRN), ('ALIGN', (1, 1), (1, -1), 'RIGHT'), ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#EAF5E8')])]))
S += [KeepTogether([t]), Spacer(1, 6)]
S += [P('3. Findings', h1), P('3.1 Output across five decades', h2),
      P(f"Annual output peaks early (Figure 1): 1978 alone has {int(F.groupby('year').size().max())} productions, and 1975-89 accounts for {ph.iloc[:3].sum()} of {n_f}. From 1990 the count falls to {ph.iloc[3]} in the decade, then {ph.iloc[4]} across 2000-16 and {ph.iloc[5]} across 2017-26. The shift reflects a change in kind as well as number: later films are single large releases rather than several per year. Tamil is the base language ({lang['Tamil']} productions, {tam:.0f}%), with Hindi ({lang['Hindi']}), Telugu ({lang['Telugu']}) and Kannada ({lang['Kannada']}) as the main other markets (Figure 2). Hindi credits run from {hindi.min()} to {hindi.max()}, concentrated in the 1980s and early 1990s.", body),
      fig('f1_timeline.png', 168, 'Figure 1. Productions per year, with six career phases (I-VI) shaded. Source: films.csv.'),
      fig('f2_language.png', 105, 'Figure 2. Primary language of the 180 productions.')]
S += [P('3.2 From antagonist to leading man', h2),
      P(f"The opening phase (1975-77) is dominated by supporting and antagonist work, including a village bully in <i>16 Vayathinile</i> and cruel husbands in K. Balachander's dramas. By 1978-82 the pattern has reversed: {hero2} of {len(ph2)} productions are leading-hero credits (Figure 3). Two roles in this phase show the formative blend of menace and sympathy: the double role in <i>Billa</i> (smuggler boss and his look-alike), and a winch operator in <i>Mullum Malarum</i>. Later phases keep the hero label almost throughout, with cameo and guest appearances rising in the crossover years (Hindi guest roles and 'Himself' appearances).", body),
      fig('f3_alignment.png', 160, 'Figure 3. Role alignment by phase. Alignment is a coarse editorial label (hero, antihero, supporting, villain, cameo/guest).')]
S += [P('3.3 What his characters do for a living', h2),
      P(f"Among the {n_est} characters with established occupations, appearances as himself account for {int((est.occupation_category=='Self / Guest').sum())}; of the rest, {cat.index[0].lower()} roles lead ({cat.iloc[0]}), followed by {cat.index[1].lower()} ({cat.iloc[1]}), {cat.index[2].lower()} ({cat.iloc[2]}) and {cat.index[3].lower()} ({cat.iloc[3]}). In Figure 5, police and authority roles recur in the rise, crossover and elder-statesman phases but are absent from 2000-16, when scientist, royal and professional parts take their place (<i>Chandramukhi</i>, <i>Enthiran</i>, <i>Kochadaiiyaan</i>, <i>Lingaa</i>). Because 'Not established' is the majority category, these are patterns in documented roles only.", body),
      fig('f4_occupations.png', 140, 'Figure 4. Occupation categories among characters with an established occupation.'),
      fig('f5_heatmap.png', 160, 'Figure 5. Occupation category by career phase (counts of characters).')]
S += [P('3.4 Recurring collaborators', h2),
      P(f"Within the enriched subset, the most frequent music director is {mc.index[0]} ({mc.iloc[0]} films), followed by {mc.index[1]} and {mc.index[2]} ({mc.iloc[1]} and {mc.iloc[2]}); Anirudh Ravichander has scored six films from <i>Petta</i> (2019) to <i>Jailer 2</i> (2026). Among directors, {dc.index[0]} ({dc.iloc[0]}) and {dc.index[1]} ({dc.iloc[1]}) lead, with Suresh Krissna, P. Vasu, K. S. Ravikumar and S. Shankar following (Figure 6). Counts are lower bounds, because director data exists for {int((F.director!='').sum())} productions only.", body),
      fig('f6_network.png', 120, 'Figure 6. Recurring directors and music directors (two or more films, enriched subset). Edge width scales with film count.')]
S += [P('4. A persona-arc model', h1),
      P("Combining phase, alignment and occupation gives a simple model of how his screen persona developed (Figure 7). In phase I he is the rough outsider; in II the working-class hero and the double-role trickster; in III a pan-Indian star who also plays saints and police; in IV the self-made underdog who earns authority (milkman to businessman, auto-driver to don, servant to heir); in V the persona is scaled up to science fiction and period spectacle; and in VI it settles into elder-statesman parts: community leaders, retired and active police, family patriarchs. The recurring figure is a man of modest origin who gains moral authority. The model is interpretive: it organises the data but is not a statistical test.", body),
      fig('f8_arc.png', 168, 'Figure 7. Six-phase persona-arc model with representative roles.')]
S += [P('5. The latest chapter', h1),
      P("As of 14 December 2026, <i>Jailer 2</i> (Nelson Dilipkumar; Anirudh Ravichander) has been released: theatrical release was 15 October 2026 after the original June 2026 target slipped. Trade coverage reported it as the first Tamil film past ₹800 crore worldwide gross within 18 days, with a later article citing ₹836 crore; these are trade estimates, not audited figures (sources S6, S7, S10). Next is <i>Dharman</i> (Ashwath Marimuthu), produced by Kamal Haasan's Raaj Kamal Films International, reportedly a stylish doctor role with a reported April 2027 target; and a Nelson-directed reunion with Kamal Haasan (<i>KH x RK</i>) is reported for Pongal 2028 (S7, S8, S9). All three are logged in <i>projects.csv</i> with check dates.", body)]
S += [P('6. Dataset design', h1), P("Data are stored as linked tables sharing <i>film_id</i> and <i>source_id</i> keys (Figure 8), so that dual and triple roles, alternate-language releases and co-stars can be queried without duplication. The same tables appear as CSV files and as sheets in the v5 workbook, whose Summary sheet recalculates headline counts with formulas. The dashboard searches the same data by character, occupation, title, director, music director or any co-star.", body),
      fig('f7_er.png', 160, 'Figure 8. Relational design of the dataset.')]
S += [P('7. Limitations and verification roadmap', h1),
      P(f"<b>Enrichment is not citation-backed.</b> Directors, music directors, co-stars and occupations were recalled, not cited; {n_f-enr} productions have none. Low-confidence entries are flagged. <b>Coverage bias.</b> Better-known films are better documented, which inflates the share of police, business and scientist roles relative to the many early films whose roles are 'Not established'. <b>Open duplicates.</b> One 1979 Telugu credit may be an alternate version of another film and was left separate. <b>Awards</b> are recalled and need citation against official lists. <b>Box office</b> is recorded only for <i>Jailer 2</i>; other figures vary too much between trade sources to state without citation. The repository ships <i>todo_enrichment.csv</i>, a worklist of the {n_f-enr} listing-only films, to be completed against RajiniFans (S3), IMDb (S4) and Cinegraph (S2), and <i>data_quality.csv</i>, which tracks every open issue.", body)]
S += [P('8. Conclusion', h1), P("Read as data, the career is a story of rapid early volume, a quick reversal from antagonist to hero, a long period in which a single persona (the underdog who earns authority) is reworked in new genres, and a late phase of fewer, bigger films that continues in 2026. The dataset is built so that others can correct it, cite it and extend it as the career continues.", body)]
S += [P('Appendix A. Selected landmark characters (established occupations, high confidence)', h1)]
lm = ['Mullum Malarum', 'Billa', 'Thalapathi', 'Annaamalai', 'Baashha', 'Padayappa', 'Chandramukhi', 'Sivaji: The Boss', 'Enthiran', 'Kabali', 'Kaala', 'Petta', 'Darbar', 'Jailer', 'Vettaiyan', 'Jailer 2']
A = C[C.film_title.isin(lm) & (C.occupation_confidence == 'high')].sort_values('year')
rows = [['Year', 'Film', 'Character', 'Occupation']] + [[str(r.year), r.film_title, Paragraph(r.character_name, small), Paragraph(r.occupation, small)] for r in A.itertuples()]
ta = Table(rows, colWidths=[12 * mm, 36 * mm, 48 * mm, 76 * mm], repeatRows=1)
ta.setStyle(TableStyle([('FONT', (0, 0), (-1, -1), 'DV', 7.4), ('FONT', (0, 0), (-1, 0), 'DV-B', 8), ('BACKGROUND', (0, 0), (-1, 0), GRN), ('TEXTCOLOR', (0, 0), (-1, 0), colors.white), ('TEXTCOLOR', (0, 1), (-1, -1), NAV), ('VALIGN', (0, 0), (-1, -1), 'TOP'), ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#FFF1E0')]), ('LINEBELOW', (0, 0), (-1, -1), .25, SAF)]))
S += [ta, PageBreak(), P('References and sources', h1)]
src = pd.read_csv(D + 'sources.csv').fillna('')
for r in src.itertuples():
    S.append(P(f"<b>{r.source_id}</b> - {r.publisher}: {r.title}. " + (f"<font color='#000080'>{r.url}</font>. " if r.url else '') + f"<i>{r.source_type}.</i> {r.scope_and_caveats}", small)); S.append(Spacer(1, 2.5))
doc.build(S)
