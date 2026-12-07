from html import unescape
import re

from curriculum import english, interview
from scenarios import SCENES
from teaching import chapter
from test_platform import app, enroll, purchase, submit


def test_teaching_for_every_chapter(app):
    student=enroll(app,'mira','interview')
    purchase(student)
    for kind,route,ids in [('lesson','lesson',range(len(english)+len(interview))),
                           ('conversation','speaking',SCENES)]:
        for i in ids:
            talk=chapter(kind,i)
            url=f'/{route}/{i}'
            page=student.get(url)
            assert page.status_code==200
            html=unescape(page.get_data(as_text=True))
            visible=re.sub('<[^>]+>','',html)
            assert all(part in visible for part in (talk.title,talk.visual[0],talk.explanation,talk.reason))
            assert '<mark>' in html or 'project-cards' in html
            assert all(sentence in visible for sentence in talk.example.rstrip('.').split('. '))
            assert 'Try it</button>' in html and 'name="answer"' not in html
            audio=f'/static/teacher/{talk.audio}.mp3'
            assert audio in html
            clip=student.get(audio)
            assert clip.status_code==200 and clip.mimetype=='audio/mpeg' and len(clip.data)>1000
            assert b'Try it</button>' in submit(student,url,step=0,turn=0,answer='Skip ahead').data
            practice=submit(student,url,action='begin')
            assert b'Revisit the explanation' in practice.data
            assert audio.encode() in practice.data
            assert b'Try it</button>' not in student.get(url).data


def test_diagnostic_stays_an_assessment(app):
    c=app.test_client()
    c.get('/')
    submit(c,'/account?mode=register',name='Asha',email='asha@example.org',password='student-pass')
    submit(c,'/path',path='english')
    for phase,fields in [('intro',{'part':['intro','question']}),('ask',{'part':['time','place']}),
                         ('confirm',{'confirm':'correct'}),('task',{'part':['goal','action','result']})]:
        page=c.get('/diagnostic').data
        assert b'name="phase"' in page and b'Try it</button>' not in page and b'/teacher/' not in page
        submit(c,'/diagnostic',phase=phase,**fields)
