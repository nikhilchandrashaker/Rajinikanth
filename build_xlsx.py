import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter as L
D = '/home/claude/proj/data/'
names = ['films', 'characters', 'cast_crew', 'people', 'awards', 'career_milestones', 'box_office', 'projects', 'source_credits', 'sources', 'data_quality']
T = {n: pd.read_csv(D + n + '.csv').fillna('') for n in names}
# worklist of films still needing occupation/director/cast research
F = T['films']; todo = F[F.enrichment_confidence == 'not_enriched'][['film_id', 'year', 'title', 'language', 'rajini_role_type']].copy()
todo['to_find'] = 'character occupation; director; music; main cast'; todo['check_first'] = 'S3 RajiniFans; S4 IMDb; S2 Cinegraph'
todo.to_csv(D + 'todo_enrichment.csv', index=False)
SAF, GRN, NAVY = 'FF9933', '138808', '000080'
wb = Workbook(); ws = wb.active; ws.title = 'Summary'
hdr = Font(name='Arial', bold=True, color='FFFFFF'); base = Font(name='Arial', size=10)
def sheet(name, df):
    s = wb.create_sheet(name)
    s.append(list(df.columns))
    for r in df.itertuples(index=False): s.append([v if not isinstance(v, float) or v == v else '' for v in r])
    for c in s[1]: c.font = hdr; c.fill = PatternFill('solid', fgColor=NAVY if name in ('films', 'characters') else GRN); c.alignment = Alignment(wrap_text=True, vertical='center')
    for row in s.iter_rows(min_row=2):
        for c in row: c.font = base
    for i, col in enumerate(df.columns, 1):
        w = max([len(str(col))] + [len(str(v)) for v in df[col].head(200)]); s.column_dimensions[L(i)].width = min(max(10, w + 2), 48)
    s.freeze_panes = 'A2'; s.auto_filter.ref = s.dimensions
    return s
for n in names: sheet(n, T[n])
sheet('todo_enrichment', todo)
# ---------- Summary with formulas
ws['A1'] = 'Rajinikanth Career Tribute Dataset  v5'; ws['A1'].font = Font(name='Arial', bold=True, size=16, color=NAVY)
ws['A2'] = 'Living dataset: 1975 - Dec 2026. Counts below are live formulas over the data sheets.'; ws['A2'].font = Font(name='Arial', italic=True, size=10)
def col(sheetname, header):
    return L(list(T[sheetname].columns).index(header) + 1)
rows = [('Source-listed credits (v4)', "=COUNTA(source_credits!A:A)-1"), ('Distinct productions (after merging alternate-language versions)', "=COUNTA(films!A:A)-1"),
        ('Character records', "=COUNTA(characters!A:A)-1"),
        ('Characters with an established occupation', f"=B7-COUNTIF(characters!${col('characters','occupation')}$2:${col('characters','occupation')}$500,\"Not established\")"),
        ('Occupation coverage', "=B8/B7"), ('Films with enriched director/music/cast', f"=B6-COUNTIF(films!${col('films','enrichment_confidence')}$2:${col('films','enrichment_confidence')}$400,\"not_enriched\")"),
        ('Co-star / crew link rows', "=COUNTA(cast_crew!A:A)-1"), ('Unique people', "=COUNTA(people!A:A)-1")]
ws['A4'] = 'Headline numbers'; ws['A4'].font = Font(name='Arial', bold=True, color='FFFFFF'); ws['A4'].fill = PatternFill('solid', fgColor=SAF); ws['B4'].fill = PatternFill('solid', fgColor=SAF)
for i, (a, b) in enumerate(rows, 5):
    ws.cell(i, 1, a); ws.cell(i, 2, b)
ws['B9'].number_format = '0.0%'
# fix row refs: occupancy rows start at 5 -> B7 = characters, B8 = established, B9 = coverage
ws['B9'] = '=B8/B7'
r0 = 15
def block(title, items, rng, r):
    ws.cell(r, 1, title).font = Font(name='Arial', bold=True, color='FFFFFF')
    for c in (1, 2): ws.cell(r, c).fill = PatternFill('solid', fgColor=GRN)
    for i, it in enumerate(items, r + 1):
        ws.cell(i, 1, it); ws.cell(i, 2, f'=COUNTIF({rng},A{i})')
    return r + len(items) + 2
lang = sorted(F.language.unique()); phases = sorted(F.phase.unique()); al = sorted(F.rajini_alignment.unique())
C = T['characters']; cats = sorted(C.occupation_category.unique())
fc = lambda h: f"films!${col('films',h)}$2:${col('films',h)}$400"; cc = lambda h: f"characters!${col('characters',h)}$2:${col('characters',h)}$500"
r = block('Films by primary language', lang, fc('language'), r0)
r = block('Films by career phase', phases, fc('phase'), r)
r = block('Films by Rajinikanth role alignment', al, fc('rajini_alignment'), r)
r = block('Characters by occupation category', cats, cc('occupation_category'), r)
ws.column_dimensions['A'].width = 62; ws.column_dimensions['B'].width = 14
for row in ws.iter_rows(min_row=5):
    for c in row:
        if c.font == Font(): c.font = base
        if c.font.name != 'Arial': c.font = Font(name='Arial', size=10, bold=c.font.bold, color=c.font.color)
r += 1
ws.cell(r, 1, 'Reading guide: enrichment_confidence = high / medium (recalled, needs citation) / not_enriched (listing only). See data_quality and sources sheets.').font = Font(name='Arial', italic=True, size=9)
wb.save('/home/claude/proj/Rajinikanth_Career_Tribute_v5.xlsx')
