"""Build a source-allowlisted PythonAnywhere release without local accounts or keys."""
from pathlib import Path
from zipfile import ZIP_DEFLATED,ZipFile

ROOT=Path(__file__).resolve().parents[1]
def package(output):
    output.parent.mkdir(parents=True,exist_ok=True)
    with ZipFile(output,"w",ZIP_DEFLATED) as archive:
        for name in ("app.py","curriculum.py","scenarios.py","teaching.py","workbook_data.json","practice_engine.py","practice_routes.py","practice_keys.json","practice_context.json","requirements.txt"):
            archive.write(ROOT/name,name)
        for name in ("manage_beta.py","wsgi.py","install_release.py"):
            archive.write(ROOT/"deploy"/name,"__main__.py" if name=="install_release.py" else name)
        for directory,extensions in (("templates",{".html"}),("static",{".js",".css",".mp3"})):
            for path in sorted((ROOT/directory).rglob("*")):
                if path.is_file() and path.suffix in extensions and not any(part.startswith(".") for part in path.relative_to(ROOT).parts):
                    archive.write(path,path.relative_to(ROOT))
    return output

if __name__=="__main__":
    print(package(ROOT/"dist"/"bol-angreji-beta.zip"))
