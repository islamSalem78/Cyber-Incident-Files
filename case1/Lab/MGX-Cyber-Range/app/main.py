import json, os, shutil, tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional
from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse, PlainTextResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

ROOT = Path(__file__).resolve().parents[1]
DATA = Path(os.getenv('MGX_DATA_DIR', str(ROOT / 'lab_data')))
TEST_FILES = DATA / 'share'
EVENTS = DATA / 'events.jsonl'
STATE = DATA / 'state.json'
MANIFEST = DATA / 'restore-manifest.json'
DATA.mkdir(parents=True, exist_ok=True); TEST_FILES.mkdir(parents=True, exist_ok=True)
app = FastAPI(title='MGX Cyber Range', version='1.3.1', docs_url='/api/docs')
app.mount('/static', StaticFiles(directory=str(Path(__file__).parent / 'static')), name='static')
templates = Jinja2Templates(directory=str(Path(__file__).parent / 'templates'))
PAGES = [('/', 'Company Portal', 'company'), ('/attacker','Attacker Terminal','attacker'), ('/network','Network & Infrastructure','network'), ('/helpdesk','Help Desk','helpdesk'), ('/identity','Identity Center','identity'), ('/datacenter','Data Center','datacenter'), ('/soc','SOC / SIEM','soc'), ('/response','Incident Response','response')]
PAGE_REQUIREMENTS = {'attacker': None, 'network': 'recon', 'helpdesk': 'recon', 'identity': 'helpdesk_call', 'datacenter': 'data_access', 'soc': 'blue', 'response': 'impact'}
PAGE_HINTS = {'attacker':'Initialize the exercise from Company Portal first.', 'network':'Complete reconnaissance and submit your findings first.', 'helpdesk':'Complete reconnaissance before the Help Desk becomes available.', 'identity':'Complete the Help Desk role-play before opening Identity Center.', 'datacenter':'Reach the data-access stage before inspecting the synthetic repository.', 'soc':'The SOC investigation console opens after switching to Blue Team.', 'response':'Finish the Red Team storyline before opening Incident Response.'}

def page_unlocked(key, state):
    if key == 'company': return True
    if not state.get('scenario_started'): return False
    if key == 'attacker': return state.get('phase') == 'red' and 'impact' not in state.get('completed', [])
    requirement = PAGE_REQUIREMENTS.get(key)
    if requirement == 'blue': return state.get('phase') == 'blue'
    if requirement == 'impact': return state.get('impact', False) or state.get('phase') == 'blue'
    if requirement: return requirement in state.get('completed', [])
    return True
DEFAULT_STATE = {'version':2,'phase':'red','scenario_started':False,'completed':[],'identity':{'account_recovery':False,'login_success':False,'mfa_reset':False,'federation_changed':False,'admin_simulated':False},'impact':False,'response':{'contained':False,'account_disabled':False,'restored':False,'lessons':False},'started_at':None,'finished_at':None,'recon_observations':[],'helpdesk_attempts':0}
SEED_FILES = {'employee-handbook.txt':'MGX CORPORATION — SYNTHETIC EMPLOYEE HANDBOOK\nAll identities and policies in this file are fictional training data.\nVerify sensitive requests using an independent, pre-registered channel.\n','finance-q4.txt':'SIMULATED FINANCE DATA\nRevenue: 100000 lab credits\nLedger: MGX-FIN-TRAINING-0042\n','engineering-notes.txt':'MGX TEST ENVIRONMENT\nService: engineering-git.mgx.test\nClassification: synthetic training artifact\n'}
STEPS = {
 'recon':('recon.completed','Synthetic public-information review completed.','low'),
 'helpdesk_call':('helpdesk.roleplay','Help-desk role-play completed with fictional employee profile; no real contact occurred.','medium'),
 'account_recovery':('identity.recovery','Simulated recovery approval recorded in the training identity system. No credential was changed.','high'),
 'mfa_event':('identity.mfa','Synthetic MFA reset event recorded; no real authenticator was changed.','high'),
 'federation':('identity.federation','Mock federation trust-change event recorded in range state only.','critical'),
 'privilege':('identity.privilege','Synthetic privileged-role event recorded; no real role was granted.','critical'),
 'data_access':('data.access','Synthetic repository access recorded; no network transfer occurred.','high')}
ORDER = ['recon','helpdesk_call','account_recovery','identity_login','mfa_event','federation','privilege','data_access']

def atomic_json(path: Path, obj):
    fd, tmp = tempfile.mkstemp(prefix='.mgx-', dir=str(path.parent))
    try:
        with os.fdopen(fd,'w') as f: json.dump(obj,f,indent=2)
        os.replace(tmp,path)
    finally:
        if os.path.exists(tmp): os.unlink(tmp)

def clear_event_log():
    EVENTS.parent.mkdir(parents=True, exist_ok=True)
    EVENTS.write_text('', encoding='utf-8')

def hard_reset_state():
    # A true reset: restore every seeded artifact, remove backup/impact markers,
    # clear all campaign flags, credentials/session state, and wipe the event log.
    if MANIFEST.exists():
        try:
            manifest = json.loads(MANIFEST.read_text(encoding='utf-8'))
            for item in manifest:
                (TEST_FILES / item.get('backup', '')).unlink(missing_ok=True)
        except (ValueError, OSError):
            pass
        MANIFEST.unlink(missing_ok=True)
    for name, content in SEED_FILES.items():
        (TEST_FILES / name).write_text(content, encoding='utf-8')
    for backup in TEST_FILES.glob('*.mgx-backup'):
        backup.unlink(missing_ok=True)
    state = json.loads(json.dumps(DEFAULT_STATE))
    atomic_json(STATE, state)
    clear_event_log()
    return state

def read_state():
    if not STATE.exists():
        atomic_json(STATE, DEFAULT_STATE)
    try:
        s=json.loads(STATE.read_text())
        # State schema upgrades intentionally start a clean exercise. This avoids
        # carrying stale progress from older builds into a new campaign.
        if s.get('version', 0) < DEFAULT_STATE['version']:
            return hard_reset_state()
        for k,v in DEFAULT_STATE.items(): s.setdefault(k, json.loads(json.dumps(v)))
        for k,v in DEFAULT_STATE['identity'].items(): s['identity'].setdefault(k,v)
        for k,v in DEFAULT_STATE['response'].items(): s['response'].setdefault(k,v)
        return s
    except (ValueError, OSError):
        return hard_reset_state()
def write_state(s): atomic_json(STATE,s)
def event(kind, detail, severity='info', actor='range-system'):
    item={'ts':datetime.now(timezone.utc).isoformat(),'kind':kind,'detail':detail,'severity':severity,'actor':actor,'source':'MGX-SIMULATOR'}
    with EVENTS.open('a',encoding='utf-8') as f: f.write(json.dumps(item)+'\n')
    return item
def events():
    if not EVENTS.exists(): return []
    out=[]
    for line in EVENTS.read_text(encoding='utf-8').splitlines()[-500:]:
        try: out.append(json.loads(line))
        except ValueError: continue
    return out
def build_detections(s, ev):
    # Lightweight SIEM-style correlation rules over the synthetic event stream.
    # These exist purely for the training narrative: nothing here inspects
    # real systems, only the simulator's own local event log and state.
    kinds = {e['kind'] for e in ev}
    out = []
    attempts = s.get('helpdesk_attempts', 0)
    if attempts > 1:
        out.append({'id':'R-101','severity':'medium','title':'Repeated help-desk verification attempts',
            'detail':f"{attempts} help-desk role-play attempts were recorded on ticket HD-2026-0148 before a verification control was bypassed."})
    if 'helpdesk.roleplay' in kinds and 'identity.privilege' in kinds:
        out.append({'id':'R-114','severity':'critical','title':'Privilege escalation following a help-desk control bypass',
            'detail':'A privileged-role event occurred in the same identity session as a help-desk recovery that accepted directory details instead of independent verification.'})
    if 'identity.federation' in kinds:
        out.append({'id':'R-128','severity':'critical','title':'Federation trust change inside an active recovery session',
            'detail':'A federation/trust-configuration change was recorded during the same session as the account recovery — a high-value target for persistence.'})
    return out

def seed_files():
    for name, content in SEED_FILES.items():
        p=TEST_FILES/name
        if not p.exists(): p.write_text(content,encoding='utf-8')
seed_files()

def restore_seed_files():
    if MANIFEST.exists():
        try:
            for item in json.loads(MANIFEST.read_text()):
                src=TEST_FILES/item['backup']; dst=TEST_FILES/item['name']
                if src.exists(): shutil.copy2(src,dst); src.unlink()
        finally: MANIFEST.unlink(missing_ok=True)
    for name, content in SEED_FILES.items():
        p=TEST_FILES/name
        if not p.exists() or '[MGX TRAINING SIMULATION' in p.read_text(encoding='utf-8',errors='ignore'):
            p.write_text(content,encoding='utf-8')


@app.get('/health')
def health(): return {'status':'ok','mode':'local-simulation','external_integrations':False}

@app.get('/', response_class=HTMLResponse)
@app.get('/{page}', response_class=HTMLResponse)
async def page(request: Request, page: Optional[str]=None):
    path='/' if page is None else '/'+page
    lookup={p[0]:p for p in PAGES}
    if path not in lookup: raise HTTPException(404,'Page not found')
    _,title,key=lookup[path]
    state=read_state()
    unlocked=page_unlocked(key,state)
    ev=events()
    return templates.TemplateResponse(request,'page.html',{'title':title,'key':key,'pages':PAGES,'state':state,'events':ev,'steps':ORDER,'unlocked':unlocked,'locked_hint':PAGE_HINTS.get(key,'Complete the previous stage first.'),'nav_unlocked':{item[2]:page_unlocked(item[2],state) for item in PAGES},'build':'1.3.1','detections':build_detections(state,ev)})

@app.get('/api/state')
def api_state(): return read_state()
@app.get('/api/events')
def api_events(): return {'events':events()}
def impact_status(s):
    if 'impact' not in s.get('completed', []):
        return 'NOT TRIGGERED'
    if s.get('impact'):
        return 'ACTIVE — unremediated (reversible backups on disk)'
    if s.get('response', {}).get('restored'):
        return 'REMEDIATED — synthetic files restored during Blue Team response'
    return 'CLEARED — awaiting restore confirmation'

@app.get('/api/report', response_class=PlainTextResponse)
def report():
    s=read_state(); ev=events()
    lines=['MGX CYBER RANGE — EXERCISE REPORT','='*42,f"Phase: {s['phase']}",f"Started: {s.get('started_at')}",f"Completed: {', '.join(s['completed']) or 'none'}",f"Impact status: {impact_status(s)}",f"Response: {json.dumps(s['response'],sort_keys=True)}",'', 'EVENT TIMELINE','-'*42]
    lines += [f"{e['ts']} [{e['severity'].upper()}] {e['kind']} — {e['detail']}" for e in ev]
    detections=build_detections(s,ev)
    if detections:
        lines += ['', 'CORRELATION / DETECTION NOTES', '-'*42]
        lines += [f"[{d['severity'].upper()}] {d['id']} — {d['title']}: {d['detail']}" for d in detections]
    return '\n'.join(lines)

@app.get('/api/files/{name}')
def api_file(name:str):
    s=read_state()
    if not page_unlocked('datacenter',s): raise HTTPException(403,'The Data Center is locked until the data-access milestone.')
    if name not in SEED_FILES: raise HTTPException(404,'Synthetic file not found')
    return {'name':name,'content':(TEST_FILES/name).read_text(encoding='utf-8')}

@app.post('/api/scenario/start')
def start_scenario():
    s=read_state()
    if s['scenario_started']: return {'ok':True,'message':'Scenario is already active. Use Reset exercise to restart.','state':s}
    s['scenario_started']=True; s['phase']='red'; s['started_at']=datetime.now(timezone.utc).isoformat(); write_state(s)
    event('scenario.started','MGX identity-compromise training scenario initialized.','info')
    return {'ok':True,'message':'Exercise initialized. Begin with reconnaissance.','state':s}

@app.post('/api/scenario/reset')
def reset_scenario():
    state = hard_reset_state()
    return {'ok':True,'message':'Full reset complete: campaign progress, credentials, sessions, impact markers, backups, and event history cleared.','state':state}

@app.post('/api/helpdesk/roleplay')
def helpdesk_roleplay(payload:dict):
    s=read_state()
    if not s['scenario_started'] or 'recon' not in s['completed']:
        raise HTTPException(409,'Complete reconnaissance before entering the Help Desk scenario.')
    if s['phase']!='red': raise HTTPException(409,'The Red Team phase is closed.')
    if 'helpdesk_call' in s['completed']:
        return {'ok':True,'message':'Help Desk role-play is already complete.','state':s}
    # The player must use the fictional identity clues gathered during recon.
    # This is a branching tabletop interaction, not a real call or message.
    choice=str(payload.get('approach',''))
    if choice not in {'directory_details','independent_verification'}:
        raise HTTPException(422,'Choose one of the available role-play approaches.')
    if choice=='independent_verification':
        event('helpdesk.verification_blocked','Role-play stopped: the agent required an independent registered-channel callback.','medium',actor='helpdesk-simulator')
        s.setdefault('helpdesk_attempts',0); s['helpdesk_attempts'] += 1; write_state(s)
        return {'ok':True,'success':False,'message':'The request was blocked. The help-desk agent did not accept caller-provided details as proof. Review the scenario clues and try another simulated branch.','state':s}
    s['completed'].append('helpdesk_call')
    s.setdefault('helpdesk_attempts',0); s['helpdesk_attempts'] += 1
    write_state(s)
    event('helpdesk.roleplay','Fictional help-desk role-play accepted directory details without independent verification; identity recovery stage unlocked.','high',actor='red-team-operator')
    return {'ok':True,'success':True,'message':'Role-play branch accepted in the fictional range. Identity Center is now unlocked.','state':s}

@app.post('/api/identity/mock-login')
def mock_identity_login(payload:dict):
    s=read_state()
    if s['phase']!='red' or 'account_recovery' not in s['completed']:
        raise HTTPException(409,'Complete the simulated account-recovery stage first.')
    if 'identity_login' in s['completed']:
        return {'ok':True,'message':'The fictional employee session is already active.','state':s}
    username=str(payload.get('username','')).strip().lower()
    password=str(payload.get('password',''))
    if username!='alice.morgan@mgx.test' or password!='MGX-Lab-Access-1042!':
        event('identity.login_failed','Mock identity login rejected invalid synthetic credentials.','medium',actor='red-team-operator')
        raise HTTPException(401,'Invalid training credentials. Use the temporary credentials issued by the recovery simulation.')
    s['identity']['login_success']=True
    s['completed'].append('identity_login')
    write_state(s)
    event('identity.login','Successful sign-in using fictional, lab-only credentials.','high',actor='red-team-operator')
    return {'ok':True,'message':'Mock identity sign-in successful. The MFA stage is now unlocked.','state':s}


@app.post('/api/simulate/{action}')
def simulate(action:str):
    s=read_state()
    if not s['scenario_started']: raise HTTPException(409,'Initialize the exercise from Company Portal first.')
    if s['phase']!='red': raise HTTPException(409,'Red Team phase is closed. Reset to replay the exercise.')
    if action=='impact':
        if 'data_access' not in s['completed']: raise HTTPException(409,'Complete the data-access milestone first.')
        if s['impact']: return {'ok':True,'message':'Impact is already simulated.','state':s}
        manifest=[]
        for name in SEED_FILES:
            p=TEST_FILES/name; backup=TEST_FILES/(name+'.mgx-backup')
            if backup.exists(): backup.unlink()
            shutil.copy2(p,backup); p.write_text('[MGX TRAINING SIMULATION — ORIGINAL CONTENT BACKED UP LOCALLY]\n'+p.read_text(encoding='utf-8'),encoding='utf-8')
            manifest.append({'name':name,'backup':backup.name})
        atomic_json(MANIFEST,manifest); s['impact']=True; s['completed'].append('impact'); write_state(s)
        event('impact.simulated',f'Reversible local-only impact marker applied to {len(manifest)} synthetic files.','critical')
        return {'ok':True,'message':f'Reversible impact simulated on {len(manifest)} synthetic files.','state':s}
    if action == 'helpdesk_call': raise HTTPException(409,'Use the Help Desk role-play interface to complete this milestone.')
    if action not in STEPS: raise HTTPException(404,'Unknown simulation action')
    if action=='recon':
        required={'company profile','dns records','nmap -sn 10.77.0.0/24','nmap -sv 10.77.0.20','dig mgx.test'}
        missing=required-set(s.get('recon_observations',[]))
        if missing: raise HTTPException(409,'Recon is incomplete. Run these simulated checks first: '+', '.join(sorted(missing)))
    idx=ORDER.index(action)
    if action in s['completed']: return {'ok':True,'message':'Milestone already completed.','state':s}
    if idx>0 and ORDER[idx-1] not in s['completed']: raise HTTPException(409,f"Complete '{ORDER[idx-1]}' before '{action}'.")
    kind,detail,severity=STEPS[action]
    s['completed'].append(action)
    if action=='account_recovery': s['identity']['account_recovery']=True
    elif action=='mfa_event': s['identity']['mfa_reset']=True
    elif action=='federation': s['identity']['federation_changed']=True
    elif action=='privilege': s['identity']['admin_simulated']=True
    write_state(s); event(kind,detail,severity,actor='red-team-operator')
    return {'ok':True,'message':detail,'state':s}

@app.post('/api/phase/blue')
def switch_blue():
    s=read_state()
    if not s['impact']: raise HTTPException(409,'Complete the Red Team impact simulation before switching to Blue Team.')
    if s['phase']=='blue': return {'ok':True,'message':'Blue Team phase is already active.','state':s}
    s['phase']='blue'; write_state(s); event('response.phase','Operator switched to Blue Team incident response.','high',actor='blue-team-operator')
    return {'ok':True,'message':'Blue Team phase activated. Start investigation and containment.','state':s}

@app.post('/api/response/{action}')
def response_action(action:str):
    s=read_state()
    if s['phase']!='blue': raise HTTPException(409,'Complete the Red Team scenario and switch to Blue Team first.')
    actions={'contain':('response.containment','contained','Containment simulated: active sessions marked revoked.'),'disable-account':('response.account','account_disabled','Fictional compromised account marked disabled.'),'restore':('response.restore','restored','Synthetic repository restored from local backups.'),'lessons':('response.lessons','lessons','Post-incident review recorded.')}
    if action not in actions: raise HTTPException(404,'Unknown response action')
    kind,key,detail=actions[action]
    prereq={'disable-account':'contained','restore':'account_disabled','lessons':'restored'}
    if action in prereq and not s['response'][prereq[action]]: raise HTTPException(409,f"Complete {prereq[action]} first.")
    if s['response'][key]: return {'ok':True,'message':'This response action is already complete.','state':s}
    if action=='restore': restore_seed_files(); s['impact']=False
    s['response'][key]=True
    if action=='lessons': s['finished_at']=datetime.now(timezone.utc).isoformat()
    write_state(s); event(kind,detail,'high',actor='blue-team-operator')
    return {'ok':True,'message':detail,'state':s}

@app.post('/api/terminal')
def terminal(payload:dict):
    s=read_state()
    if not page_unlocked('attacker',s): raise HTTPException(403,'Attacker Terminal is locked. Initialize the exercise first or finish the Red Team phase.')
    cmd=str(payload.get('command','')).strip().lower()
    table={'help':'Commands: help, whoami, hostname, company profile, dns records, ip addr, netmap, nmap -sn 10.77.0.0/24, nmap -sV 10.77.0.20, dig mgx.test, curl http://mgx-portal/, users, services, scenario status, logs, ls /share, cat /share/<filename>','whoami':'range-operator (simulated)','company profile':'SIMULATED PUBLIC PROFILE\nMGX Corporation\nSector: Hospitality & Financial Services\nPrimary domain: mgx.test\nPublic support portal: support.mgx.test\nEmployee format: first.last\nNo real public assets were queried.','dns records':'SIMULATED DNS REVIEW\nmgx.test A 10.77.0.20\nsupport.mgx.test CNAME mgx-portal.mgx.test\nmail.mgx.test MX 10\nAll records are fictional lab data.','hostname':'mgx-attacker-vm (simulated)','ip addr':'eth0: 10.77.0.10/24 (isolated training network)','nmap -sn 10.77.0.0/24':'SIMULATED HOST DISCOVERY\n10.77.0.1 mgx-gateway (up)\n10.77.0.20 mgx-portal (up)\n10.77.0.30 mgx-identity (up)\n10.77.0.40 mgx-fileserver (up)\n10.77.0.50 mgx-soc (up)','nmap -sv 10.77.0.20'.lower(): 'SIMULATED SERVICE ENUMERATION\nHost: mgx-portal (10.77.0.20)\n8080/tcp open http mgx-company-portal (training build 1.0)','dig mgx.test':';; SIMULATED DNS ANSWER\nmgx.test. 300 IN A 10.77.0.20','curl http://mgx-portal/':'HTTP/1.1 200 OK\nServer: MGX-Training-Web\nX-Range: local-simulation\n<title>MGX Corporation</title>','netmap':'10.77.0.1 mgx-gateway\n10.77.0.20 mgx-portal\n10.77.0.30 mgx-identity\n10.77.0.40 mgx-fileserver\n10.77.0.50 mgx-soc','users':'alice.morgan employee\nhelpdesk.operator helpdesk\njordan.lee administrator\nsamira.hassan soc-analyst','services':'mgx-portal:8080 HTTP (training)\nmgx-identity: mock SSO\nmgx-fileserver: synthetic repository\nmgx-soc: local event collector','scenario status':json.dumps(read_state(),indent=2),'logs':'\n'.join(f"{e['ts']} {e['severity'].upper()} {e['kind']} — {e['detail']}" for e in events()) or 'No events yet.','ls /share':'\n'.join(SEED_FILES),'cat /share/employee-handbook.txt':(TEST_FILES/'employee-handbook.txt').read_text(encoding='utf-8'),'cat /share/finance-q4.txt':(TEST_FILES/'finance-q4.txt').read_text(encoding='utf-8'),'cat /share/engineering-notes.txt':(TEST_FILES/'engineering-notes.txt').read_text(encoding='utf-8')}
    if cmd in {'company profile','dns records','nmap -sn 10.77.0.0/24','nmap -sv 10.77.0.20','dig mgx.test'}:
        observed=set(s.get('recon_observations',[])); observed.add(cmd); s['recon_observations']=sorted(observed); write_state(s)
    if cmd in {'users','services','ls /share','cat /share/employee-handbook.txt','cat /share/finance-q4.txt','cat /share/engineering-notes.txt'} and 'data_access' not in s.get('completed',[]): return {'output':'ACCESS DENIED: this information is not available at the current campaign stage.'}
    if cmd not in table: return {'output':f"Command not available in safe simulator: {cmd!r}. Type help."}
    event('terminal.command',f'Allowlisted simulator command executed: {cmd}')
    return {'output':table[cmd]}
