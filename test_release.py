import hashlib
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
from zipfile import ZipFile

from deploy.package import package
from tools.local_invite import local_invite


def test_release_contains_runtime_and_no_private_storage(tmp_path):
    bundle = package(tmp_path / 'release.zip')
    with ZipFile(bundle) as archive:
        names = set(archive.namelist())
        assert {'app.py', 'workbook_data.json', 'practice_keys.json', 'practice_context.json',
                'practice_engine.py', 'practice_routes.py', '__main__.py', 'wsgi.py',
                'templates/question_lesson.html', 'static/voice.js'} <= names
        assert not any('/instance/' in '/' + n or n.endswith(('.db', '.key', '.env')) for n in names)


def test_install_twice_preserves_database_invite_and_session_key(tmp_path):
    bundle = package(tmp_path / 'release.zip')
    host = tmp_path / 'host'
    data = host / 'data'
    data.mkdir(parents=True)
    key = os.urandom(32)
    (data / 'session.key').write_bytes(key)
    url = local_invite(data)
    token_digest = hashlib.sha256(url.split('#')[1].encode()).hexdigest()
    with sqlite3.connect(data / 'learning.db') as db:
        db.execute('CREATE TABLE preserved_progress(uid INTEGER, answer TEXT)')
        db.execute('INSERT INTO preserved_progress VALUES(1, ?)', ('synthetic progress',))
    db.close()
    env = dict(os.environ, BOL_HOST_DIR=str(host))
    releases = []
    for _ in range(2):
        subprocess.run([sys.executable, str(bundle)], env=env, check=True, capture_output=True)
        releases.append((host / 'active-release').read_text())
    assert releases[0] != releases[1]
    assert (data / 'session.key').read_bytes() == key
    with sqlite3.connect(data / 'learning.db') as db:
        assert db.execute('SELECT answer FROM preserved_progress').fetchone()[0] == 'synthetic progress'
        assert db.execute('SELECT active FROM beta_invites WHERE digest=?', (token_digest,)).fetchone()[0] == 1
    db.close()


def test_local_invite_supports_private_beta_signup(tmp_path, monkeypatch):
    from app import create_app
    monkeypatch.setenv('BOL_DATA_DIR', str(tmp_path))
    app = create_app({'TESTING': True})
    client = app.test_client()
    assert client.get('/account?mode=register').status_code == 403
    invite = local_invite(tmp_path)
    client.get('/invite')
    with client.session_transaction() as session:
        csrf = session['csrf']
    response = client.post('/invite', data={'csrf': csrf, 'token': invite.split('#')[1]}, follow_redirects=True)
    assert response.status_code == 200 and b'Create account' in response.data
