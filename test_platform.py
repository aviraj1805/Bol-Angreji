import sqlite3
import pytest
from app import create_app
from curriculum import english, interview, hr

@pytest.fixture
def app(tmp_path):
    return create_app(dict(TESTING=True,PRIVATE_BETA=False,DATABASE=str(tmp_path/'test.db')))

def submit(client,url,**fields):
    with client.session_transaction() as state:
        fields['csrf']=state['csrf']
    return client.post(url,data=fields,follow_redirects=True)

def enroll(app,name,path,ratings=(2,2,2)):
    c=app.test_client()
    c.get('/')
    submit(c,'/account?mode=register',email=f'{name}@example.org',password='sample-pass',name=name)
    submit(c,'/path',path=path)
    intro=['intro','question'] if ratings[0]==2 else []
    submit(c,'/diagnostic',phase='intro',part=intro)
    if not intro:
        submit(c,'/diagnostic',phase='intro_retry')
    submit(c,'/diagnostic',phase='ask',part=['time','place'])
    submit(c,'/diagnostic',phase='confirm',confirm='correct' if ratings[1]==2 else 'time')
    result=submit(c,'/diagnostic',phase='task',part=['goal','action','result'] if ratings[2]==2 else ['action'])
    assert b'Start here' in result.data and b'Try again' in result.data
    return c

def purchase(c,ref=''):
    c.get('/wallet')
    with c.session_transaction() as state:
        token=state['checkout_token']
    return submit(c,'/checkout',ref=ref,token=token),token

def scalar(app,query):
    with sqlite3.connect(app.config['DATABASE']) as con:
        return con.execute(query).fetchone()[0]

def test_english_progress_and_access(app):
    c=enroll(app,'maya','english',(0,1,2))
    assert b'Noun' in c.get('/studio').data
    assert c.get('/lesson/24').status_code==403
    assert c.get('/lesson/1',follow_redirects=True).request.path=='/wallet'
    submit(c,'/lesson/0',action='begin')
    assert b'Look again' in submit(c,'/lesson/0',turn=0,answer='labelled').data
    submit(c,'/lesson/0',turn=0,answer='sensor')
    submit(c,'/logout')
    submit(c,'/account',email='maya@example.org',password='sample-pass')
    assert b'Name two objects' in c.get('/lesson/0').data
    assert b'Progress saved' in submit(c,'/lesson/0',turn=1,answer='The designer uses the ruler and the technician uses the gauge.').data
    assert b'1 of 24' in c.get('/studio').data
    assert b'PRACTICE' in submit(c,'/revise/0').data
    purchase(c)
    for i,unit in enumerate(english):
        assert c.get(f'/lesson/{i}').status_code==200
        submit(c,f'/lesson/{i}',action='begin')
        submit(c,f'/lesson/{i}',turn=0,answer=unit[4])
        assert b'Progress saved' in submit(c,f'/lesson/{i}',turn=1,answer='Here is my example sentence.').data
    assert c.get('/lesson/24').status_code==403
    assert submit(c,'/lesson/24',turn=0,answer='test').status_code==403
    assert b'24 of 24' in c.get('/studio').data

def test_interview_units_and_followups(app):
    c=enroll(app,'ravi','interview')
    assert scalar(app,'select start from users')==24
    assert len(set(hr))==25
    purchase(c)
    for i,unit in enumerate(interview,24):
        submit(c,f'/lesson/{i}',action='begin')
        for turn,prompt in enumerate(unit[2]):
            page=c.get(f'/lesson/{i}')
            assert prompt[:15].encode() in page.data
            reply=submit(c,f'/lesson/{i}',turn=turn,answer='I would ask for the deadline and confirm who owns the update.')
        assert b'Progress saved' in reply.data
    assert c.get('/lesson/0').status_code==200

def test_refund_and_commission_after_payout(app):
    a=enroll(app,'ana','english')
    b=enroll(app,'ben','interview')
    code=scalar(app,"select code from users where name='ana'")
    b.get('/?ref='+code)
    assert code.encode() in b.get('/wallet').data
    purchase(b,'MISSING')
    purchase(b,scalar(app,"select code from users where name='ben'"))
    assert scalar(app,'select count(*) from orders')==0
    _,token=purchase(b,code)
    submit(b,'/checkout',token=token,ref=code)
    assert scalar(app,'select count(*) from orders')==1
    assert scalar(app,'select price from orders')==600
    assert scalar(app,'select sum(amount) from ledger')==200
    assert submit(a,'/refund/1').status_code==404
    submit(a,'/payout')
    submit(a,'/payout')
    app.config.update(PRICE=750,COMMISSION=250)
    submit(b,'/refund/1')
    submit(b,'/refund/1')
    submit(b,'/checkout',token=token,ref=code)
    assert scalar(app,'select count(*) from orders')==1
    assert scalar(app,'select count(*) from ledger')==3
    assert scalar(app,'select sum(amount) from ledger')==-200
    assert b'Test payout' in a.get('/wallet').data
    assert b'Refund reversal' in a.get('/wallet').data
    assert b'Referral code' in b.get('/lesson/25',follow_redirects=True).data
    purchase(b,code)
    assert scalar(app,"select price from orders where status='paid'")==750
    assert scalar(app,'select sum(amount) from ledger')==50

@pytest.mark.parametrize('scores,start',[((2,0,2),19),((2,2,1),7),((2,2,2),9)])
def test_diagnostic_placement(app,scores,start):
    c=enroll(app,'dev','english',scores)
    assert scalar(app,'select start from users')==start
    assert c.get(f'/lesson/{start}').status_code==200
    assert c.post('/checkout').status_code==400
    assert app.test_client().get('/lesson/0',follow_redirects=True).request.path=='/account'
