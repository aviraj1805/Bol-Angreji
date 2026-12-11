# PythonAnywhere private beta

Use the free Beginner account at https://www.pythonanywhere.com. The public web application runs Flask with one worker. Its SQLite database and session key live in the account's private home directory, separately from each code release. Only the founder needs a hosting account.

## First release

1. Build with `python deploy/package.py`. Upload `dist/bol-angreji-beta.zip` into the home directory on the PythonAnywhere Files tab. The archive includes only application modules, templates, CSS, JavaScript, lesson audio and the deployment entry points.
2. In a Bash console, run the following. Use the same available Python 3.10+ version for the virtual environment and the web app.

   ```sh
   python3.10 ~/bol-angreji-beta.zip
   python3.10 -m venv ~/.bol-angreji/venv
   ~/.bol-angreji/venv/bin/pip install -r ~/.bol-angreji/releases/"$(cat ~/.bol-angreji/active-release)"/requirements.txt
   ```
3. On the Web tab add a free web app, choose Manual configuration and the matching Python version. Set Virtualenv to `/home/YOUR_USERNAME/.bol-angreji/venv`. In the WSGI configuration file load the stable entry point:

   ```python
   import runpy
   from pathlib import Path
   application = runpy.run_path(str(Path.home() / ".bol-angreji" / "wsgi.py"))["application"]
   ```
4. Turn on Force HTTPS, reload and open the HTTPS domain shown on the Web tab. Leave lesson media served by Flask so it can enforce access checks.
5. In the hosting Bash console issue the invite, substituting the verified homepage origin:

   ```sh
   python3.10 ~/.bol-angreji/manage_beta.py issue --origin https://YOUR_USERNAME.pythonanywhere.com
   ```

   Share the full URL privately, including its fragment. The server stores its digest. The invite permits separate ₹0 accounts; each learner can switch paths from the signed-in navigation.

## Turn off or replace the invite

```sh
python3.10 ~/.bol-angreji/manage_beta.py disable
```

This blocks new registrations, including already-open registration pages. Existing members keep their own progress. Running `issue` again creates a new link and disables the old one.

## Redeploy

Upload the new zip, run `python3.10 ~/bol-angreji-beta.zip`, install changed requirements in the same virtual environment and reload on the Web tab. Data stays in `~/.bol-angreji/data`. Renew the free site's expiry from the Web tab each month. Previous versions stay under `releases/`; monitor the 512 MiB account quota.

## Acceptance checks

`python -m pytest -q` tests the learning flows, legacy payment simulator and release installer. `test_release.py` installs the bundle twice and checks preservation of database records, the invitation digest and the session key. `python tools/check_mobile_practice.py` checks the current question-level UI in phone-sized Chrome with a temporary database. Install `requirements-browser.txt` for that optional check. These are separate from acceptance on the public domain. The deployed WSGI entry point always uses private-beta mode with commerce disabled.

For local development, run `python tools/local_invite.py` from the repository root to create a loopback-only invite against the app's local data directory. Production invitations must be issued using the HTTPS command above and shared privately. Never paste a live invitation into a public issue, screenshot or README.
