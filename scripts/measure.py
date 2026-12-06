"""Local HTTP benchmark; run with server running. Resets demo cursor afterwards."""
import json,platform,statistics,time
from datetime import datetime,timezone
from pathlib import Path
import httpx
root=Path(__file__).resolve().parents[1]
with httpx.Client(base_url='http://127.0.0.1:8000',timeout=10) as client:
    client.post('/api/demo/reset').raise_for_status()
    for _ in range(10): client.get('/api/current').raise_for_status()
    timings=[]
    for _ in range(100):
        t=time.perf_counter(); r=client.get('/api/current');r.raise_for_status();timings.append((time.perf_counter()-t)*1000)
    for _ in range(24): client.post('/api/demo/step').raise_for_status()
    metrics=client.get('/api/metrics').json()
    final=client.get('/api/current').json()
    result={'measured_at_utc':datetime.now(timezone.utc).isoformat(),'environment':platform.platform(),'python':platform.python_version(),
            'method':'100 sequential HTTP GET /api/current requests to localhost, reused connection, after 10 warmups. Six stations per response. Not a load or scale test.',
            'requests':100,'latency_ms':{'p50':round(statistics.median(timings),3),'p95':round(sorted(timings)[94],3),'max':round(max(timings),3)},'raw_latency_ms':timings,'dataset_metrics':metrics}
    (root/'evidence/measurements.json').write_text(json.dumps(result,indent=2)+'\n')
    (root/'evidence/final_snapshot.json').write_text(json.dumps(final,indent=2)+'\n')
    (root/'evidence/openapi.json').write_text(json.dumps(client.get('/openapi.json').json(),indent=2)+'\n')
    client.post('/api/demo/reset').raise_for_status()
print(json.dumps({k:v for k,v in result.items() if k!='raw_latency_ms'},indent=2))
