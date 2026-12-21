"""End-to-end harness test with the scripted model, in a throwaway clone. Produces no experimental data.

  python3 selftest.py        run from a checkout with the harness committed
"""
import os, socket, subprocess, sys, tempfile, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]


def main():
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        base = Path(tmp).resolve()
        clone, state = base / 'clone', base / 'state'
        subprocess.run(['git', '-c', 'core.autocrlf=false', 'clone', '-q', str(ROOT), str(clone)], check=True)
        harness = clone / HERE.relative_to(ROOT)
        with socket.socket() as s:
            s.bind(('127.0.0.1', 0))
            port = s.getsockname()[1]
        model = subprocess.Popen([sys.executable, str(harness / 'mock_model.py'), str(port), str(base / 'capture'), 'good'])
        env = {**os.environ, 'ANTHROPIC_BASE_URL': f'http://127.0.0.1:{port}', 'ANTHROPIC_API_KEY': 'mock', 'P5_MOCK': '1',
               'NO_PROXY': '127.0.0.1', 'no_proxy': '127.0.0.1', 'PYTHONUTF8': '1'}
        try:
            time.sleep(1)
            for step in (['preflight'], ['trio', 'S02-R1'], ['trio', 'S08-R1'], ['trio', 'S09-R1']):
                subprocess.run([sys.executable, str(harness / 'run.py'), '--state', str(state), *step], env=env, check=True)
        finally:
            model.kill()
            model.wait()
        captured = '\n'.join(p.read_text(encoding='utf8') for p in (base / 'capture').glob('*.json')).lower()
        leaks = [w for w in ('p3dro', 'phase-5', 'cases.md', 'docs-phase5', str(ROOT).lower(), str(ROOT).lower().replace('\\', '\\\\'))
                 if w in captured]
        if leaks:
            raise SystemExit(f'Project details reached the model: {leaks}')
    print('SELFTEST OK: nine scripted runs graded, no project details in any request')


if __name__ == '__main__':
    main()
