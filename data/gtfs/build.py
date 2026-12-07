import csv, json, collections, os, sys
# Uso: python3 data/gtfs/build.py <carpeta_gtfs_descomprimida>
U=(sys.argv[1] if len(sys.argv)>1 else 'data/gtfs/raw').rstrip('/')+'/'
OUT=os.path.join(os.path.dirname(__file__),'..','..','app','rp-data.json')
def rd(f): return csv.DictReader(open(U+f, encoding='utf-8-sig'))
routes={r['route_id']:r for r in rd('routes.txt')}
trips={t['trip_id']:t for t in rd('trips.txt')}
def hm(s): h,m,sec=s.split(':'); return int(h)*60+int(m)+int(sec)/60
# frecuencias por viaje
freq=collections.defaultdict(list)
for f in rd('frequencies.txt'):
    freq[f['trip_id']].append((hm(f['start_time']),hm(f['end_time']),int(f['headway_secs'])/60))
# elegir viaje representativo por ruta+dirección: servicio L que cubra 8:00, si no el de mayor cobertura
cand=collections.defaultdict(list)
for tid,t in trips.items(): cand[(t['route_id'],t['direction_id'])].append(tid)
# Metro y tren no traen frequencies.txt: traen cada viaje con su horario. Contamos paraderos e inicio de esos viajes.
rail=set(tid for tid,t in trips.items() if routes[t['route_id']]['route_type']!='3')
nst=collections.Counter(); start={}
with open(U+'stop_times.txt',encoding='utf-8-sig') as fh:
    next(fh)
    for line in fh:
        tid,arr,_,_,sq=line.split(',',5)[:5]
        if tid in rail:
            nst[tid]+=1
            if sq=='1': start[tid]=hm(arr)
rep={}
for k,tids in cand.items():
    best=None;score=-1
    for tid in tids:
        sv=trips[tid]['service_id']; fs=freq.get(tid,[])
        if tid in rail:  # el viaje que para en todas las estaciones (no Ruta Roja/Verde), de día hábil, cerca de las 8:00
            sc=nst[tid]*1000+(3 if sv in('L','LJ') else 0)*100+(50 if 420<=start.get(tid,0)<=540 else 0)
        else:
            sc=(3 if sv=='L' else 1 if sv in('LJ',) else 0)*10 + (5 if any(a<=480<b for a,b,_ in fs) else 0)
        if sc>score: best,score=tid,sc
    rep[k]=best
want=set(rep.values())
seq=collections.defaultdict(list)
with open(U+'stop_times.txt',encoding='utf-8-sig') as fh:
    for r in csv.DictReader(fh):
        if r['trip_id'] in want: seq[r['trip_id']].append((int(r['stop_sequence']),r['stop_id'],hm(r['arrival_time'])))
stops={}
for s in rd('stops.txt'):
    stops[s['stop_id']]=s
used=set(sid for v in seq.values() for _,sid,_ in v)
idx={}; S=[]
for sid in sorted(used):
    s=stops.get(sid)
    if not s or not s['stop_lat']: continue
    name=s['stop_name']
    if name.startswith(sid+'-'): name=name[len(sid)+1:]
    idx[sid]=len(S); S.append([sid,name,round(float(s['stop_lat']),5),round(float(s['stop_lon']),5)])
# frecuencias por día (L/S/D) agregadas sobre todos los viajes de la ruta-dir
SVMAP={'L':('L','LJ'),'S':('S',),'D':('D','F')}
def windows(k,sv):
    w=[]
    for tid in cand[k]:
        if trips[tid]['service_id']==sv or (sv=='L' and trips[tid]['service_id']=='LJ'):
            w+= [(round(a),round(b),round(h,1)) for a,b,h in freq.get(tid,[])]
    if not w:  # sin frecuencias publicadas (Metro, tren): frecuencia = 60 / viajes que salen en cada hora
        # ponytail: suma Ruta Roja + Verde como si pararan en todas; en estaciones con ruta expresa la espera real es algo mayor
        st=[start[t] for t in cand[k] if t in start and trips[t]['service_id'] in SVMAP[sv]]
        for h in range(300,1440,60):
            n=sum(1 for x in st if h<=x<h+60)
            if n: w.append((h,h+60,round(60/n,1)))
    w=sorted(set(w)); return w
R=[]
for (rid,d),tid in sorted(rep.items()):
    r=routes[rid]; v=sorted(seq.get(tid,[]))
    if len(v)<2: continue
    t0=v[0][2]; s_=[];t_=[]
    for _,sid,tm in v:
        if sid in idx: s_.append(idx[sid]); t_.append(round(tm-t0,1))
    R.append({"r":r['route_short_name'],"c":r['route_color'],"m":1 if r['route_type']=='1' else (2 if r['route_type']=='0' else 0),
              "h":trips[tid]['trip_headsign'],"s":s_,"t":t_,
              "f":{"L":windows((rid,d),'L'),"S":windows((rid,d),'S'),"D":windows((rid,d),'D')}})
json.dump({"v":"GTFS DTPM "+open(U+"feed_info.txt",encoding="utf-8-sig").read().splitlines()[1].split(",")[-1],"stops":S,"routes":R},open(OUT,'w'),ensure_ascii=False,separators=(',',':'))
print(len(S),'stops',len(R),'route-dirs', sum(len(x['s']) for x in R),'entries')
import os; print(os.path.getsize(OUT)/1e6,'MB')

# ---- Recorridos por calle (shapes.txt) -> app/rp-shapes.json, alineado con "routes" ----
# Cada ruta: [polilínea codificada (formato Google, 5 decimales), índice del punto de la forma para cada paradero]
import math
def dp(pts,tol):  # Douglas-Peucker iterativo, tol en metros
    if len(pts)<3: return list(range(len(pts)))
    def xy(p): return (p[1]*93000*math.cos(math.radians(33.45)), p[0]*111000)
    P=[xy(p) for p in pts]; keep=[False]*len(P); keep[0]=keep[-1]=True; st=[(0,len(P)-1)]
    while st:
        a,b=st.pop(); (x1,y1),(x2,y2)=P[a],P[b]; dx,dy=x2-x1,y2-y1; L=math.hypot(dx,dy) or 1e-9; md,mi=0,-1
        for i in range(a+1,b):
            d=abs(dy*(P[i][0]-x1)-dx*(P[i][1]-y1))/L
            if d>md: md,mi=d,i
        if md>tol: keep[mi]=True; st+=[(a,mi),(mi,b)]
    return [i for i,k in enumerate(keep) if k]
def enc(pts):
    out=[];pl=pa=0
    for la,lo in pts:
        a,b=round(la*1e5),round(lo*1e5)
        for v in (a-pl,b-pa):
            v=~(v<<1) if v<0 else v<<1
            while v>=0x20: out.append(chr((0x20|(v&0x1f))+63)); v>>=5
            out.append(chr(v+63))
        pl,pa=a,b
    return ''.join(out)
shp=collections.defaultdict(list)
for r in rd('shapes.txt'): shp[r['shape_id']].append((int(r['shape_pt_sequence']),float(r['shape_pt_lat']),float(r['shape_pt_lon'])))
SH=[]; npts=0; ANCH=[]
for (rid,d),tid in sorted(rep.items()):
    v=sorted(seq.get(tid,[]))
    if len(v)<2: continue
    raw=[(a,b) for _,a,b in sorted(shp.get(trips[tid]['shape_id'],[]))]
    if len(raw)<2: SH.append(None); continue
    # 1) amarrar cada paradero a la forma completa: candidatos = mínimos locales cercanos;
    #    se elige la secuencia en orden (no retrocede) con menor distancia total (programación dinámica)
    st=[S[idx[sid]] for _,sid,_ in v if sid in idx]; cand=[]
    for s in st:
        D=[math.hypot((p[0]-s[2])*111000,(p[1]-s[3])*93000) for p in raw]
        c=[q for q in range(len(D)) if D[q]<300 and (q==0 or D[q]<=D[q-1]) and (q==len(D)-1 or D[q]<=D[q+1])]
        c=sorted(c,key=lambda q:D[q])[:6] or [min(range(len(D)),key=D.__getitem__)]
        cand.append([(q,D[q]) for q in sorted(c)])
    cost=[[d for _,d in cand[0]]]; back=[[None]*len(cand[0])]
    for i in range(1,len(cand)):
        cr=[];br=[]
        for q,d in cand[i]:
            opts=[(cost[i-1][m]+(0 if pq<=q else 1e6),m) for m,(pq,_) in enumerate(cand[i-1])]
            c0,m=min(opts); cr.append(c0+d); br.append(m)
        cost.append(cr); back.append(br)
    m=min(range(len(cost[-1])),key=cost[-1].__getitem__); gr=[]
    for i in range(len(cand)-1,-1,-1): gr.append(cand[i][m][0]); m=back[i][m]
    gr.reverse()
    for i in range(1,len(gr)): gr[i]=max(gr[i],gr[i-1])
    # 2) simplificar entre paraderos, conservando sus puntos
    cuts=sorted(set([0,len(raw)-1]+gr)); keep=set(cuts)
    for a,b in zip(cuts,cuts[1:]): keep.update(a+i for i in dp(raw[a:b+1],7))
    keep=sorted(keep); pos={q:i for i,q in enumerate(keep)}
    pts=[raw[q] for q in keep]; g=[pos[q] for q in gr]
    SH.append([enc(pts),g]); npts+=len(pts)
    ANCH+= [math.hypot((pts[q][0]-s[2])*111000,(pts[q][1]-s[3])*93000) for q,s in zip(g,st)]
OUT2=os.path.join(os.path.dirname(__file__),'..','..','app','rp-shapes.json')
json.dump(SH,open(OUT2,'w'),ensure_ascii=False,separators=(',',':'))
ANCH.sort(); p99=ANCH[int(len(ANCH)*.99)]
assert p99<150, f'paraderos mal amarrados a la forma: p99={p99:.0f} m'
print(npts,'puntos de forma · p99 paradero-calle',round(p99),'m ·',os.path.getsize(OUT2)/1e6,'MB')
