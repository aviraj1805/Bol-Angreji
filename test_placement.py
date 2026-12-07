import pytest
from test_platform import app, enroll, submit, scalar


@pytest.mark.parametrize('path,scores,expected',[
    ('interview',(0,2,2),0), ('english',(2,0,2),19), ('interview',(2,2,0),7),
    ('english',(2,2,2),9), ('interview',(2,2,2),24)
])
def test_five_suggestions_keep_chosen_path(app,path,scores,expected):
    c=enroll(app,'participant',path,scores)
    assert scalar(app,'SELECT start FROM users')==expected
    assert scalar(app,'SELECT path FROM users')==path
    assert f'href="/speaking/{expected}"'.encode() in c.get('/diagnostic').data
    assert b'Try it</button>' in c.get(f'/speaking/{expected}').data


def test_reminder_retake_and_incomplete_event(app):
    c=enroll(app,'returning','interview')
    submit(c,'/diagnostic',phase='result',action='retry')
    result=submit(c,'/diagnostic',phase='intro',part='intro')
    assert b'Your introduction is clear' in result.data
    submit(c,'/logout')
    submit(c,'/account',email='returning@example.org',password='sample-pass')
    assert b'Your introduction is clear' in c.get('/diagnostic').data
    result=submit(c,'/diagnostic',phase='question',part='question')
    assert b'robotics open day' in result.data
    result=submit(c,'/diagnostic',phase='ask',part='time')
    assert b'library entrance' in result.data and b'event-1.mp3' in result.data
    submit(c,'/diagnostic',phase='confirm',confirm='correct')
    submit(c,'/diagnostic',phase='task',part=['goal','action','result'])
    assert scalar(app,'SELECT start FROM users')==19
    assert scalar(app,'SELECT path FROM users')=='interview'
