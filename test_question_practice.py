import sqlite3
import pytest
from werkzeug.security import generate_password_hash
from app import create_app
from practice_engine import BOOK,grade

@pytest.fixture
def learner(tmp_path):
    app=create_app({'TESTING':True,'DATABASE':str(tmp_path/'test.db')})
    with sqlite3.connect(app.config['DATABASE']) as con:
        con.execute('INSERT INTO users VALUES(1,?,?,?,?,?,?)',('check@example.invalid',generate_password_hash('practice-check'),'Check','CHECK','english',0))
        con.execute('INSERT INTO beta_members VALUES(1)')
    client=app.test_client();client.get('/')
    with client.session_transaction() as s:s['uid']=1
    return app,client

def post(c,path,**data):
    with c.session_transaction() as s:data['csrf']=s['csrf']
    return c.post(path,data=data,follow_redirects=True)

@pytest.mark.parametrize('topic',range(24))
def test_every_section_controls_and_answers(learner,topic):
    app,c=learner
    assert b'Try it' in c.get(f'/lesson/{topic}').data
    post(c,f'/lesson/{topic}',action='begin')
    for si,s in enumerate(BOOK[topic]['sections']):
        path=f'/lesson/{topic}?section={si}'
        page=c.get(path);assert page.status_code==200
        for q in s['questions']:
            assert q['id'].encode() in page.data
            if q['answers']:
                assert q['key_status']=='verified'
                for answer in q['answers']: assert grade(q,answer) is True
                assert grade(q,'definitely-invalid') is False
            if q['options']:
                assert (b'<select' if q['kind']=='matching' else b'type="radio"') in page.data
        q=s['questions'][0]
        answer=(q['answers'] or q['options'] or ['An original test response.'])[0]
        result=post(c,path,qid=q['id'],answer=answer,reviewed='yes')
        assert result.status_code==200
        expected=b'Correct.' if q['answers'] else (b'Saved as self-assessed.' if q['key_status']=='self_review' else b'Draft saved')
        assert expected in result.data

def test_retry_signout_and_persistence(learner):
    app,c=learner;post(c,'/lesson/0',action='begin')
    path='/lesson/0?section=1';qid='T01-S02-I002'
    assert b'Try again.' in post(c,path,qid=qid,answer='decide').data
    assert b'Correct.' in post(c,path,qid=qid,answer='decision').data
    post(c,'/logout');post(c,'/account',email='check@example.invalid',password='practice-check')
    assert b'Attempt 2' in c.get(path).data
    with sqlite3.connect(app.config['DATABASE']) as con:
        assert con.execute('SELECT status FROM question_progress WHERE qid=?',(qid,)).fetchone()[0]=='correct'
        assert con.execute('SELECT count(*) FROM question_attempts').fetchone()[0]==2

def test_pending_keys_cannot_complete_and_access_isolated(learner):
    app,c=learner;post(c,'/lesson/4',action='begin')
    q=BOOK[4]['sections'][0]['questions'][0]
    response=post(c,'/lesson/4',qid=q['id'],answer='Unreviewed draft',reviewed='yes')
    assert b'Draft saved' in response.data
    assert b'0 of 24' in c.get('/studio').data
    post(c,'/lesson/0',action='begin')
    assert c.get('/lesson/24').status_code==403
    assert post(c,'/lesson/0',qid='invented',answer='x').status_code==400
    assert c.post('/lesson/0',data={'qid':'T01-S01-I002','answer':'x'}).status_code==400

def test_source_correction_is_explicit_and_answerable(learner):
    app,c=learner;post(c,'/lesson/1',action='begin')
    q=next(q for q in BOOK[1]['sections'][5]['questions'] if q['id']=='T02-S06-I006')
    assert q['source_correction'] and q['source_text'].endswith('tonight.')
    assert b'Source correction' in c.get('/lesson/1?section=5').data
    assert b'Correct.' in post(c,'/lesson/1?section=5',qid=q['id'],answer='they\u2019re').data

@pytest.mark.parametrize('topic',range(24))
def test_full_chapter_retry_save_resume_and_completion(learner,topic):
    """Exercise every response through the real route, not by seeding results."""
    from practice_routes import completed_chapters
    app,c=learner;post(c,f'/lesson/{topic}',action='begin')
    with c.session_transaction() as session:csrf=session['csrf']
    expected_count=0
    for si,section in enumerate(BOOK[topic]['sections']):
        path=f'/lesson/{topic}?section={si}'
        for q in section['questions']:
            expected_count+=1
            payload={'csrf':csrf,'qid':q['id']}
            if q['answers']:
                wrong=next((x for x in q['options'] if grade(q,x) is False),'not-an-answer')
                if not q['options'] or wrong in q['options']:
                    assert c.post(path,data={**payload,'answer':wrong}).status_code==303
                    with sqlite3.connect(app.config['DATABASE']) as con:
                        assert con.execute('SELECT status FROM question_progress WHERE qid=?',(q['id'],)).fetchone()[0]=='incorrect'
                answer=q['answers'][0]
            else:answer=(q['options'] or ['An original response reviewed against the guide.'])[0]
            assert c.post(path,data={**payload,'answer':answer,'reviewed':'yes'}).status_code==303
        page=c.get(path)
        assert (b'Section complete' in page.data)==all(q['key_status']!='review_required' for q in section['questions'])
    post(c,'/logout');post(c,'/account',email='check@example.invalid',password='practice-check')
    assert c.get(f'/lesson/{topic}').status_code==200
    with sqlite3.connect(app.config['DATABASE']) as con:
        con.row_factory=sqlite3.Row
        assert con.execute('SELECT count(*) FROM question_progress WHERE uid=1 AND lesson=?',(topic,)).fetchone()[0]==expected_count
        assert (topic in completed_chapters(con,1))==(topic!=4)

def test_key_provenance_and_natural_variants():
    qs={q['id']:q for t in BOOK for s in t['sections'] for q in s['questions']}
    assert grade(qs['T12-S02-I001'],"I didn't play the piano.")
    assert grade(qs['T09-S04-I006'],'are travelling')
    assert grade(qs['T09-S04-I006'],'are traveling')
    assert grade(qs['T20-S01-I005'],'To whom did you give the book?')
    assert grade(qs['T13-S06-I002-B03'],"didn't have")
    assert grade(qs['T16-S01-I002'],'shall eat')
    assert grade(qs['T10-S05-I009'],"She's written a letter.")
    assert grade(qs['T07-S03-I009'],'There is a book next to the laptop.')
    assert grade(qs['T08-S02-I003'],"She doesn't eat breakfast at 7 am.")
    assert grade(qs['T19-S03-I001'],'By December they will have been working on this project for two years.')
    for q in qs.values():
        assert q['key_source'] in {'open-ended review','proposed grammar key','unresolved','from module','teacher verified'}
        if q['key_status']=='self_review':assert q['rubric'] and not q['answers']
        if q['key_status']=='review_required':assert q['id'].startswith('T05-')
        if q['answers']:assert q['reviewer'] and q['key_source']=='proposed grammar key'

def test_self_review_never_grades_writing_and_progress_is_private(learner):
    app,c=learner;post(c,'/lesson/0',action='begin')
    q=BOOK[0]['sections'][6]['questions'][0]
    response=post(c,'/lesson/0?section=6',qid=q['id'],answer='My personal sentence',reviewed='yes')
    assert b'Saved as self-assessed.' in response.data
    with sqlite3.connect(app.config['DATABASE']) as con:
        con.execute('INSERT INTO users VALUES(2,?,?,?,?,?,?)',('other@example.invalid',generate_password_hash('other-only'),'Other','OTHER','english',0))
        con.execute('INSERT INTO beta_members VALUES(2)')
    with c.session_transaction() as s:s['uid']=2
    post(c,'/lesson/0',action='begin')
    assert b'My personal sentence' not in c.get('/lesson/0?section=6').data
    with sqlite3.connect(app.config['DATABASE']) as con:
        assert con.execute('SELECT count(*) FROM question_progress WHERE uid=2').fetchone()[0]==0

def test_noun_sections_complete_individually_and_review_mistakes(learner):
    app,c=learner;post(c,'/lesson/0',action='begin')
    path='/lesson/0?section=1';post(c,path,qid='T01-S02-I002',answer='decide')
    mistakes=c.get(path+'&review=mistakes')
    assert b'T01-S02-I002' in mistakes.data and b'id="T01-S02-I003"' not in mistakes.data
    for si,s in enumerate(BOOK[0]['sections']):
        for q in s['questions']:
            answer=(q['answers'] or q['options'] or ['My original response uses the requested grammar.'])[0]
            response=post(c,f'/lesson/0?section={si}',qid=q['id'],answer=answer,reviewed='yes')
            assert response.status_code==200
        assert b'Section complete' in response.data
    assert b'Chapter complete' in response.data
    assert b'1 of 24' in c.get('/studio').data
    post(c,'/logout');post(c,'/account',email='check@example.invalid',password='practice-check')
    assert b'Chapter complete' in c.get('/lesson/0').data

def test_source_theory_does_not_become_response_tasks():
    assert len(BOOK[19]['sections'][3]['questions'])==3
    assert not any('modal verbs' in q['text'].lower() for s in BOOK[19]['sections'] for q in s['questions'])
    assert BOOK[20]['source_theory'][0]=='Modal Verbs Theory'
    assert BOOK[21]['source_theory'][0]=='Active and Passive Voice Theory'
    assert len(BOOK[13]['sections'][5]['questions'])==10

def test_equivalent_contractions_and_unordered_identification():
    q=BOOK[0]['sections'][0]['questions'][0]
    assert grade(q,'Honesty, teacher and importance') is True
    assert grade(q,'honesty,teacher,importance') is True
    assert grade(q,'teacher, honesty, importance, explained') is False
    q=BOOK[8]['sections'][1]['questions'][0]
    assert grade(q,"She isn't cooking dinner.") is True
    assert grade(q,'She is cooking dinner.') is False

def test_all_source_items_have_render_blocks():
    import json
    from pathlib import Path
    source=json.loads(Path('workbook_data.json').read_text(encoding='utf-8'))['topics']
    for ti,t in enumerate(source):
        for si,s in enumerate(t['sections']):
            ids={b['source_id'] for b in BOOK[ti]['sections'][si]['blocks']}
            for ii,item in enumerate(s['items']):assert f'T{ti+1:02}-S{si+1:02}-I{ii+1:03}' in ids
