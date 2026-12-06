from pathlib import Path
from datetime import datetime, timezone
from threading import RLock
from time import perf_counter
import json
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from .aqi import nowcast, pm25_index

ROOT=Path(__file__).resolve().parents[1]
DATA=json.loads((ROOT/'data/sample.json').read_text())
STATIONS={s['station_id']:s for s in DATA['stations']}
TIMES=sorted({r['timestamp'] for r in DATA['readings']})
ROWS={(r['station_id'],r['timestamp']):r for r in DATA['readings']}
lock=RLock()
state={'cursor':23,'last_processing_ms':0.0}
app=FastAPI(title='Tirana Air | T5-C checkpoint',version='0.1.0',description='Synthetic local demonstration. PM2.5-only US EPA NowCast; no real observations or trained forecasts.')
UI_DIR=ROOT/'app/static'
if UI_DIR.is_dir():
    app.mount('/static',StaticFiles(directory=UI_DIR),name='static')

def station_result(sid,cursor):
    values=[ROWS[(sid,TIMES[i])]['pm25_ug_m3'] for i in range(cursor,max(-1,cursor-12),-1)]
    concentration=nowcast(values)
    row=ROWS[(sid,TIMES[cursor])]
    latest=next((i for i in range(cursor,-1,-1) if ROWS[(sid,TIMES[i])]['pm25_ug_m3'] is not None),None)
    result={**STATIONS[sid], 'timestamp':TIMES[cursor], 'source':'synthetic', 'pm25_ug_m3':row['pm25_ug_m3'],
            'nowcast_ug_m3':round(concentration,2) if concentration is not None else None,
            'valid_hours_12':sum(v is not None for v in values),
            'data_age_hours_simulated':cursor-latest if latest is not None else None,
            'aqi_method':'US EPA PM2.5 NowCast; PM2.5 sub-index only',
            'aqi':None,'category':'Insufficient recent data','color':'#66788a','warning_level':'unknown'}
    if concentration is not None:
        result.update(pm25_index(concentration))
        result['warning_level']='elevated' if result['aqi']>100 else 'none'
    return result

@app.get('/',include_in_schema=False)
def home():
    if (UI_DIR/'index.html').is_file():
        return FileResponse(UI_DIR/'index.html')
    return RedirectResponse('/docs')

@app.get('/api/health')
def health(): return {'status':'ok','mode':'synthetic-demo','schema_version':'0.1'}

@app.get('/api/current')
def current():
    with lock:
        t=perf_counter(); c=state['cursor']
        stations=[station_result(s,c) for s in STATIONS]
        state['last_processing_ms']=round((perf_counter()-t)*1000,3)
        return {'source':'synthetic','city':'Tirana','simulated_time':TIMES[c], 'cursor':c,'last_cursor':len(TIMES)-1,'stations':stations,'processing_ms':state['last_processing_ms']}

@app.get('/api/stations/{sid}/history')
def history(sid:str):
    if sid not in STATIONS: raise HTTPException(404,'Unknown station')
    with lock:
        return {'source':'synthetic','station_id':sid,'readings':[station_result(sid,c) for c in range(max(0,state['cursor']-23),state['cursor']+1)]}

@app.get('/api/stations/{sid}/forecast')
def forecast(sid:str):
    if sid not in STATIONS: raise HTTPException(404,'Unknown station')
    with lock:
        c=state['cursor']; value=ROWS[(sid,TIMES[c])]['pm25_ug_m3']
        # Persistence stub uses only the current reading; never looks at future rows.
        from datetime import timedelta
        t=datetime.fromisoformat(TIMES[c].replace('Z','+00:00'))
        return {'station_id':sid,'source':'synthetic-persistence-stub','model_version':'stub-v0','is_stub':True,
                'issued_at':TIMES[c],'available':value is not None,
                'forecasts':[{'valid_at':(t+timedelta(hours=h)).isoformat(),'pm25_ug_m3':value} for h in range(1,7)] if value is not None else []}

@app.get('/api/warnings')
def warnings():
    snapshot=current()
    return {'source':'synthetic','rule':'PM2.5 NowCast AQI > 100 (demo policy; not a legal limit)', 'simulated_time':snapshot['simulated_time'],
            'warnings':[s for s in snapshot['stations'] if s['warning_level']=='elevated'],
            'unavailable':[s['station_id'] for s in snapshot['stations'] if s['aqi'] is None]}

@app.get('/api/metrics')
def metrics():
    with lock:
        rows=[r for r in DATA['readings'] if r['timestamp']<=TIMES[state['cursor']]]
        valid=sum(r['quality']=='valid' for r in rows)
        return {'source':'synthetic','station_count':len(STATIONS),'records_seen':len(rows),'valid_records':valid,
                'missing_records':len(rows)-valid,'completeness_percent':round(100*valid/len(rows),2),
                'last_snapshot_processing_ms':state['last_processing_ms'],
                'data_delay_basis':'simulated hours since latest valid hourly reading; not production ingestion latency',
                'forecast_error':None,'forecast_error_status':'Not measured: T5-B model not integrated'}

@app.post('/api/demo/step')
def step():
    with lock:
        state['cursor']=min(state['cursor']+1,len(TIMES)-1)
        return current()

@app.post('/api/demo/reset')
def reset():
    with lock:
        state['cursor']=23
        return current()
