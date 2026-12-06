let selected='TR01', timer=null, snapshot=null, busy=false;
const el=id=>document.getElementById(id);
const map=el('map');
map.setAttribute('aria-label','Illustrative street map of Tirana with fictional monitoring stations');
map.innerHTML='<image href="/static/tirana-map.svg" width="720" height="440"/><g id="markers"></g>';
map.parentElement.querySelector('.map-note').textContent='Illustrative city map · street layout and stations are schematic';
async function api(path,method='GET'){const r=await fetch(path,{method});if(!r.ok)throw Error(`API error ${r.status}`);return r.json()}
function text(id,value){el(id).textContent=value}
function stop(){clearInterval(timer);timer=null;text('play','Play replay')}
async function refresh(action){if(busy)return;busy=true;try{
 if(action) await api('/api/demo/'+action,'POST');
 const [data,metrics]=await Promise.all([api('/api/current'),api('/api/metrics')]);snapshot=data;
 text('clock',data.simulated_time.replace('T',' ').replace(':00:00Z',':00'));text('count',data.stations.length);text('elevated',data.stations.filter(s=>s.aqi>100).length);text('complete',metrics.completeness_percent+'%');text('records',metrics.records_seen);
 el('step').disabled=data.cursor===data.last_cursor;if(data.cursor===data.last_cursor){stop();text('replayState','Replay complete. Reset to run again.')}else{text('replayState','1 simulated hour per 2 seconds')}
 el('markers').innerHTML=data.stations.map(s=>{let x=40+(s.longitude-19.76)/.10*640,y=400-(s.latitude-41.30)/.06*380;return `<g transform="translate(${x},${y})"><circle r="${s.station_id===selected?24:19}" fill="${s.color}" opacity=".14"/><circle r="13" fill="${s.color}" stroke="white" stroke-width="3"/><text y="-29" text-anchor="middle" fill="#274d60" font-size="13" font-weight="650">${s.name}</text><text y="5" text-anchor="middle" fill="white" font-size="10" font-weight="700">${s.aqi??'?'}</text></g>`}).join('');
 el('stationList').innerHTML=data.stations.map(s=>`<button class="${s.station_id===selected?'selected':''}" data-sid="${s.station_id}" aria-pressed="${s.station_id===selected}">${s.name}<b>${s.aqi??'—'} <small>AQI</small></b></button>`).join('');
 for(const button of el('stationList').querySelectorAll('button'))button.onclick=()=>{selected=button.dataset.sid;refresh()};
 const s=data.stations.find(s=>s.station_id===selected);text('stationName',s.name);text('stationId',s.station_id);text('aqi',s.aqi??'—');el('aqi').style.color=s.color;text('category',s.category);text('pm',s.pm25_ug_m3===null?'Missing':s.pm25_ug_m3+' µg/m³');text('nowcast',s.nowcast_ug_m3===null?'Unavailable':s.nowcast_ug_m3+' µg/m³');text('age',s.data_age_hours_simulated===null?'Unknown':s.data_age_hours_simulated+' simulated h');text('valid',s.valid_hours_12+' / 12');
 const [hist,forecast]=await Promise.all([api(`/api/stations/${selected}/history`),api(`/api/stations/${selected}/forecast`)]);
 text('forecast',forecast.available?`${forecast.forecasts[0].pm25_ug_m3} µg/m³ at each of the next 6 hours`:'Unavailable: latest hourly reading is missing');
 const values=hist.readings.map(r=>r.pm25_ug_m3),max=Math.max(20,...values.filter(v=>v!==null))*1.15;let paths=[],current=[];values.forEach((v,i)=>{if(v===null){if(current.length)paths.push(current);current=[]}else current.push(`${30+i/(values.length-1)*340},${125-v/max*110}`)});if(current.length)paths.push(current);
 el('chart').innerHTML=`<line x1="30" y1="125" x2="375" y2="125" stroke="#d5e2e7"/><line x1="30" y1="15" x2="375" y2="15" stroke="#edf2f5"/><text x="0" y="20" fill="#6d8590" font-size="10">${Math.round(max)}</text><text x="12" y="128" fill="#6d8590" font-size="10">0</text>`+paths.map(p=>`<polyline points="${p.join(' ')}" fill="none" stroke="#217c8c" stroke-width="2.5"/>`).join('');
 const alerts=data.stations.filter(s=>s.aqi>100),missing=data.stations.filter(s=>s.aqi===null);
 el('warnings').innerHTML=alerts.map(s=>`<div class="warning"><span>${s.name} · ${s.category}</span><strong>AQI ${s.aqi}</strong></div>`).join('')+missing.map(s=>`<div class="warning"><span>${s.name} · insufficient recent readings</span><b>AQI unavailable</b></div>`).join('')||'<div class="empty">No elevated AQI in this simulated hour.</div>';
 el('error').hidden=true;
 }catch(e){stop();text('error',e.message+' — check that the local server is running.');el('error').hidden=false}finally{busy=false}}
el('step').onclick=()=>refresh('step');el('reset').onclick=()=>{stop();refresh('reset')};el('play').onclick=()=>{if(timer){stop();return}if(snapshot?.cursor===snapshot?.last_cursor)return;text('play','Pause replay');timer=setInterval(()=>refresh('step'),2000)};refresh();