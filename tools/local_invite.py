"""Issue an invite for a local development database, never for the hosted site."""
import os
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from deploy.manage_beta import manage


def local_invite(data_dir, port=5050):
    if not 1 <= int(port) <= 65535:
        raise ValueError('PORT must be between 1 and 65535')
    # HTTP is appropriate only for this hard-coded loopback destination.
    # The production invite manager continues to require HTTPS.
    secure_url = manage(Path(data_dir), 'issue', f'https://127.0.0.1:{int(port)}')
    return secure_url.replace('https://127.0.0.1:', 'http://127.0.0.1:', 1)


if __name__ == '__main__':
    directory = Path(os.environ.get('BOL_DATA_DIR', ROOT / 'instance'))
    print(local_invite(directory, os.environ.get('PORT', '5050')))
