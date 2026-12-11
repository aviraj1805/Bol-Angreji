import pytest
from test_platform import app, enroll, submit, purchase, scalar
from scenarios import personal_action

@pytest.mark.parametrize("answer",["I am hardworking.","I worked hard on our project.","We tested the pump.",
                                   "I helped and we tested the pump.","I designed it.","I did not check the drawing."])
def test_vague_contribution(answer):
    assert not personal_action(answer)

def test_voice_contribution_and_credit(app):
    c=enroll(app,'ritu','interview')
    url='/speaking/24'
    submit(c,url,action='begin')
    assert submit(c,url,step=0,mode='voice').status_code==400
    submit(c,url,step=0,mode='voice',reviewed='yes')
    assert b'Try again.' in submit(c,url,step=1,answer='I was there.').data
    assert scalar(app,'select count(*) from scene_answers')==1
    submit(c,url,step=1,mode='voice',reviewed='yes')
    submit(c,url,step=2,mode='voice',reviewed='yes',answer='What would I work on in the first month?')
    submit(c,'/logout')
    page=submit(c,'/account',email='ritu@example.org',password='sample-pass')
    assert b'Completed (self-assessed turns)' in page.data
    assert c.get(url).data.count(b'Self-assessed')==3

def test_topic_voice_fallback(app):
    c=enroll(app,'jay','english',(0,0,0))
    submit(c,'/lesson/0',action='begin')
    url='/lesson/0?section=6'
    assert submit(c,url,qid='T01-S07-I002',mode='voice').status_code==400
    page=submit(c,url,qid='T01-S07-I002',mode='voice',reviewed='yes')
    assert b'Saved as self-assessed.' in page.data
    submit(c,'/logout')
    submit(c,'/account',email='jay@example.org',password='sample-pass')
    assert b'Saved as self-assessed.' in c.get(url).data
    assert b'0 of 24' in c.get('/studio').data
    assert submit(c,'/lesson/0?section=1',qid='T01-S02-I002',mode='voice',reviewed='yes').status_code==400

@pytest.mark.parametrize('lesson,path,ratings,replies',[
    (0,'english',(0,1,2),("I'm Anu.","I enjoy robotics.","Yes, see you there after lunch!")),
    (19,'english',(2,1,2),("When and where is it?","2:30 pm · Library entrance","Meet at the library entrance at 2:30.")),
    (7,'english',(2,2,1),("Show your ID.","Sign the register.","Sign it out now, then take it with you.")),
    (9,'english',(2,2,2),("One dosa please.","Yes, I'll have idli instead, please.","Pack it to go.")),
    (9,'english',(2,2,2),("A dosa please.","No, thanks. I'll skip lunch here today.","Thanks, you too.")),
    (24,'interview',(2,2,2),("I'd like a quality role.","I revised the drawings.","Who would guide me during training?"))
])
def test_placed_conversation(app,lesson,path,ratings,replies):
    c=enroll(app,'anu',path,ratings)
    url=f'/speaking/{lesson}'
    assert f'href="{url}"'.encode() in c.get('/studio').data
    submit(c,url,action='begin')
    assert b'Try again.' in submit(c,url,step=0,answer='x').data
    for step,reply in enumerate(replies):
        page=submit(c,url,step=step,answer=reply)
        assert page.status_code==200
        if lesson==9 and step==0:
            assert b'sold out' in page.data
        if lesson==9 and step==1 and reply.startswith('No'):
            assert b'canteen-declined.mp3' in page.data
    assert b'Progress saved.' in page.data
    assert b'Progress saved.' in submit(c,url,step=2,answer=replies[2]).data
    submit(c,'/logout')
    submit(c,'/account',email='anu@example.org',password='sample-pass')
    assert b'1 completed' in c.get('/studio').data
    assert b'Progress saved.' in c.get(url).data
    assert b'0 of 3 turns saved' in submit(c,url,restart='yes').data
    assert scalar(app,'select count(*) from scene_completions')==1

def test_scene_entitlements_and_partial_question(app):
    c=enroll(app,'dev','english',(2,1,2))
    submit(c,'/speaking/19',action='begin')
    assert b'Try again.' in submit(c,'/speaking/19',step=0,answer='Where is it?').data
    assert c.get('/speaking/24').status_code==403
    assert c.get('/speaking/7',follow_redirects=True).request.path=='/wallet'
    purchase(c)
    assert c.get('/speaking/7').status_code==200
    assert submit(c,'/speaking/24',step=0,answer='Software').status_code==403
    submit(c,'/refund/1')
    assert submit(c,'/speaking/7',step=0,answer='Show your card').request.path=='/wallet'
