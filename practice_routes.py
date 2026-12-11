from flask import request,render_template,redirect,url_for,abort,flash
from practice_engine import BOOK,grade,normalize

SCHEMA='''
CREATE TABLE IF NOT EXISTS question_progress(uid INTEGER,lesson INTEGER,qid TEXT,answer TEXT,status TEXT,attempts INTEGER DEFAULT 1,PRIMARY KEY(uid,lesson,qid));
CREATE TABLE IF NOT EXISTS question_attempts(id INTEGER PRIMARY KEY,uid INTEGER,lesson INTEGER,qid TEXT,answer TEXT,status TEXT,created TEXT DEFAULT CURRENT_TIMESTAMP);
'''

def completed_chapters(con,uid):
    saved={(r['lesson'],r['qid']):dict(r) for r in con.execute('SELECT * FROM question_progress WHERE uid=?',(uid,))}
    done={}
    for i,t in enumerate(BOOK):
        qs=[q for s in t['sections'] for q in s['questions']]
        if qs and all(earns_credit(q,saved.get((i,q['id']),{})) for q in qs):
            done[i]=int(any(saved[(i,q['id'])]['status']=='self_assessed' for q in qs))
    return done

def earns_credit(question,saved):
    if question['key_status']=='review_required':return False
    if question['key_status']=='self_review':return saved.get('status')=='self_assessed'
    return saved.get('status')=='correct' and grade(question,saved.get('answer','')) is True

def question_lesson(con,uid,i,talk,unit):
    topic=BOOK[i]
    try: section=int(request.args.get('section','0'))
    except ValueError: abort(400)
    if not 0<=section<len(topic['sections']):abort(404)
    activity=topic['sections'][section]
    if request.method=='POST':
        q=next((q for q in activity['questions'] if q['id']==request.form.get('qid')),None)
        if not q:abort(400)
        voice=request.form.get('mode')=='voice'
        reviewed=request.form.get('reviewed')=='yes'
        answer=request.form.get('answer','').strip()
        if voice:
            if q['key_status']!='self_review' or not reviewed:abort(400)
            answer='[Private spoken response; self-reviewed]'
        elif not answer or len(answer)>6000:abort(400)
        if q['options']:
            choice=next((o for o in q['options'] if normalize(o)==normalize(answer)),None)
            if choice is None:abort(400)
            answer=choice
        correct=grade(q,answer)
        status=('correct' if correct else 'incorrect') if correct is not None else ('self_assessed' if reviewed and q['key_status']=='self_review' else 'review_pending')
        con.execute('INSERT INTO question_attempts(uid,lesson,qid,answer,status) VALUES(?,?,?,?,?)',(uid,i,q['id'],answer,status))
        con.execute('INSERT INTO question_progress VALUES(?,?,?,?,?,1) ON CONFLICT(uid,lesson,qid) DO UPDATE SET answer=excluded.answer,status=excluded.status,attempts=question_progress.attempts+1',(uid,i,q['id'],answer,status))
        con.commit()
        return redirect(url_for('lesson',i=i,section=section,_anchor=q['id']),303)
    saved={r['qid']:dict(r) for r in con.execute('SELECT * FROM question_progress WHERE uid=? AND lesson=?',(uid,i))}
    complete=[]
    for s in topic['sections']:
        complete.append(all(earns_credit(q,saved.get(q['id'],{})) for q in s['questions']))
    # Legacy set-level attempts remain stored, but cannot establish item-level completion.
    all_done=all(complete)
    if all_done:
        assessed=any(x['status']=='self_assessed' for x in saved.values())
        con.execute('INSERT OR REPLACE INTO workbook_complete VALUES(?,?,?)',(uid,i,int(assessed)));con.commit()
    mistakes=sum(saved.get(q['id'],{}).get('status')=='incorrect' for q in activity['questions'])
    return render_template('question_lesson.html',i=i,unit=unit,talk=talk,topic=topic,activity=activity,section=section,saved=saved,section_complete=complete,all_done=all_done,mistakes=mistakes,review_only=request.args.get('review')=='mistakes')
