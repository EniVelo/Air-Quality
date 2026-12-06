"""Deterministic fictional stations and concentrations; no external observations."""
import json, math, random
from pathlib import Path
from datetime import datetime,timedelta,timezone
root=Path(__file__).resolve().parents[1]
rng=random.Random(50)
stations=[('TR01','Centre',41.3275,19.8187),('TR02','Blloku',41.3180,19.8170),('TR03','Lapraka',41.3410,19.7950),('TR04','Kombinat',41.3100,19.7700),('TR05','Kinostudio',41.3480,19.8450),('TR06','Lake area',41.3070,19.8250)]
start=datetime(2026,12,1,tzinfo=timezone.utc)
rows=[]
for hour in range(48):
    for i,(sid,name,lat,lon) in enumerate(stations):
        base=7+i*5+4*math.sin(hour/4+i)
        episode=max(0,1-abs(hour-31)/10)*(30+i*3)
        value=round(max(0,base+episode+rng.uniform(-2,2)),1)
        # A deterministic outage shows the missing-data policy.
        missing=sid=='TR03' and 27<=hour<=30
        rows.append({'schema_version':'0.1','station_id':sid,'timestamp':(start+timedelta(hours=hour)).isoformat().replace('+00:00','Z'),'pm25_ug_m3':None if missing else value,'quality':'missing' if missing else 'valid','source':'synthetic'})
output={'schema_version':'0.1','source':'synthetic','seed':50,'stations':[{'station_id':s,'name':n,'latitude':a,'longitude':o,'district':'Demo zone '+s[-1]} for s,n,a,o in stations],'readings':rows}
(root/'data/sample.json').write_text(json.dumps(output,indent=2)+'\n')
print(f'Generated {len(rows)} synthetic hourly records for {len(stations)} fictional stations')
