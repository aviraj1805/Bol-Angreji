"""Founder-only commands. Run from the hosting account's private Bash console."""
import argparse
import hashlib
import os
from pathlib import Path
import secrets
import sqlite3
from urllib.parse import urlsplit

def manage(data_dir, action, origin=None):
    data_dir.mkdir(mode=0o700, parents=True, exist_ok=True)
    with sqlite3.connect(data_dir/"learning.db") as db:
        db.execute("CREATE TABLE IF NOT EXISTS beta_invites(digest TEXT PRIMARY KEY, active INTEGER NOT NULL)")
        db.execute("BEGIN IMMEDIATE")
        if action=="disable":
            db.execute("UPDATE beta_invites SET active=0")
            return "Invite disabled. Existing members keep access."
        parts=urlsplit(origin or "")
        if parts.scheme!="https" or not parts.hostname or parts.username or parts.password or parts.query or parts.fragment or parts.path not in ("","/"):
            raise ValueError("Provide the actual HTTPS homepage as --origin.")
        token=secrets.token_urlsafe(32)
        db.execute("UPDATE beta_invites SET active=0")
        db.execute("INSERT INTO beta_invites VALUES(?,1)",(hashlib.sha256(token.encode()).hexdigest(),))
        return origin.rstrip("/")+"/invite#"+token

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action",choices=("issue","disable"))
    parser.add_argument("--origin")
    args=parser.parse_args()
    directory=Path(os.environ.get("BOL_DATA_DIR",Path.home()/".bol-angreji"/"data"))
    print(manage(directory,args.action,args.origin))
