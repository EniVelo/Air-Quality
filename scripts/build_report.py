"""Generate the two-page checkpoint PDF from measured evidence and honest metadata."""
from pathlib import Path
import json, html
from urllib.parse import quote
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, KeepTogether
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from pypdf import PdfReader
ROOT=Path(__file__).resolve().parents[1]
meta=json.loads((ROOT/'reports/report-inputs.json').read_text())
m=json.loads((ROOT/'evidence/measurements.json').read_text());lat=m['latency_ms'];dm=m['dataset_metrics']
ready=meta['ready_for_submission'] and bool(meta['repository_url']) and all(c['tasks']!='Pending student confirmation' and c['hours']!='Not recorded' and c['commit_links']!='Not supplied' for c in meta['contributions'])
status='PROGRESS REPORT' if ready else 'DRAFT · FACTUAL REVIEW REQUIRED'
styles=getSampleStyleSheet()
styles.add(ParagraphStyle(name='BodySmall',fontName='Helvetica',fontSize=9,leading=12,textColor=colors.HexColor('#213b49'),spaceAfter=6))
styles.add(ParagraphStyle(name='SectionSmall',fontName='Helvetica-Bold',fontSize=11,leading=14,textColor=colors.HexColor('#14566a'),spaceBefore=9,spaceAfter=5))
styles.add(ParagraphStyle(name='TinyText',fontName='Helvetica',fontSize=7.7,leading=10,textColor=colors.HexColor('#456473'),spaceAfter=4))
styles.add(ParagraphStyle(name='ReportTitle',fontName='Helvetica-Bold',fontSize=21,leading=25,textColor=colors.HexColor('#153d50'),spaceAfter=8))
styles.add(ParagraphStyle(name='TableText',fontName='Helvetica',fontSize=8,leading=10.5,textColor=colors.HexColor('#213b49')))
story=[]
def p(s,style='BodySmall'): return Paragraph(s.replace('–','-').replace('—','-').replace('‑','-'),styles[style])
def add(s,style='BodySmall'): story.append(p(s,style))
def section(s): add(s,'SectionSmall')
def link(path,label=None):
    repo=meta['repository_url'].rstrip('/')
    url=(repo+'/blob/'+quote(meta.get('evidence_ref','main'),safe='')+'/'+quote(path)) if repo else '../'+quote(path)
    return '<link href="'+html.escape(url,quote=True)+'" color="#146c89"><u>'+html.escape(label or path)+'</u></link>'
def table(rows,widths):
    t=Table([[p(str(c),'TableText') for c in row] for row in rows],colWidths=widths,hAlign='LEFT')
    t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#eaf1f5')),('VALIGN',(0,0),(-1,-1),'TOP'),('LINEBELOW',(0,0),(-1,-1),.4,colors.HexColor('#dae5eb')),('LEFTPADDING',(0,0),(-1,-1),7),('RIGHTPADDING',(0,0),(-1,-1),7),('TOPPADDING',(0,0),(-1,-1),6),('BOTTOMPADDING',(0,0),(-1,-1),6)]))
    story.append(t)
add(status,'TinyText')
add('Tirana Air: map &amp; API','ReportTitle')
add('<b>T5-C · Big Data and Cloud Computing</b><br/>Eni Velo &amp; Era Dallashi · Checkpoint: 9 December 2026 · Evidence as of 6 December 2026')
section('1. Status: AMBER — working local prototype; finalisation pending')
add('A reproducible local flow connects synthetic hourly readings to a PM2.5 NowCast calculation, FastAPI, an offline schematic Tirana map, history and a warning feed. Six fictional stations and a replayed outage exercise normal and missing-data behaviour. A persistence forecast stub demonstrates the API shape; no trained model is connected. Real-world data validation, the full processing stack and student contribution records remain incomplete. The current scope is a standalone local prototype using synthetic data.')
section('2. Planned versus done')
table([['Checkpoint task','Status and evidence'],['Repeatable environment and sample input','Done locally: '+link('run_demo.sh')+'; '+link('scripts/generate_data.py','generator')+'. 288 synthetic hourly rows. One-command native launch verified.'],['AQI, map, history and API','Done as Python prototype: '+link('app/aqi.py')+', '+link('app/main.py')+'. The dashboard and schematic map are committed by Era: '+link('app/static/index.html','UI')+'. No Spark stream yet.'],['Warnings and forecast interface','Local AQI &gt; 100 warning feed; persistence stub only. '+link('evidence/openapi.json','API schema')+'. No external notifications.'],['Tests and first measurements','9 automated tests passed: '+link('evidence/tests.txt','test log')+'. Local HTTP timings: '+link('evidence/measurements.json','raw measurement file')+'.']],[143,368])
section('3. Results and measurements')
add(f'<b>{dm["station_count"]} stations · {dm["records_seen"]} hourly records · {dm["valid_records"]} valid · {dm["missing_records"]} missing · {dm["completeness_percent"]}% completeness.</b> The fixture spans 1–2 December 2026; missing values are intentional. Local HTTP GET /api/current: p50 <b>{lat["p50"]} ms</b>, p95 <b>{lat["p95"]} ms</b>, maximum {lat["max"]} ms (100 sequential requests after 10 warmups, reused connection, six stations per response, macOS / Python {m["python"]}).')
add('These measure a small local prototype, not distributed throughput or cloud performance. Data age is measured against the replay clock, not production ingestion latency. Forecast error is not measured because no trained forecasting model is included. Raw timings and method are stored in the measurement file above.','TinyText')
add('AQI design: US EPA PM2.5-only NowCast, weighted history up to 12 hours, at least 2 valid values in the last 3 hours. Missing data yields unknown AQI. The AQI &gt; 100 warning is a demo policy, not a legal-limit test. Method/source: '+link('docs/aqi-method.md')+'.','TinyText')
story.append(PageBreak())
add('Next steps &amp; ownership','ReportTitle')
section('4. Problems and risks')
add('<b>Synthetic inputs:</b> a deterministic fixture and explicit forecast stub let the group exercise the API; performance on real observations has not been established. <b>Incomplete course stack:</b> the current window calculation runs in Python; Spark, district aggregation and Azure remain future work. <b>Readiness:</b> both students must review, modify and explain code, document their actual contributions, and rehearse together. The prototype is local-only and uses one in-memory replay state.')
section('5. Plan until 12 January (proposed owners; confirm together)')
table([['Task / target','Proposed owner'],['By 9 Dec: finalise contribution records, review the combined backend/UI and rehearse the demo.','Eni + Era'],['By 18 Dec: add real observations; implement Spark windows, quality/late-data handling and district outputs.','Eni'],['By 18 Dec: replace the forecast stub with a trained model; record error against later observations.','Era'],['By 8 Jan: Docker/Azure deployment and monitoring of latency, data delay and failures.','Eni'],['By 10 Jan: notification channel, CAMS fallback and daily retraining orchestration.','Era + Eni'],['By 12 Jan: end-to-end evaluation, final technical report, reproducibility checks and defence preparation.','Eni + Era']],[397,114])
section('6. Individual contribution — factual records still required')
rows=[['Student','Actual tasks / hours / commit evidence']]
for c in meta['contributions']:
    url=c['commit_links']; commit_label=url.rsplit('/',1)[-1][:7] if url.startswith('https://github.com/') else url
    commit_text=('<link href="'+html.escape(url,quote=True)+'" color="#146c89"><u>'+html.escape(commit_label)+'</u></link>') if url.startswith('https://github.com/') else html.escape(url)
    rows.append([html.escape(c['name']),html.escape(c['tasks'])+'<br/>Hours: '+html.escape(str(c['hours']))+'; commit: '+commit_text])
table(rows,[115,396])
add('Commit records verify the published changes, not time spent or independent code authorship. Hours remain unreported until supplied by each student. Proposed future ownership is not a record of past work.','TinyText')
section('7. AI tool use')
add('OpenAI Codex assisted with the prototype code, synthetic-data generator, tests, measurement script and report draft. Automated checks were executed locally; the students must review the outputs, understand the implementation and disclose their own subsequent changes. All sample observations are generated, not environmental measurements. Repository publication is separate from course submission; the backend and UI are now both published in the repository.','TinyText')
repo=meta['repository_url'] or 'Not supplied — add the shared private repository URL before submission.'
add('<b>Repository:</b> '+html.escape(repo)+'<br/><b>Evidence links:</b> point to the project repository when its URL is configured. '+link('docs/demo-guide.md','Demo guide')+' · '+link('docs/before-submission.md','Submission checklist')+'.','TinyText')

def footer(canvas,doc):
    canvas.setStrokeColor(colors.HexColor('#dce5e9'));canvas.line(42,34,A4[0]-42,34)
    canvas.setFont('Helvetica',8);canvas.setFillColor(colors.HexColor('#627b87'))
    canvas.drawString(42,22,'T5-C | 9 December checkpoint | '+('Reviewed report' if ready else 'Draft - student contribution records pending'))
    canvas.drawRightString(A4[0]-42,22,f'{doc.page} / 2')
path=ROOT/'reports/progress-report-2026-12-09.pdf'
doc=SimpleDocTemplate(str(path),pagesize=A4,rightMargin=42,leftMargin=42,topMargin=35,bottomMargin=45,title='T5-C Tirana Air - December progress report',author='Eni Velo and Era Dallashi')
doc.build(story,onFirstPage=footer,onLaterPages=footer)
n=len(PdfReader(path).pages)
if n!=2: raise SystemExit(f'Expected 2 pages; generated {n}. Reduce content before delivery.')
print(f'Generated {path} ({n} pages, {"reviewed" if ready else "draft"})')
