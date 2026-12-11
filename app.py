import os
import hashlib
import re
import secrets
import sqlite3
import time
from functools import wraps
from pathlib import Path
import json
from flask import Flask, abort, flash, g, redirect, render_template as render, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash
from curriculum import english, interview
from scenarios import SCENES, DECLINED, scene_turn, understood
from teaching import chapter
from practice_routes import question_lesson, completed_chapters, SCHEMA as QUESTION_SCHEMA

WORKBOOK = json.loads((Path(__file__).resolve().parent / "workbook_data.json").read_text(encoding="utf-8"))["topics"]

PATHS = {"english": "English Only", "interview": "English + Interview Communication"}
N = len(english)
SCHEMA = """
CREATE TABLE IF NOT EXISTS beta_invites(digest TEXT PRIMARY KEY, active INTEGER NOT NULL);
CREATE TABLE IF NOT EXISTS beta_members(uid INTEGER PRIMARY KEY);
CREATE TABLE IF NOT EXISTS narration_preferences(uid INTEGER PRIMARY KEY, speed TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS chapter_starts(uid INTEGER, kind TEXT, lesson INTEGER, PRIMARY KEY(uid,kind,lesson));
CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY, email TEXT UNIQUE, password TEXT, name TEXT, code TEXT UNIQUE, path TEXT, start INTEGER);
CREATE TABLE IF NOT EXISTS diagnostics(uid INTEGER PRIMARY KEY, phase TEXT DEFAULT 'intro', intro_ok INTEGER DEFAULT 0, ask_ok INTEGER DEFAULT 0, event_ok INTEGER DEFAULT 0);
CREATE TABLE IF NOT EXISTS answers(uid INTEGER, step INTEGER, rating INTEGER, PRIMARY KEY(uid,step));
CREATE TABLE IF NOT EXISTS practice(uid INTEGER, lesson INTEGER, turn INTEGER, answer TEXT, ok INTEGER, PRIMARY KEY(uid,lesson,turn));
CREATE TABLE IF NOT EXISTS complete(uid INTEGER, lesson INTEGER, PRIMARY KEY(uid,lesson));
CREATE TABLE IF NOT EXISTS workbook_practice(uid INTEGER, lesson INTEGER, step INTEGER, answer TEXT, self_assessed INTEGER NOT NULL DEFAULT 1, PRIMARY KEY(uid,lesson,step));
CREATE TABLE IF NOT EXISTS workbook_complete(uid INTEGER, lesson INTEGER, self_assessed INTEGER NOT NULL DEFAULT 0, PRIMARY KEY(uid,lesson));
CREATE TABLE IF NOT EXISTS scene_answers(uid INTEGER, lesson INTEGER, turn INTEGER, answer TEXT, PRIMARY KEY(uid,lesson,turn));
CREATE TABLE IF NOT EXISTS scene_completions(uid INTEGER, lesson INTEGER, PRIMARY KEY(uid,lesson));
CREATE TABLE IF NOT EXISTS orders(id INTEGER PRIMARY KEY, uid INTEGER, ref INTEGER, price INTEGER, commission INTEGER, status TEXT, created TEXT DEFAULT CURRENT_TIMESTAMP, refunded TEXT);
CREATE UNIQUE INDEX IF NOT EXISTS active_order ON orders(uid) WHERE status='paid';
CREATE TABLE IF NOT EXISTS receipts(uid INTEGER, token TEXT, PRIMARY KEY(uid,token));
CREATE TABLE IF NOT EXISTS ledger(id INTEGER PRIMARY KEY, uid INTEGER, order_id INTEGER, kind TEXT, amount INTEGER, created TEXT DEFAULT CURRENT_TIMESTAMP, UNIQUE(order_id,kind));
CREATE TABLE IF NOT EXISTS throttles(key TEXT PRIMARY KEY, count INTEGER, since INTEGER);
"""
def speaking_tip(lesson, answer):
    words=re.findall(r"[a-z']+",answer.lower())
    if len(words)>85:
        return "Try a shorter version. Lead with the point you want the listener to remember."
    if lesson==19 and "?" not in answer:
        return "Read your transcript as a question. Use a question word and end each written question with a question mark."
    if lesson>=N and "i" not in words and "my" not in words:
        return "Your transcript leaves your own role unclear. Add one sentence about what you personally did or would do."
    if len(words)<12:
        return "Your response is brief. Give your listener one concrete detail, such as a person, time or result."
    if lesson>=N:
        return "Read your answer back. Could the interviewer repeat your main point? End with the outcome or next action."
    return f"Read your example aloud again. Check this point in your own wording: {english[lesson][1]}"

def create_app(settings=None):
    app = Flask(__name__)
    folder = Path(os.environ.get("BOL_DATA_DIR",app.instance_path))
    folder.mkdir(mode=0o700,parents=True,exist_ok=True)
    keyfile = folder / "session.key"
    if not keyfile.exists():
        try:
            with os.fdopen(os.open(keyfile,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600),"wb") as f:
                f.write(secrets.token_bytes(32))
        except FileExistsError:
            pass
    app.config.update(SECRET_KEY=keyfile.read_bytes(), DATABASE=str(folder/"learning.db"), PRIVATE_BETA=True,
                      PRICE=int(os.getenv("COURSE_PRICE",600)), COMMISSION=int(os.getenv("REFERRAL_COMMISSION",200)),
                      SESSION_COOKIE_SAMESITE="Lax", MAX_CONTENT_LENGTH=64000)
    app.config.update(settings or {})
    if not 0 <= app.config["COMMISSION"] <= app.config["PRICE"] or app.config["PRICE"] < 1:
        raise ValueError("Set a positive whole-rupee price and a commission within the price.")
    with sqlite3.connect(app.config["DATABASE"]) as con:
        con.executescript(SCHEMA)
        con.executescript(QUESTION_SCHEMA)
        con.execute("BEGIN IMMEDIATE")
        for table in ("scene_answers","scene_completions","practice","complete"):
            if "self_assessed" not in {row[1] for row in con.execute(f"PRAGMA table_info({table})")}:
                con.execute(f"ALTER TABLE {table} ADD COLUMN self_assessed INTEGER NOT NULL DEFAULT 0")
    con.close()

    def db():
        if "db" not in g:
            g.db = sqlite3.connect(app.config["DATABASE"], timeout=10)
            g.db.row_factory = sqlite3.Row
        return g.db

    def one(sql,*args):
        return db().execute(sql,args).fetchone()

    def rows(sql,*args):
        return db().execute(sql,args).fetchall()

    def go(endpoint, **kw):
        return redirect(url_for(endpoint, **kw),303)

    def title(i):
        return english[i][0] if i<N else interview[i-N][0]

    def teaching_entry(talk,i):
        key=(g.user["id"],request.endpoint,i)
        if request.method=="POST" and request.form.get("action")=="begin":
            db().execute("INSERT OR IGNORE INTO chapter_starts VALUES(?,?,?)",key)
            return go(request.endpoint,i=i)
        if not one("SELECT 1 FROM chapter_starts WHERE uid=? AND kind=? AND lesson=?",*key):
            return render("teach.html",talk=talk)

    def auth(fn):
        @wraps(fn)
        def inner(*a,**kw):
            return fn(*a,**kw) if g.user else go("account")
        return inner

    def paid():
        if app.config["PRIVATE_BETA"]:
            return one("SELECT 1 FROM beta_members WHERE uid=?",g.user["id"])
        return one("SELECT * FROM orders WHERE uid=? AND status='paid'",g.user["id"])

    def valid_invite():
        return one("SELECT 1 FROM beta_invites WHERE active=1 AND digest=?",session.get("invite",""))

    def balance():
        return one("SELECT coalesce(sum(amount),0) AS total FROM ledger WHERE uid=?",g.user["id"])["total"]

    @app.before_request
    def setup():
        if request.endpoint == "static":
            file=request.view_args.get("filename","")
            if (app.config["PRIVATE_BETA"] and file.startswith(("teacher/","dialogue/"))
                    and file!="dialogue/recruiter-1.mp3"
                    and not one("SELECT 1 FROM beta_members WHERE uid=?",session.get("uid",-1))):
                abort(403)
            return
        session.setdefault("csrf",secrets.token_hex(24))
        if request.method=="POST" and not secrets.compare_digest(session["csrf"],request.form.get("csrf","")):
            abort(400)
        g.user = one("SELECT * FROM users WHERE id=?",session["uid"]) if "uid" in session else None
        if app.config["PRIVATE_BETA"]:
            if request.endpoint in {"wallet","checkout","refund","payout"}:
                abort(404)
            if g.user and not paid():
                session.pop("uid",None)
                g.user=None

    @app.after_request
    def headers(res):
        res.headers["Cache-Control"]="no-store"
        res.headers["X-Content-Type-Options"]="nosniff"
        res.headers["Referrer-Policy"]="no-referrer"
        return res

    @app.teardown_appcontext
    def close(error):
        if "db" in g:
            g.db.close()

    @app.context_processor
    def context():
        pref=one("SELECT speed FROM narration_preferences WHERE uid=?",g.user["id"]) if g.user else None
        return dict(paths=PATHS,title=title,price=app.config["PRICE"],commission=app.config["COMMISSION"],N=N, speaking_tip=speaking_tip,narration_speed=pref[0] if pref else "1.15")

    @app.post("/narration-speed")
    @auth
    def narration_speed():
        speed=request.form.get("speed")
        if speed not in ("1","1.15","1.3"):
            abort(400)
        with db():
            db().execute("INSERT OR REPLACE INTO narration_preferences VALUES(?,?)",(g.user["id"],speed))
        return "",204

    @app.route("/")
    def home():
        code=request.args.get("ref","").strip().upper()
        if code:
            session["ref"]=code[:24]
        return go("studio") if g.user else render("home.html",project=chapter("lesson",25),topics=english)

    @app.route("/invite",methods=["GET","POST"])
    def invite():
        if request.method=="GET":
            return render("invite.html")
        digest=hashlib.sha256(request.form.get("token","").strip().encode()).hexdigest()
        if not one("SELECT 1 FROM beta_invites WHERE active=1 AND digest=?",digest):
            session.pop("invite",None)
            return render("invite.html",invalid=True),403
        session["invite"]=digest
        return go("account",mode="register")

    @app.route("/account",methods=["GET","POST"])
    def account():
        mode=request.args.get("mode","login")
        if g.user:
            return go("studio")
        if mode=="register" and app.config["PRIVATE_BETA"] and not valid_invite():
            return render("invite.html",required=True),403
        if request.method=="POST":
            email=request.form.get("email","").strip().lower()
            password=request.form.get("password","")
            name=request.form.get("name","").strip()
            if mode=="register":
                if not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+",email) or len(email)>254 or not 8<=len(password)<=256 or not 1<=len(name)<=60:
                    flash("Enter a name, valid email and a password of 8–256 characters.")
                    return render("account.html",mode=mode),400
                try:
                    with db():
                        db().execute("BEGIN IMMEDIATE")
                        if app.config["PRIVATE_BETA"] and not valid_invite():
                            abort(403)
                        uid=db().execute("INSERT INTO users(name,email,password,code) VALUES(?,?,?,?)",
                                     (name,email,generate_password_hash(password),secrets.token_hex(5).upper())).lastrowid
                        if app.config["PRIVATE_BETA"]:
                            db().execute("INSERT INTO beta_members VALUES(?)",(uid,))
                except sqlite3.IntegrityError:
                    flash("This email already has an account. Sign in to continue.")
                    return render("account.html",mode=mode),409
            else:
                key=request.remote_addr or "local"
                now=int(time.time())
                with db():
                    db().execute("""INSERT INTO throttles VALUES(?,1,?) ON CONFLICT(key) DO UPDATE SET
                        count=CASE WHEN since<? THEN 1 ELSE count+1 END, since=CASE WHEN since<? THEN excluded.since ELSE since END""",(key,now,now-300,now-300))
                if one("SELECT count FROM throttles WHERE key=?",key)["count"]>30:
                    flash("Too many attempts. Try again in five minutes.")
                    return render("account.html",mode=mode),429
            user=one("SELECT * FROM users WHERE email=?",email)
            if not user or not check_password_hash(user["password"],password):
                flash("Check your email and password.")
                return render("account.html",mode=mode),401
            if app.config["PRIVATE_BETA"] and not one("SELECT 1 FROM beta_members WHERE uid=?",user["id"]):
                with db():
                    db().execute("BEGIN IMMEDIATE")
                    if not valid_invite():
                        return render("invite.html",required=True),403
                    db().execute("INSERT OR IGNORE INTO beta_members VALUES(?)",(user["id"],))
            ref=session.get("ref","")
            session.clear()
            session.update(uid=user["id"],ref=ref)
            return go("studio")
        return render("account.html",mode=mode)

    @app.post("/logout")
    def logout():
        session.clear()
        return go("home")

    @app.route("/path",methods=["GET","POST"])
    @auth
    def path():
        if g.user["path"] and not app.config["PRIVATE_BETA"]:
            return go("studio")
        if request.method=="POST":
            choice=request.form.get("path")
            if choice not in PATHS:
                abort(400)
            with db():
                db().execute("UPDATE users SET path=?,start=CASE WHEN start IN (9,24) THEN ? ELSE start END WHERE id=?",
                             (choice,24 if choice=="interview" else 9,g.user["id"]))
            return go("studio" if g.user["start"] is not None else "assess")
        return render("path.html")

    @app.route("/diagnostic",methods=["GET","POST"])
    @auth
    def assess():
        uid=g.user["id"]
        if not g.user["path"]:
            return go("path")
        with db():
            if request.method=="POST":
                db().execute("BEGIN IMMEDIATE")
            run=one("SELECT * FROM diagnostics WHERE uid=?",uid)
            start=one("SELECT start FROM users WHERE id=?",uid)[0]
            phase=run["phase"] if run else ("result" if start is not None else "intro")
            if request.method=="GET":
                if phase=="result":
                    return render("placement.html",scene=SCENES[start],start=start)
                return render("diagnostic.html",phase=phase)
            if request.form.get("phase")!=phase:
                return go("assess")
            if phase=="result":
                if request.form.get("action")=="retry":
                    db().execute("INSERT OR REPLACE INTO diagnostics(uid) VALUES(?)",(uid,))
                return go("assess")
            db().execute("INSERT OR IGNORE INTO diagnostics(uid) VALUES(?)",(uid,))
            parts=set(request.form.getlist("part"))
            if phase in ("intro","intro_retry","question"):
                clear=phase=="question" or "intro" in parts
                asked="question" in parts
                if phase=="intro" and not (clear and asked):
                    next_phase="question" if clear else "intro_retry"
                else:
                    next_phase="ask"
                db().execute("UPDATE diagnostics SET phase=?,intro_ok=? WHERE uid=?",(next_phase,clear and asked,uid))
            elif phase=="ask":
                both={"time","place"}<=parts
                db().execute("UPDATE diagnostics SET phase='confirm',ask_ok=? WHERE uid=?",(both,uid))
            elif phase=="confirm":
                answer=request.form.get("confirm")
                if answer not in ("correct","time","place","unsure"):
                    abort(400)
                db().execute("UPDATE diagnostics SET phase='task',event_ok=? WHERE uid=?",(run["ask_ok"] and answer=="correct",uid))
                flash("Correct: 2:30 pm at the library entrance." if answer=="correct" else "The meeting is at 2:30 pm at the library entrance.")
            elif phase=="task":
                task_ok={"goal","action","result"}<=parts
                start=(0 if not run["intro_ok"] else 19 if not run["event_ok"] else 7 if not task_ok
                       else N if g.user["path"]=="interview" else 9)
                db().execute("UPDATE users SET start=? WHERE id=?",(start,uid))
                db().execute("UPDATE diagnostics SET phase='result' WHERE uid=?",(uid,))
            return go("assess")

    @app.get("/studio")
    @auth
    def studio():
        if not g.user["path"]:
            return go("path")
        if g.user["start"] is None:
            return go("assess")
        uid=g.user["id"]
        done=completed_chapters(db(),uid)
        done.update(dict(rows("SELECT lesson,self_assessed FROM complete WHERE uid=? AND lesson>=?",uid,N)))
        total=N+(len(interview) if g.user["path"]=="interview" else 0)
        active=paid()
        start=g.user["start"]
        nxt=next((i for i in [start,*range(total)] if i not in done and (active or i==start)),None)
        scene_done=dict(rows("SELECT lesson,self_assessed FROM scene_completions WHERE uid=?",uid))
        return render("studio.html",done=done,total=total,active=active,nxt=nxt,interview=interview,
                      scenes=SCENES,scene_done=scene_done)

    @app.route("/speaking/<int:i>",methods=["GET","POST"])
    @auth
    def conversation(i):
        scene=SCENES.get(i)
        if not scene:
            abort(404)
        if i>=N and g.user["path"]!="interview":
            abort(403)
        if g.user["start"] is None:
            return go("studio")
        uid=g.user["id"]
        feedback=answer=""
        with db():
            if request.method=="POST":
                db().execute("BEGIN IMMEDIATE")
            if i!=g.user["start"] and not paid():
                return go("wallet")
            talk=chapter("conversation",i)
            entry=teaching_entry(talk,i)
            if entry is not None:
                return entry
            saved=rows("SELECT answer,self_assessed FROM scene_answers WHERE uid=? AND lesson=? ORDER BY turn",uid,i)
            step=len(saved)
            past=[("Self-assessed · " if row["self_assessed"] else "") + scene_turn(scene,j,saved).accomplishment for j,row in enumerate(saved)]
            current=scene_turn(scene,step,saved) if step<len(scene.turns) else None
            if request.method=="POST":
                if request.form.get("restart")=="yes" and current is None:
                    db().execute("DELETE FROM scene_answers WHERE uid=? AND lesson=?",(uid,i))
                    return go("conversation",i=i)
                if current is None or request.form.get("step")!=str(step):
                    return go("conversation",i=i)
                answer=request.form.get("answer","").strip()
                if len(answer)>1200:
                    abort(400)
                spoken=request.form.get("mode")=="voice"
                if spoken and request.form.get("reviewed")!="yes":
                    abort(400)
                if spoken and not current.options:
                    answer=""
                    ok=True
                else:
                    ok=understood(current,answer)
                if ok:
                    db().execute("INSERT INTO scene_answers(uid,lesson,turn,answer,self_assessed) VALUES(?,?,?,?,?)",(uid,i,step,answer,spoken))
                    if step+1==len(scene.turns):
                        assessed=spoken or any(r["self_assessed"] for r in saved)
                        db().execute("INSERT OR REPLACE INTO scene_completions(uid,lesson,self_assessed) VALUES(?,?,?)",(uid,i,assessed))
                    return go("conversation",i=i)
                feedback=current.hint
        clip="canteen-declined" if current is DECLINED else f"{scene.slug}-{step}"
        return render("conversation.html",scene=scene,step=step,current=current,past=past,
                      clip=clip,feedback=feedback,answer=answer,i=i,talk=talk)

    @app.route("/lesson/<int:i>",methods=["GET","POST"])
    @auth
    def lesson(i):
        uid=g.user["id"]
        if i>=N+len(interview):
            abort(404)
        if i>=N and g.user["path"]!="interview":
            abort(403)
        if g.user["start"] is None:
            return go("studio")
        with db():
            if request.method=="POST":
                db().execute("BEGIN IMMEDIATE")
            if i!=g.user["start"] and not paid():
                return go("wallet")
            talk=chapter("lesson",i)
            entry=teaching_entry(talk,i)
            if entry is not None:
                return entry
            unit=english[i] if i<N else interview[i-N]
            if i < N:
                return question_lesson(db(),g.user['id'],i,talk,unit)
            prompts=[unit[3],unit[6]] if i<N else unit[2]
            saved=rows("SELECT * FROM practice WHERE uid=? AND lesson=? ORDER BY turn",uid,i)
            turn=next((j for j in range(len(prompts)) if j>=len(saved) or not saved[j]["ok"]),len(prompts))
            if request.method=="POST":
                if request.form.get("turn")!=str(turn) or turn>=len(prompts):
                    return go("lesson",i=i)
                ans=request.form.get("answer","").strip()
                quiz=i<N and turn==0
                spoken=request.form.get("mode")=="voice"
                if spoken:
                    if quiz or request.form.get("reviewed")!="yes":
                        abort(400)
                    ans=""
                    ok=True
                else:
                    if not ans or len(ans)>3000:
                        abort(400)
                    ok=ans.casefold()==unit[4].casefold() if quiz else len(ans.split())>=4
                db().execute("INSERT OR REPLACE INTO practice(uid,lesson,turn,answer,ok,self_assessed) VALUES(?,?,?,?,?,?)",(uid,i,turn,ans,ok,spoken))
                if ok and turn==len(prompts)-1:
                    assessed=spoken or any(r["self_assessed"] for r in saved)
                    db().execute("INSERT OR REPLACE INTO complete(uid,lesson,self_assessed) VALUES(?,?,?)",(uid,i,assessed))
                return go("lesson",i=i)
        return render("lesson.html",i=i,unit=unit,prompts=prompts,saved=saved,turn=turn,talk=talk)

    @app.post("/revise/<int:i>")
    @auth
    def revise(i):
        with db():
            db().execute("BEGIN IMMEDIATE")
            if i>=N and g.user["path"]!="interview":
                abort(403)
            if i!=g.user["start"] and not paid():
                return go("wallet")
            if i < N:
                db().execute("DELETE FROM question_progress WHERE uid=? AND lesson=?",(g.user["id"],i))
                db().execute("DELETE FROM workbook_practice WHERE uid=? AND lesson=?",(g.user["id"],i))
                db().execute("DELETE FROM workbook_complete WHERE uid=? AND lesson=?",(g.user["id"],i))
            else:
                db().execute("DELETE FROM practice WHERE uid=? AND lesson=?",(g.user["id"],i))
                db().execute("DELETE FROM complete WHERE uid=? AND lesson=?",(g.user["id"],i))
        return go("lesson",i=i)

    @app.get("/wallet")
    @auth
    def wallet():
        if g.user["start"] is None:
            return go("studio")
        uid=g.user["id"]
        session.setdefault("checkout_token",secrets.token_hex(16))
        return render("wallet.html",active=paid(),orders=rows("SELECT * FROM orders WHERE uid=? ORDER BY id DESC",uid),
                      entries=rows("SELECT * FROM ledger WHERE uid=? ORDER BY id DESC",uid),balance=balance())

    @app.post("/checkout")
    @auth
    def checkout():
        if g.user["start"] is None:
            return go("studio")
        code=request.form.get("ref","").strip().upper()
        with db():
            db().execute("BEGIN IMMEDIATE")
            if paid():
                return go("wallet")
            token=request.form.get("token","")
            if one("SELECT 1 FROM receipts WHERE uid=? AND token=?",g.user["id"],token):
                return go("wallet")
            if not token or token!=session.get("checkout_token"):
                abort(400)
            ref=one("SELECT id FROM users WHERE code=?",code) if code else None
            if code and (not ref or ref[0]==g.user["id"]):
                flash("Enter another student's valid code or leave the field empty.")
                return go("wallet")
            oid=db().execute("INSERT INTO orders(uid,ref,price,commission,status) VALUES(?,?,?,?,'paid')",
                         (g.user["id"],ref[0] if ref else None,app.config["PRICE"],app.config["COMMISSION"] if ref else 0)).lastrowid
            if ref:
                db().execute("INSERT INTO ledger(uid,order_id,kind,amount) VALUES(?,?,'Commission',?)",(ref[0],oid,app.config["COMMISSION"]))
            db().execute("INSERT INTO receipts VALUES(?,?)",(g.user["id"],token))
        session.pop("checkout_token",None)
        session.pop("ref",None)
        flash("Test purchase complete. Your path is open.")
        return go("wallet")

    @app.post("/refund/<int:oid>")
    @auth
    def refund(oid):
        with db():
            db().execute("BEGIN IMMEDIATE")
            order=one("SELECT * FROM orders WHERE id=? AND uid=?",oid,g.user["id"])
            if not order:
                abort(404)
            if order["status"]=="paid":
                db().execute("UPDATE orders SET status='refunded', refunded=CURRENT_TIMESTAMP WHERE id=?",(oid,))
                if order["ref"]:
                    db().execute("INSERT INTO ledger(uid,order_id,kind,amount) VALUES(?,?,'Refund reversal',?)",(order["ref"],oid,-order["commission"]))
        flash("Test refund recorded.")
        return go("wallet")

    @app.post("/payout")
    @auth
    def payout():
        with db():
            db().execute("BEGIN IMMEDIATE")
            amount=balance()
            if amount>0:
                db().execute("INSERT INTO ledger(uid,kind,amount) VALUES(?,'Test payout',?)",(g.user["id"],-amount))
                flash("Test payout recorded.")
            else:
                flash("A positive balance is required for a test payout.")
        return go("wallet")

    return app

if __name__=="__main__":
    create_app().run(host=os.getenv("HOST","127.0.0.1"), port=int(os.getenv("PORT","5050")))
