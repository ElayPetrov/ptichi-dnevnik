import json,re,subprocess,sys,time
from playwright.sync_api import sync_playwright
R=lambda **k:{**dict(id=0,date='2026-10-24',time='08:10',place='Копринка',count='',bg='',en='',la='',fam='',note='',h=0,s=1,p=0,beh=[],geo='42.6100,25.3000',photo=None),**k}
port=int(sys.argv[1]) if len(sys.argv)>1 else 8976;fails=0
def check(n,got,exp):
  global fails;ok=got==exp;fails+=not ok
  print(('PASS ' if ok else 'FAIL ')+n+('' if ok else f'\n     got {got!r}\n     exp {exp!r}'))
data=[R(id=1,bg='Кос',count='2',sess='s1',time='08:10',note='пееше, на "ореха"\nдълго'),R(id=2,bg='Кос',count='3',sess='s1',time='08:40',geo='42.6200,25.3100'),
      R(id=3,bg='Сойка',sess='s1',time='09:00',geo='42.6300,25.3150',h=1,s=0,beh=['храни се']),R(id=4,bg='Сива овесарка',u=1,sess='s1'),
      R(id=5,bg='Сврака',date='2026-10-25',time='17:20',place='Тюлбето',geo='42.6210,25.3920',count='~40'),R(id=6,bg='Кос',date='2026-10-26',time='',place='',geo=None)]
outs=[{'id':'s1','date':'2026-10-24','place':'Язовир Копринка, южен бряг','start':'08:00','end':'10:30','complete':True,'with':'Петър','upd':1}]
GEO=[];OFF=[False]
def gbif(route):
  u=route.request.url;GEO.append(u)
  if OFF[0]:return route.abort()
  lat=float(re.search(r'lat=([-\d.]+)',u).group(1))
  if abs(lat-45.2517)<.01: body=[{'id':'190','type':'Political','source':'http://www.naturalearthdata.com','title':'Serbia','isoCountryCode2Digit':'RS','distance':0},
      {'id':'SRB','type':'GADM0','title':'Serbia'},{'id':'SRB.6_1','type':'GADM1','title':'Južno-Bački'},{'id':'SRB.6.8_1','type':'GADM2','title':'Novi Sad'}]
  elif abs(lat-44.8186)<.01: body=[{'id':'190','type':'Political','title':'Serbia','isoCountryCode2Digit':'RS','distance':0},{'id':'SRB.1_1','type':'GADM1','title':'Grad Beograd'}]
  elif abs(lat-44.4268)<.01: body=[{'id':'177','type':'Political','title':'Romania','isoCountryCode2Digit':'RO','distance':0},{'id':'ROU.10_1','type':'GADM1','title':'Bucharest'}]
  elif abs(lat-42.48)<.01: body=[{'id':'33','type':'Political','title':'Bulgaria','isoCountryCode2Digit':'BG','distance':0.004},{'id':'210','type':'EEZ','title':'Bulgaria','isoCountryCode2Digit':'BG'}]
  else: body=[]
  route.fulfill(body=json.dumps(body),content_type='application/json')
srv=subprocess.Popen([sys.executable,'-m','http.server',str(port)],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
try:
 with sync_playwright() as p:
  b=p.chromium.launch();pg=b.new_page(viewport={'width':390,'height':844});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
  pg.route('https://api.gbif.org/**',gbif)
  pg.add_init_script("if(!localStorage.getItem('bird-journal-v3')){localStorage.setItem('bird-journal-v3',%s);localStorage.setItem('bird-journal-outings',%s);}"%(json.dumps(json.dumps(data,ensure_ascii=False)),json.dumps(json.dumps(outs,ensure_ascii=False))))
  pg.goto(f'http://localhost:{port}/ptichi-dnevnik.html');pg.wait_for_timeout(400)
  pg.click('#acct');pg.wait_for_timeout(150)
  check('E1 a „Към eBird“ button in the profile\'s „Данни“, next to Експорт CSV', (pg.evaluate("document.getElementById('ebird').previousElementSibling.id"),pg.evaluate("!!document.getElementById('ebird').closest('#dataSlot')")), ('exp',True))
  pg.evaluate("window.__f=[];offer=(n,c)=>__f.push([n,c]);0");pg.click('#acct');pg.click('#ebird');pg.wait_for_timeout(150)
  check('E2 the dialog says how many rows and lists, that unsure records stay out, and how to import', ('несигурно наблюдение не влиза' in pg.inner_text('#eb-txt'),'eBird Record Format (Extended)' in pg.inner_text('#eb-txt')), (True,True))
  pg.click('#eb-ok');pg.wait_for_timeout(300)
  f=pg.evaluate("__f");name,csv=f[0];rows=[l.split(',') for l in csv.strip().split('\n')]
  check('E3 one file „ebird.csv“, no header row, 19 columns in every row', (name,all(len(r)==19 for r in rows),rows[0][0]!='Common Name'), ('ebird.csv',True,True))
  out=[r for r in rows if r[8]=='10/24/2026']
  kos=[r for r in out if r[1]=='Turdus'][0]
  check('E4 the outing is one list: Traveling, 150 minutes, all reported, 2 observers, distance in miles, one place and point', (kos[12],kos[14],kos[15],kos[13],float(kos[16])>1,kos[5],kos[6],kos[7]),
    ('Traveling','150','Y','2',True,'Язовир Копринка; южен бряг','42.61000','25.30000'))
  check('E5 two records of one species in a list become one row with the counts added; date MM/DD/YYYY, start, province 24 and BG', (len(out),kos[3],kos[9],kos[10],kos[11]), (2,'5','08:00','24','BG'))
  check('E6 notes and behaviour go to the species comments, without quotes, commas or line breaks', kos[4], 'пееше; на ореха дълго')
  soj=[r for r in out if r[1]=='Garrulus'][0]
  check('E7 a bird only heard is marked, with its behaviour; no count means X', (soj[4],soj[3]), ('само чут | храни се','X'))
  sv=[r for r in rows if r[8]=='10/25/2026'][0]
  check('E8 a record outside an outing is its own Incidental list; „~40“ is 40', (sv[12],sv[3],sv[9],sv[15],sv[5]), ('Incidental','40','17:20','N','Тюлбето'))
  nog=[r for r in rows if r[8]=='10/26/2026'][0]
  check('E9 a record without coordinates still gets a province (your usual one) and a place label', (nog[10],nog[5],nog[6]), ('24','Без място',''))
  check('E10 unsure records stay out', any('Emberiza' in r[1] or 'Сива овесарка' in r[0] for r in rows), False)
  # ---- lists abroad (2026-11-28): the right country, and in Serbia its district, as eBird has them ----
  pg.evaluate("""OUTS.push({id:'s2',date:'2026-11-05',place:'Нови Сад, Дунав',start:'07:00',end:'09:00',complete:true,upd:1});saveOuts();
    const R=(o)=>({date:'2026-11-05',time:'07:30',place:'',count:'1',bg:'',en:'',la:'',fam:'',note:'',h:0,s:1,p:0,beh:[],photo:null,...o});
    OBS.push(R({id:21,bg:'Кос',sess:'s2',geo:'45.25170,19.83690'}),R({id:22,bg:'Сврака',sess:'s2',time:'08:10',geo:'45.25600,19.84500'}),
      R({id:23,bg:'Сврака',date:'2026-11-06',time:'10:00',place:'Калемегдан',geo:'44.81860,20.45000'}),R({id:24,bg:'Сойка',date:'2026-11-07',time:'11:00',place:'Букурещ',geo:'44.42680,26.10250'}),
      R({id:25,bg:'Голям корморан',date:'2026-11-08',time:'12:00',place:'в залива',geo:'42.48000,27.70000'}));save();0""")
  pg.click('#ebird');pg.wait_for_timeout(150)
  check('E12 the dialog says which lists are outside Bulgaria and that their country comes from GBIF, so it needs the internet',
    '4 списъка са извън България - държавата и областта им се взимат от GBIF, затова трябва интернет.' in pg.inner_text('#eb-txt'), True)
  pg.evaluate("__f=[]");pg.click('#eb-ok');pg.wait_for_timeout(1500)
  rows=[l.split(',') for l in pg.evaluate("__f[0][1]").strip().split('\n')]
  at=lambda d:sorted(set((r[10],r[11]) for r in rows if r[8]==d))
  check('E13 Serbia: country RS and the district (Novi Sad - South Bačka 06, Belgrade 00); Romania: RO, the region left to eBird; at sea off Burgas: BG and the nearest province; Bulgaria as before',
    (at('11/05/2026'),at('11/06/2026'),at('11/07/2026'),at('11/08/2026'),at('10/24/2026')), ([('06','RS')],[('00','RS')],[('','RO')],[('02','BG')],[('24','BG')]))
  check('E14 one question per place, not per record, and the dialog closes', (len(GEO),pg.evaluate("document.getElementById('ebDlg').open")), (4,False))
  n=len(GEO);pg.click('#ebird');pg.evaluate("__f=[]");pg.click('#eb-ok');pg.wait_for_timeout(800)
  check('E15 the answers stay on the phone - exporting again asks nothing', (len(GEO)-n,len(pg.evaluate("__f"))), (0,1))
  pg.evaluate("GEOC={};localStorage.removeItem('bird-journal-geoc')");OFF[0]=True
  pg.click('#ebird');pg.evaluate("__f=[]");pg.click('#eb-ok');pg.wait_for_timeout(1500)
  rows=[l.split(',') for l in pg.evaluate("__f[0][1]").strip().split('\n')]
  check('E16 no connection: the file still comes, those lists without country or region, and the dialog stays open to say so',
    (at('11/05/2026'),at('10/24/2026'),pg.evaluate("document.getElementById('ebDlg').open"),'4 места извън България останаха без държава и област - GBIF не отговори.' in pg.inner_text('#eb-txt')),
    ([('','')],[('24','BG')],True,True))
  pg.evaluate("document.getElementById('ebDlg').close()");OFF[0]=False
  check('E11 no page errors', errs, [])
  b.close()
finally: srv.terminate()
print('FAILURES:',fails)
