"""Entry point inside the release zip. Installs code only; preserves live data."""
import os
from pathlib import Path
import tempfile
import sys
import zipfile

if __name__=="__main__":
    os.umask(0o077)
    base=Path(os.environ.get("BOL_HOST_DIR",Path.home()/".bol-angreji"))
    releases=base/"releases"
    releases.mkdir(parents=True,exist_ok=True)
    release=Path(tempfile.mkdtemp(prefix="beta-",dir=releases))
    with zipfile.ZipFile(sys.argv[0]) as archive:
        for item in archive.namelist():
            dest=(release/item).resolve()
            if not dest.is_relative_to(release.resolve()) or dest==release.resolve():
                raise ValueError("Invalid release entry")
            dest.parent.mkdir(parents=True,exist_ok=True)
            dest.write_bytes(archive.read(item))
    with tempfile.NamedTemporaryFile(mode="w",dir=base,delete=False) as version:
        version.write(release.name)
    os.replace(version.name,base/"active-release")
    for name in ("wsgi.py","manage_beta.py"):
        temporary=base/(name+".new")
        temporary.write_bytes((release/name).read_bytes())
        os.replace(temporary,base/name)
    print("Installed",release.name)
    print("WSGI entry:",base/"wsgi.py")
    print("Persistent learner storage:",base/"data")
    print("Reload your web app to activate this release.")
