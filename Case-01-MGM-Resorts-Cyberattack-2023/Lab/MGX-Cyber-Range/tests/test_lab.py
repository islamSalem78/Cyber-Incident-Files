import os, tempfile, copy
os.environ['MGX_DATA_DIR']=tempfile.mkdtemp(prefix='mgx-test-')
from fastapi.testclient import TestClient
from app.main import app, read_state, write_state, DEFAULT_STATE, TEST_FILES, SEED_FILES
client=TestClient(app)

RECON_COMMANDS = [
    'company profile', 'dns records', 'nmap -sn 10.77.0.0/24',
    'nmap -sV 10.77.0.20', 'dig mgx.test'
]

def setup_function():
    client.post('/api/scenario/reset')
    write_state(copy.deepcopy(DEFAULT_STATE))

def complete_recon():
    assert client.post('/api/scenario/start').status_code == 200
    for command in RECON_COMMANDS:
        assert 'output' in client.post('/api/terminal', json={'command': command}).json()
    assert client.post('/api/simulate/recon').status_code == 200

def complete_red():
    complete_recon()
    r=client.post('/api/helpdesk/roleplay',json={'approach':'directory_details'})
    assert r.status_code==200 and r.json()['success'] is True
    r=client.post('/api/simulate/account_recovery')
    assert r.status_code==200,r.text
    login=client.post('/api/identity/mock-login',json={'username':'alice.morgan@mgx.test','password':'MGX-Lab-Access-1042!'})
    assert login.status_code==200
    for step in ['mfa_event','federation','privilege','data_access','impact']:
        r=client.post('/api/simulate/'+step)
        assert r.status_code==200,(step,r.text)

def test_all_pages_render_and_locked_pages_are_gated():
    assert client.get('/').status_code == 200
    assert client.get('/helpdesk').status_code == 200
    assert 'STAGE LOCKED' in client.get('/helpdesk').text
    assert 'STAGE LOCKED' in client.get('/identity').text
    assert 'STAGE LOCKED' in client.get('/datacenter').text
    assert client.get('/health').json()['external_integrations'] is False
    client.post('/api/scenario/start')
    assert 'Current objective: Reconnaissance' in client.get('/attacker').text
    assert 'STAGE LOCKED' in client.get('/helpdesk').text

def test_recon_must_be_done_before_helpdesk_and_network():
    client.post('/api/scenario/start')
    assert client.get('/helpdesk').status_code == 200 and 'STAGE LOCKED' in client.get('/helpdesk').text
    assert client.post('/api/simulate/recon').status_code == 409
    for command in RECON_COMMANDS:
        client.post('/api/terminal',json={'command':command})
    assert client.post('/api/simulate/recon').status_code == 200
    assert 'Incoming support request' in client.get('/helpdesk').text
    assert 'Enterprise network topology' in client.get('/network').text
    assert 'STAGE LOCKED' in client.get('/identity').text

def test_identity_requires_helpdesk_roleplay():
    complete_recon()
    assert client.get('/identity').status_code == 200 and 'STAGE LOCKED' in client.get('/identity').text
    assert client.post('/api/simulate/account_recovery').status_code == 409
    assert client.post('/api/simulate/helpdesk_call').status_code == 409
    blocked=client.post('/api/helpdesk/roleplay',json={'approach':'independent_verification'})
    assert blocked.status_code==200 and blocked.json()['success'] is False
    assert 'helpdesk_call' not in read_state()['completed']
    assert client.post('/api/helpdesk/roleplay',json={'approach':'directory_details'}).json()['success'] is True
    assert 'Identity administration' in client.get('/identity').text

def test_full_red_blue_lifecycle_and_restore():
    complete_red()
    assert client.post('/api/phase/blue').status_code==200
    assert client.post('/api/response/disable-account').status_code==409
    assert client.post('/api/response/contain').status_code==200
    assert client.post('/api/response/disable-account').status_code==200
    assert client.post('/api/response/restore').status_code==200
    assert read_state()['impact'] is False
    for name, content in SEED_FILES.items():
        assert (TEST_FILES/name).read_text()==content
    assert client.post('/api/response/lessons').status_code==200
    assert read_state()['response']['lessons'] is True

def test_no_early_blue_or_impact():
    client.post('/api/scenario/start')
    assert client.post('/api/phase/blue').status_code==409
    assert client.post('/api/simulate/impact').status_code==409

def test_terminal_is_allowlisted_and_locked_before_start():
    assert client.post('/api/terminal',json={'command':'help'}).status_code==403
    client.post('/api/scenario/start')
    assert 'Commands:' in client.post('/api/terminal',json={'command':'help'}).json()['output']
    assert 'not available' in client.post('/api/terminal',json={'command':'id; uname -a'}).json()['output']

def test_file_api_is_locked_until_data_access():
    client.post('/api/scenario/start')
    assert client.get('/api/files/finance-q4.txt').status_code==403
    complete_recon()
    assert client.post('/api/helpdesk/roleplay',json={'approach':'directory_details'}).status_code==200
    assert client.post('/api/simulate/account_recovery').status_code==200
    assert client.post('/api/identity/mock-login',json={'username':'alice.morgan@mgx.test','password':'MGX-Lab-Access-1042!'}).status_code==200
    for step in ['mfa_event','federation','privilege','data_access']:
        assert client.post('/api/simulate/'+step).status_code==200
    assert 'SIMULATED FINANCE DATA' in client.get('/api/files/finance-q4.txt').json()['content']
    assert client.get('/api/files/../../etc/passwd').status_code in (404,422)
    assert 'EXERCISE REPORT' in client.get('/api/report').text

def test_reset_restores_state_and_files():
    complete_red()
    assert client.post('/api/scenario/reset').status_code==200
    s=read_state()
    assert s['scenario_started'] is False and s['completed']==[] and s['phase']=='red'
    assert s['recon_observations']==[]
    assert client.get('/api/events').json()['events']==[]
    assert 'STAGE LOCKED' in client.get('/identity').text
    for name, content in SEED_FILES.items(): assert (TEST_FILES/name).read_text()==content

def test_idempotent_milestones():
    complete_recon()
    assert client.post('/api/simulate/recon').status_code==200
    assert read_state()['completed'].count('recon')==1

def test_simulated_recon_commands_are_not_host_execution():
    client.post('/api/scenario/start')
    assert 'SIMULATED HOST DISCOVERY' in client.post('/api/terminal',json={'command':'nmap -sn 10.77.0.0/24'}).json()['output']
    assert 'SIMULATED DNS ANSWER' in client.post('/api/terminal',json={'command':'dig mgx.test'}).json()['output']
    assert 'not available' in client.post('/api/terminal',json={'command':'bash -c whoami'}).json()['output']


def test_helpdesk_roleplay_requires_recon_and_is_branching():
    assert client.post('/api/helpdesk/roleplay',json={'approach':'directory_details'}).status_code==409
    complete_recon()
    blocked=client.post('/api/helpdesk/roleplay',json={'approach':'independent_verification'})
    assert blocked.status_code==200 and blocked.json()['success'] is False
    assert 'helpdesk_call' not in read_state()['completed']
    success=client.post('/api/helpdesk/roleplay',json={'approach':'directory_details'})
    assert success.status_code==200 and success.json()['success'] is True
    assert 'Identity Center' in client.get('/identity').text


def test_legacy_state_upgrade_performs_clean_reset():
    legacy=copy.deepcopy(DEFAULT_STATE); legacy['version']=1; legacy['scenario_started']=True; legacy['completed']=['recon','helpdesk_call']
    write_state(legacy)
    client.get('/api/state')
    fresh=read_state()
    assert fresh['version']==2 and fresh['scenario_started'] is False and fresh['completed']==[]
    assert client.get('/api/events').json()['events']==[]


def test_dashboard_explains_campaign_and_impact_button_is_gated():
    dashboard=client.get('/').text
    assert 'From Help Desk Social Engineering' in dashboard
    assert 'Campaign sequence' in dashboard
    client.post('/api/scenario/start')
    assert 'Submit reconnaissance findings' in client.get('/attacker').text
    assert 'STAGE LOCKED' in client.get('/datacenter').text
    complete_recon()
    assert 'Branch A — Directory details accepted' in client.get('/helpdesk').text
    assert 'STAGE LOCKED' in client.get('/identity').text


def test_impact_is_available_in_data_center_only_after_data_access():
    complete_red()
    page=client.get('/datacenter').text
    assert 'Reversible impact simulation' in page
    assert 'IMPACT SIMULATED' in page
    assert client.get('/api/files/finance-q4.txt').status_code==200
