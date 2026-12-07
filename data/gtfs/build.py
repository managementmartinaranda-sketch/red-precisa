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
rep={}
for k,tids in cand.items():
    best=None;score=-1
    for tid in tids:
        sv=trips[tid]['service_id']; fs=freq.get(tid,[])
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
def windows(k,sv):
    w=[]
    for tid in cand[k]:
        if trips[tid]['service_id']==sv or (sv=='L' and trips[tid]['service_id']=='LJ'):
            w+= [(round(a),round(b),round(h,1)) for a,b,h in freq.get(tid,[])]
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
json.dump({"v":open(U+"feed_info.txt",encoding="utf-8-sig").read().splitlines()[1].split(",")[-1],"stops":S,"routes":R},open(OUT,'w'),ensure_ascii=False,separators=(',',':'))
print(len(S),'stops',len(R),'route-dirs', sum(len(x['s']) for x in R),'entries')
import os; print(os.path.getsize(OUT)/1e6,'MB')
