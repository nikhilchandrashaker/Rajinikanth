import pandas as pd, json, os, shutil
D='/home/claude/proj/data/'
F=pd.read_csv(D+'films.csv').fillna(''); C=pd.read_csv(D+'characters.csv').fillna(''); K=pd.read_csv(D+'cast_crew.csv')
films=[]
for r in F.itertuples():
    ch=[[c.character_name,c.occupation,c.occupation_category,c.occupation_confidence] for c in C[C.film_id==r.film_id].itertuples()]
    cast=[[k.person,k.role] for k in K[(K.film_id==r.film_id)&(K.role=='Co-star / cast')].itertuples()]
    v=r.release_status if r.release_status!='Released' else ''
    films.append(dict(id=r.film_id,y=int(r.year),t=r.title,alt=r.alt_titles,l=r.language,lv=r.language_versions,d=r.director,m=r.music_director,g=r.genre,ph=r.phase,ch=ch,cast=cast,v=v))
ppl=[[p,'; '.join(sorted(set(g.role))),sorted(set(g.film_id))] for p,g in K.groupby('person')]
est=int((C.occupation!='Not established').sum())
data=dict(films=films,people=ppl,nch=len(C),nocc=est)
html=open('/home/claude/dash_tpl.html').read().replace('__DATA__',json.dumps(data,ensure_ascii=False,separators=(',',':')))
os.makedirs('/home/claude/proj/dashboard',exist_ok=True); os.makedirs('/mnt/user-data/outputs',exist_ok=True)
open('/home/claude/proj/dashboard/index.html','w').write(html); open('/mnt/user-data/outputs/rajinikanth_dashboard.html','w').write(html)
print(len(html)//1024,'KB',len(ppl))
