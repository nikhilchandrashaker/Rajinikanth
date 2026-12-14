import pandas as pd, re, os, json
SRC = '/mnt/user-data/uploads/Rajinikanth_Career_Tribute_v4.xlsx'
OUT = '/home/claude/proj/data'; os.makedirs(OUT, exist_ok=True)
x = pd.read_excel(SRC, sheet_name=None)
f = x['filmography_master_working'].fillna('')

CAT = dict(POL='Police / Law', CRI='Crime / Underworld', LAB='Worker / Labour', BUS='Business / Landed gentry',
 PRO='Professional', SCI='Scientist / Technology', ART='Artist / Entertainer', SPI='Spiritual / Mythic',
 RUR='Village / Rural leader', SRV='Service / Driver', ROY='Royal / Warrior', YTH='Youth / Unemployed',
 SELF='Self / Guest', UNK='Not established')
# ID|occupation(s) ; separated per character|cat(s)|alignment|director|music|genre|cast   (* after a value = recalled, lower confidence)
E = """
RK-001|Estranged husband (occupation not established)|UNK|Supporting|K. Balachander|M. S. Viswanathan|Drama|Kamal Haasan;Srividya;Jayasudha;Nagesh
RK-004|Wealthy playboy / heir|BUS|Villain|K. Balachander|M. S. Viswanathan|Drama|Kamal Haasan;Sridevi
RK-006|Husband and antagonist (occupation not established)|UNK|Villain|K. Balachander|M. S. Viswanathan|Drama|Sujatha;Kamal Haasan
RK-007||UNK|Supporting|Devaraj-Mohan*|Ilaiyaraaja*|Drama|Sivakumar;Sridevi
RK-012|Village bully / ruffian|CRI|Villain|Bharathiraja|Ilaiyaraaja|Drama|Kamal Haasan;Sridevi
RK-011|Village panchayat chairman|RUR|Supporting||||
RK-032|Winch operator (rope-car)|LAB|Hero|J. Mahendran|Ilaiyaraaja|Drama|Sarath Babu;Shoba;Fatafat Jayalakshmi
RK-036|Not established|UNK|Supporting|C. V. Rajendran*|Ilaiyaraaja|Drama|Kamal Haasan;Sripriya
RK-034|Not established|UNK|Hero|K. Balachander|M. S. Viswanathan|Drama|Saritha
RK-035|Not established|UNK|Hero|K. Balachander|M. S. Viswanathan|Drama|Saritha
RK-046|Musician (band performer)|ART|Hero|K. Balachander|M. S. Viswanathan|Musical drama|Kamal Haasan;Jayaprada
RK-052|Not established|UNK|Hero|S. P. Muthuraman|M. S. Viswanathan|Drama|
RK-044|Arabian-nights fantasy character|ROY|Hero|I. V. Sasi*|Ilaiyaraaja*|Fantasy|Kamal Haasan
RK-045|Arabian-nights fantasy character|ROY|Hero|I. V. Sasi*|Ilaiyaraaja*|Fantasy|Kamal Haasan
RK-055|Smuggler / international crime boss ; Working-class lookalike enlisted by police|CRI ; POL|Antihero|R. Krishnamoorthy*|M. S. Viswanathan*|Crime thriller|Sripriya
RK-062|Barber* ; Not established|SRV ; UNK|Hero|J. Mahendran|Ilaiyaraaja|Crime / drama|Sridevi;Deepa
RK-065|Village bull-tamer|RUR|Hero|S. P. Muthuraman|Ilaiyaraaja|Action|
RK-068|Office employee posing under a second identity ; Alter ego 'Indiran'|LAB|Hero|K. Balachander|M. S. Viswanathan|Comedy|Madhavi;Thengai Srinivasan;Kamal Haasan (cameo)
RK-072|Wealthy businessman and womanizer ; Son (profession not established)|BUS ; UNK|Antihero|S. P. Muthuraman|Ilaiyaraaja*|Drama|Saritha;Lakshmi;Menaka
RK-080|Police superintendent ; Not established ; Not established|POL ; UNK ; UNK|Hero|P. Jagannath*|Chandrabose*|Action|
RK-085|Police officer|POL|Hero|T. Rama Rao|Laxmikant-Pyarelal*|Action|Amitabh Bachchan;Hema Malini;Reena Roy;Danny Denzongpa;Pran
RK-091|Police inspector|POL|Hero|||Action|
RK-098|Not established|UNK|Hero|S. P. Muthuraman|Ilaiyaraaja|Drama|Radha;Karthik;Raghuvaran
RK-105|Hindu saint / spiritual leader (Raghavendra Swami)|SPI|Hero|S. P. Muthuraman|Ilaiyaraaja|Devotional|Lakshmi
RK-106|Police inspector|POL|Cameo|Prayag Raj|Laxmikant-Pyarelal*|Action|Amitabh Bachchan;Kamal Haasan
RK-114|Not established|UNK|Supporting|J. Om Prakash|Rajesh Roshan*|Drama|Rakesh Roshan;Hrithik Roshan (child)
RK-120|Servant / domestic worker*|SRV|Hero|S. P. Muthuraman|Ilaiyaraaja|Drama|Amala
RK-122|Village watchman*|RUR|Hero|Manobala*|Ilaiyaraaja||
RK-128|Not established ; Not established|UNK ; UNK|Hero|S. P. Muthuraman*|Ilaiyaraaja|Action|Prabhu;Suhasini;Khushbu
RK-129|Taxi driver / guide*|SRV|Hero|Dwight H. Little|Laxmikant-Pyarelal*|Adventure|Brett Stimely;Anna Nicholas;Charles Napier
RK-133|Not established|UNK|Hero|Amirtham|Ilaiyaraaja|Action|Shobana;Raghuvaran
RK-142|Not established|UNK|Supporting|Mukul S. Anand|Laxmikant-Pyarelal|Action|Amitabh Bachchan;Govinda;Kimi Katkar;Anupam Kher;Danny Denzongpa
RK-148|Slum-raised gang enforcer|CRI|Hero|Mani Ratnam|Ilaiyaraaja|Crime drama|Mammootty;Arvind Swami;Shobana;Srividya;Amrish Puri
RK-151|Milkman turned businessman|BUS|Hero|Suresh Krissna|Deva|Action / drama|Khushbu;Sarath Babu;Radha Ravi;Manorama
RK-152|Police officer (IPS)*|POL|Hero|S. P. Muthuraman*|Ilaiyaraaja*|Action|Khushbu
RK-154|Village zamindar / landlord|RUR|Hero|R. V. Udayakumar|Ilaiyaraaja|Family drama|Meena;Aishwarya;Napoleon;Goundamani
RK-155|Worker / labourer*|LAB|Hero|P. Vasu*|Ilaiyaraaja|Action|Roja;Raghuvaran;Goundamani
RK-156|Not established|UNK|Cameo|K. Natraj|Ilaiyaraaja||
RK-157|Not established|UNK|Hero|Suresh Krissna|Ilaiyaraaja|Action / drama|Meena;Roja;Raghuvaran
RK-158|Auto-rickshaw driver / underworld don|SRV|Hero|Suresh Krissna|Deva|Action|Nagma;Raghuvaran;Anandaraj;Charan Raj;Janagaraj
RK-161|Estate manager / servant* ; Zamindar (landowner)|SRV ; BUS|Hero|K. S. Ravikumar|A. R. Rahman|Romance / drama|Meena;Sarath Babu;Radha Ravi
RK-163|Heir who must spend a fortune ; Wealthy patriarch|BUS ; BUS|Hero|Sundar C.|Deva|Comedy / drama|Soundarya;Rambha;Jayasudha;Raghuvaran;Vijayakumar
RK-164|Village leader / landed family heir|RUR|Hero|K. S. Ravikumar|A. R. Rahman|Action / family|Ramya Krishnan;Soundarya;Sivaji Ganesan;Lakshmi;Nassar;Radha Ravi
RK-166|Spiritual seeker ; Divine voice (Mahavatar Babaji)|SPI ; SPI|Hero|Suresh Krissna|A. R. Rahman|Spiritual fantasy|Manisha Koirala;Ashish Vidyarthi;Goundamani
RK-167|Psychiatrist ; King (Vettaiyan Raja)|PRO ; ROY|Hero|P. Vasu|Vidyasagar|Horror / comedy|Jyothika;Nayanthara;Prabhu;Vadivelu;Nassar
RK-168|Software systems architect / philanthropist|PRO|Hero|S. Shankar|A. R. Rahman|Action / social|Shriya Saran;Suman;Vivek;Manivannan
RK-169|Film superstar (extended cameo)|ART|Cameo|P. Vasu|G. V. Prakash Kumar|Comedy / drama|Pasupathy;Meena;Nayanthara;Vadivelu
RK-170|Film superstar (extended cameo)|ART|Cameo|P. Vasu|G. V. Prakash Kumar|Comedy / drama|Jagapathi Babu;Meena;Nayanthara
RK-171|Roboticist / scientist ; Humanoid robot|SCI ; SCI|Hero|S. Shankar|A. R. Rahman|Science fiction|Aishwarya Rai Bachchan;Danny Denzongpa;Santhanam;Karunas
RK-172|Humanoid robot (CGI cameo)|SCI|Cameo|Anubhav Sinha|Vishal-Shekhar|Science fiction|Shah Rukh Khan;Kareena Kapoor;Arjun Rampal
RK-173|Warrior / commander ; King ; Warrior prince|ROY ; ROY ; ROY|Hero|Soundarya R. Ashwin|A. R. Rahman|Animated epic|Deepika Padukone;Sarathkumar;Jackie Shroff;Nassar;Aadhi;Shobana
RK-174|Petty thief / con man ; Maharaja (ex-Collector), 1939|CRI ; ROY|Hero|K. S. Ravikumar|A. R. Rahman|Action / period|Sonakshi Sinha;Anushka Shetty;Santhanam;Jagapathi Babu
RK-175|Former gangster turned Tamil community leader (Malaysia)|CRI|Hero|Pa. Ranjith|Santhosh Narayanan|Crime drama|Radhika Apte;Dhansika;Winston Chao;Kalaiyarasan
RK-176|Narrator|SELF|Cameo|||Documentary|
RK-177|Dharavi slum community leader|RUR|Hero|Pa. Ranjith|Santhosh Narayanan|Political drama|Nana Patekar;Huma Qureshi;Easwari Rao;Samuthirakani;Anjali Patil
RK-178|Roboticist / scientist ; Humanoid robot ; Mini-robot|SCI ; SCI ; SCI|Hero|S. Shankar|A. R. Rahman|Science fiction|Akshay Kumar;Amy Jackson;Adil Hussain;Sudhanshu Pandey
RK-179|Hostel warden (Petta Velan) / former gangster (Kaali)|PRO|Hero|Karthik Subbaraj|Anirudh Ravichander|Action|Vijay Sethupathi;Nawazuddin Siddiqui;Simran;Trisha;Sasikumar;Bobby Simha
RK-180|Mumbai police commissioner (IPS)|POL|Hero|A. R. Murugadoss|Anirudh Ravichander|Action|Nayanthara;Nivetha Thomas;Suniel Shetty;Prateik Babbar;Yogi Babu
RK-181|Village panchayat president*|RUR|Hero|Siva|D. Imman|Action / family|Nayanthara;Keerthy Suresh;Khushbu;Meena;Jagapathi Babu;Prakash Raj;Soori
RK-182|Retired jail superintendent ('Tiger')|POL|Hero|Nelson Dilipkumar|Anirudh Ravichander|Action / dark comedy|Ramya Krishnan;Vinayakan;Mohanlal (cameo);Shiva Rajkumar (cameo);Jackie Shroff;Tamannaah;Yogi Babu;Vasanth Ravi
RK-183|Businessman / community leader (Mumbai)*|BUS|Cameo|Aishwarya Rajinikanth|A. R. Rahman|Sports drama|Vishnu Vishal;Vikranth;Jeevitha Rajasekhar;Kapil Dev (cameo)
RK-184|Police superintendent, encounter specialist (IPS)|POL|Hero|T. J. Gnanavel|Anirudh Ravichander|Action thriller|Amitabh Bachchan;Fahadh Faasil;Rana Daggubati;Manju Warrier;Dushara Vijayan;Ritika Singh
RK-185|Labour-union leader / former smuggler (per v4 note; verify)|LAB|Hero|Lokesh Kanagaraj|Anirudh Ravichander|Action thriller|Nagarjuna;Soubin Shahir;Sathyaraj;Upendra;Shruti Haasan;Aamir Khan (cameo)
RK-186|Retired jailer, back in action (reported undercover)|POL|Hero|Nelson Dilipkumar|Anirudh Ravichander|Action / dark comedy|Mohanlal;Vinayakan;Vidya Balan;Vijay Sethupathi (cameo);Jatin Sarna
"""
enr = {}
for line in E.strip().splitlines():
    p = line.split('|'); p += [''] * (8 - len(p)); enr[p[0]] = p[1:8]

# alternate-language / dub groups -> one production (primary id first)
MERGE = {'RK-045': ['RK-044'], 'RK-069': ['RK-070', 'RK-071'], 'RK-169': ['RK-170'], 'RK-061': ['RK-095'], 'RK-053': ['RK-054']}
alias_of = {a: p for p, al in MERGE.items() for a in al}
SIB = {'RK-034': 'RK-035', 'RK-035': 'RK-034'}

def clean(v):
    v = (v or '').strip(); return v.rstrip('*').strip(), v.endswith('*')

def defalign(ct):
    c = ct.lower()
    if 'antagonist' in c: return 'Villain'
    if 'cameo' in c or 'guest' in c or 'narration' in c: return 'Cameo / guest'
    if c == 'supporting' or 'major supporting' in c: return 'Supporting'
    return 'Hero'

def phase(y):
    return ('1 Apprentice (1975-77)' if y <= 1977 else '2 Rise to stardom (1978-82)' if y <= 1982 else
            '3 Pan-Indian crossover (1983-89)' if y <= 1989 else '4 Mass-hero peak (1990-99)' if y <= 1999 else
            '5 Global / techno era (2000-16)' if y <= 2016 else '6 Elder-statesman era (2017-26)')

films, chars, cast, srcmap = [], [], [], []
fid_of = {}
prim = f[~f.credit_id.isin(alias_of)]
for _, r in prim.iterrows():
    cid = r.credit_id; fid = 'F%03d' % (len(films) + 1); fid_of[cid] = fid
    for a in MERGE.get(cid, []): fid_of[a] = fid
    occ, cat, al, d, m, g, c = (enr.get(cid, ['', '', '', '', '', '', '']) + [''] * 7)[:7]
    d, dq = clean(d); m, mq = clean(m)
    conf = 'not_enriched' if cid not in enr else ('medium' if (dq or mq or '*' in occ) else 'high')
    langs = [r.language] + [f.loc[f.credit_id == a, 'language'].iloc[0] for a in MERGE.get(cid, [])]
    versions = '; '.join(dict.fromkeys(langs))
    titles = [r.title] + [f.loc[f.credit_id == a, 'title'].iloc[0] for a in MERGE.get(cid, [])]
    films.append(dict(film_id=fid, year=int(r.year), title=r.title, language=r.language, language_versions=versions,
        alt_titles='; '.join(dict.fromkeys(titles[1:])), director=d, music_director=m, genre=g,
        rajini_role_type=r.credit_type, rajini_alignment=al or defalign(r.credit_type), phase=phase(int(r.year)),
        format=r['format'], sibling_film_id=SIB.get(cid, ''), source_credit_ids='; '.join([cid] + MERGE.get(cid, [])),
        enrichment_confidence=conf, release_status='Released', notes=r.counting_note))
    names = [n.strip() for n in re.split(r';', r.character_credit) if n.strip()] or ['(character not listed)']
    occs = [o.strip() for o in occ.split(';')] if occ else []
    cats = [k.strip() for k in cat.split(';')] if cat else []
    for i, n in enumerate(names):
        o = occs[i] if i < len(occs) else (occs[0] if len(occs) == 1 else 'Not established')
        k = cats[i] if i < len(cats) else (cats[0] if cats else 'UNK')
        o, oq = clean(o)
        chars.append(dict(character_id='C%03d' % (len(chars) + 1), film_id=fid, year=int(r.year), film_title=r.title,
            character_name=n, role_number=i + 1, roles_in_film=len(names), occupation=o or 'Not established',
            occupation_category=CAT[k] if o not in ('', 'Not established') or k != 'UNK' else CAT['UNK'],
            alignment=al or defalign(r.credit_type), role_type=r.credit_type,
            occupation_confidence=('not_established' if k == 'UNK' else 'medium' if (oq or cid in ('RK-161', 'RK-185')) else 'high' if cid in enr else 'not_established')))
    for role, who in (('Director', d), ('Music director', m)):
        if who: cast.append(dict(film_id=fid, film_title=r.title, year=int(r.year), person=who, role=role, confidence='medium' if (dq if role == 'Director' else mq) else 'high'))
    for n in [s.strip() for s in c.split(';') if s.strip()]:
        cast.append(dict(film_id=fid, film_title=r.title, year=int(r.year), person=n, role='Co-star / cast', confidence='medium'))
for _, r in f.iterrows():
    srcmap.append(dict(credit_id=r.credit_id, film_id=fid_of[r.credit_id], year=r.year, title=r.title, language=r.language,
        character_credit=r.character_credit, credit_type=r.credit_type, source_id=r.source_id, v4_status=r.verification_status,
        merged_into_production=('yes' if r.credit_id in alias_of else 'primary' if r.credit_id in MERGE else 'no')))
for ch in chars:
    n = ch['character_name']; tag = None
    if n.startswith('Himself'): tag = ('Film actor (appears as himself)', 'SELF')
    elif n.startswith('Inspector') or n.startswith('DCP'): tag = ('Police officer (rank in character name)', 'POL')
    elif n == 'Singer': tag = ('Singer (guest appearance)', 'ART')
    elif n == 'Narrator': tag = ('Narrator', 'SELF')
    if tag and ch['occupation'] in ('Not established', ''):
        ch.update(occupation=tag[0], occupation_category=CAT[tag[1]], occupation_confidence='high_from_character_name')
for t in films+chars:
    k='rajini_alignment' if 'rajini_alignment' in t else 'alignment'
    if t[k]=='Cameo': t[k]='Cameo / guest'
F = pd.DataFrame(films); C = pd.DataFrame(chars); K = pd.DataFrame(cast); SM = pd.DataFrame(srcmap)

# ---- Jailer 2 / current-status corrections (web-verified Dec 2026)
F.loc[F.title == 'Jailer 2', ['release_status', 'notes']] = ['Released 15 Oct 2026 (theatrical; Tamil, Telugu, Hindi, Kannada)', 'Web-verified Dec 2026; reported >Rs 800 crore worldwide gross (trade estimates).']
F.loc[F.title == 'Cinema Veeran', 'notes'] = 'Documentary narration; excluded from acting-film counts.'
F.loc[F.title == 'Ra.One', 'notes'] = 'CGI cameo as Chitti; counted as cameo.'
F['verification_status'] = F.enrichment_confidence.map({'high': 'enriched_from_recall_needs_citation', 'medium': 'enriched_low_confidence', 'not_enriched': 'listing_only'})
F.loc[F.title.isin(['Jailer 2']), 'verification_status'] = 'web_verified_2026'

# ---- projects (all web-verified Dec 2026)
P = pd.DataFrame([
 dict(project='Dharman (Thalaivar 173)', status='In production; reported target 14 Apr 2027', role='Lead (reportedly a doctor)', director='Ashwath Marimuthu', production='Raaj Kamal Films International (Kamal Haasan)', music='Anirudh Ravichander', cast_reported='Nayanthara; Simran; Sreeleela; Raashii Khanna', source_id='S6;S7;S8', last_checked='2026-12-14'),
 dict(project='KH x RK (Thalaivar 174)', status='Announced; reported to start 2027; reported Pongal 2028 target', role='Co-lead with Kamal Haasan', director='Nelson Dilipkumar', production='Raaj Kamal Films International', music='Anirudh Ravichander', cast_reported='Kamal Haasan', source_id='S7;S9', last_checked='2026-12-14')])
# ---- awards (recalled; cite official lists before publishing)
A = pd.DataFrame([
 (1984, 'Kalaimamani', 'Lifetime contribution to Tamil arts', 'Won', 'Government of Tamil Nadu', '', 'S0', 'recall_needs_citation'),
 (2000, 'Padma Bhushan', 'Civilian honour', 'Won', 'Government of India', '', 'S0', 'recall_needs_citation'),
 (2011, 'Chevalier Sivaji Ganesan Award', 'Excellence in cinema', 'Won', 'Government of Tamil Nadu', '', 'S0', 'recall_needs_citation'),
 (2014, 'IFFI Centenary Award', 'Indian Film Personality of the Year', 'Won', 'International Film Festival of India', '', 'S0', 'recall_needs_citation'),
 (2016, 'Padma Vibhushan', 'Civilian honour', 'Won', 'Government of India', '', 'S0', 'recall_needs_citation'),
 (2019, 'Dadasaheb Phalke Award', 'Lifetime contribution to Indian cinema', 'Won (announced Apr 2021)', 'Government of India', '', 'S0', 'recall_needs_citation'),
 (2025, 'IFFI 56 recognition for 50 years in cinema', 'Special recognition', 'Honoured', 'Government of India / IFFI', '', 'S2', 'v4_note_needs_crosscheck'),
 (1978, 'Tamil Nadu State Film Award - Special Prize', 'Special Prize', 'Won', 'Government of Tamil Nadu', 'Mullum Malarum', 'S1', 'source_listed_needs_crosscheck')],
 columns=['year', 'award_name', 'category', 'result', 'awarding_body', 'film_or_work', 'source_id', 'verification_status'])
# ---- milestones (v4 timeline + life/legacy facts + 2025-26 updates)
M = x['career_timeline'].copy(); M['source_id'] = 'S1;S2'; M['verification_status'] = 'v4_carried_forward'
extra = [
 (1950, 'Birth', 'Life', 'Born Shivaji Rao Gaekwad (12 Dec 1950), Bengaluru; later a bus conductor before entering cinema.', 'S0', 'recall_needs_citation'),
 (1975, 'Screen name', 'Life', 'Renamed Rajinikanth by director K. Balachander at his debut.', 'S0', 'recall_needs_citation'),
 (1978, 'Bairavi', 'Persona', "First film credited with the 'Superstar' billing in popular accounts.", 'S0', 'recall_needs_citation'),
 (1995, 'Baashha', 'Persona', 'Auto-driver-turned-don archetype; cultural reference point for the mass-hero template.', 'S0', 'recall_needs_citation'),
 (2005, 'Chandramukhi', 'Box office', 'Reported run of 800+ days in one Chennai theatre.', 'S0', 'recall_needs_citation'),
 (2016, 'Padma Vibhushan', 'Honour', "India's second-highest civilian honour.", 'S0', 'recall_needs_citation'),
 (2017, 'Political announcement', 'Public life', 'Announced intent to enter politics (Dec 2017); stood down from the plan in Dec 2020.', 'S0', 'recall_needs_citation'),
 (2025, 'Coolie', 'Release', 'Lokesh Kanagaraj action film; released 14 Aug 2025.', 'S0', 'recall_needs_citation'),
 (2026, 'Jailer 2', 'Box office', 'Released 15 Oct 2026; reported first Tamil film past Rs 800 crore worldwide gross (trade estimates).', 'S6;S10', 'web_verified_2026'),
 (2026, 'Dharman / KH x RK', 'Current projects', 'Dharman in production under Kamal Haasan banner; KH x RK reunion announced.', 'S7;S9', 'web_verified_2026')]
M = pd.concat([M, pd.DataFrame(extra, columns=['year', 'film_or_event', 'milestone_type', 'description', 'source_id', 'verification_status'])]).sort_values(['year']).reset_index(drop=True)
# ---- box office: only the web-verified row; others deliberately left for citation
B = pd.DataFrame([dict(film_title='Jailer 2', year=2026, territory='Worldwide', metric='Gross', amount='>800 crore (reported 836 crore in Dec 2026 coverage)', currency='INR', source='Daily Pioneer / Sacnilk via Sacnilk news', as_of_date='2026-12', estimate_or_confirmed='trade estimate', verification_status='web_verified_2026')])
# ---- sources
S = x['source_register'].copy()
more = [('S0', 'Compiler', 'Recall-based enrichment (directors, music, cast, occupations, awards)', '', 'Unsourced knowledge', 'Not citation-backed. Treat as a lead for verification, never as a citation.'),
 ('S6', 'Gulf News / Onmanorama / Esquire India', 'Jailer 2 release date coverage (Sep 2026)', 'https://gulfnews.com/entertainment/south-indian/jailer-2-release-date-revealed-rajinikanth-fans-can-mark-the-calendar-1.500663268', 'Established news', 'Release 15 Oct 2026.'),
 ('S7', 'Sacnilk', 'KHxRK / Dharman timelines; Jailer 2 gross', 'https://www.sacnilk.com/news/rajinikanth-and-kamal-haasans-khxrk-reportedly-eyes-pongal-2028-release-as-dharman-targets-april-14-2027', 'Trade portal', 'Reported dates, not official.'),
 ('S8', 'Pinkvilla', 'Dharman title and director confirmation (Jun 2026)', 'https://www.pinkvilla.com/entertainment/south/thalaivar173-titled-dharman-rajinikanth-set-to-play-a-stylish-doctor-ashwath-marimuthu-confirmed-as-director-1403912', 'Entertainment news', 'Role description reported.'),
 ('S9', 'Hollywood Reporter India', 'Rajinikanth confirms Jailer 2 wrap, Kamal Haasan projects', 'https://www.hollywoodreporterindia.com/features/insight/jailer-2-rajinikanth-confirms-shoot-complete-discusses-two-upcoming-collaborations-with-kamal-haasan', 'Established trade news', ''),
 ('S10', 'Daily Pioneer', 'Jailer 2 crosses Rs 800 crore worldwide', 'https://dailypioneer.com/entertainment/rajinikanths-jailer-2-crosses-rs-800-crore-worldwide-sets-tamil-cinema-box-office-record', 'News', 'Trade-reported gross within 18 days of release.')]
S = pd.concat([S, pd.DataFrame(more, columns=S.columns)])
# ---- people
pe = K.groupby('person').agg(films=('film_id', 'nunique'), roles=('role', lambda s: '; '.join(sorted(set(s)))), first_year=('year', 'min'), last_year=('year', 'max')).reset_index().sort_values(['films', 'person'], ascending=[False, True])
# ---- data quality log
Q = pd.DataFrame([
 ('DQ-01', 'Alternate-language versions', '6 source credits (RK-044, 054, 070, 071, 095, 170) merged into 5 existing productions; 186 credits -> 180 productions.', 'resolved'),
 ('DQ-02', 'Sibling films', 'Thappida Thala (Kannada) and Thappu Thalangal (Tamil), 1978, kept separate but linked via sibling_film_id.', 'resolved'),
 ('DQ-03', 'Unresolved parent', 'Andamaina Anubhavam (RK-047) flagged as possible alternate version in v4; parent not identified, kept separate.', 'open'),
 ('DQ-04', 'Non-acting credit', 'Cinema Veeran (2017) is documentary narration; excluded from acting counts.', 'resolved'),
 ('DQ-05', 'Stale status', 'v4 listed Jailer 2 as a 2026 credit without release facts; now released 15 Oct 2026.', 'resolved'),
 ('DQ-06', 'Enrichment coverage', 'Occupation/director/music/cast are filled only where known; others are marked Not established / blank, not guessed.', 'open'),
 ('DQ-07', 'Citations', 'No enrichment field is source-cited row by row except 2026 items. Cite against S1-S4 before publication.', 'open'),
 ('DQ-08', 'Missing credits', 'Cameos, dubbed versions and uncredited roles may be absent from S1; cross-check S3 (RajiniFans, numbered list) and S4 (IMDb).', 'open'),
 ('DQ-09', 'Box office', 'Only Jailer 2 recorded. Other grosses vary widely by source; left empty rather than guessed.', 'open')],
 columns=['issue_id', 'area', 'detail', 'status'])
for n, d in dict(films=F, characters=C, cast_crew=K, people=pe, awards=A, career_milestones=M, box_office=B, projects=P, sources=S, source_credits=SM, data_quality=Q).items():
    d.to_csv(f'{OUT}/{n}.csv', index=False, encoding='utf-8')
print(len(F), len(C), len(K), len(pe)); print(F.enrichment_confidence.value_counts().to_dict()); print(C.occupation_category.value_counts().to_dict())
