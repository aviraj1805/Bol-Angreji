"""Persistent host entry point. Reload the worker after installing a release."""
import os
import sys
from pathlib import Path

base=Path(os.environ.get("BOL_HOST_DIR",Path.home()/".bol-angreji"))
release=(base/"releases"/(base/"active-release").read_text().strip()).resolve()
sys.path.insert(0,str(release))
os.environ["BOL_DATA_DIR"]=str(base/"data")
from app import create_app
application=create_app({"SESSION_COOKIE_SECURE":True,"PRIVATE_BETA":True})
