"""Participant tool server (MCP over stdio). Coordinator only.

These four tools are the only ones a participant receives. They act inside one
container per run: no network, no host files, an unprivileged user, a read-only
system and a read-only library. Limits and logging are enforced here, outside
the participant. The first call claims the run directory exclusively.
"""
import json, os, subprocess, sys, time
from pathlib import Path

MAX_OUTPUT = 30000

FILE_HELPER = r'''
import json, sys
from pathlib import Path
a = json.loads(sys.stdin.read())
p = Path('/work') / a['path']
try:
    if a['op'] == 'read':
        lines = p.read_bytes().decode().splitlines(keepends=True)
        start = max(int(a.get('offset') or 1), 1)
        sys.stdout.write(''.join(lines[start-1:start-1+int(a.get('limit') or 2000)]))
    elif a['op'] == 'write':
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(a['content'].encode()); print('Wrote', a['path'])
    else:
        s = p.read_bytes().decode()
        n = s.count(a['old'])
        if not a['old'] or n != 1: sys.exit(f'old must occur exactly once, found {n}')
        p.write_bytes(s.replace(a['old'], a['new']).encode()); print('Edited', a['path'])
except (OSError, UnicodeError) as e:
    sys.exit(f'{type(e).__name__}: {e}')
'''


def schema(required, **props):
    return {'type': 'object', 'required': required, 'additionalProperties': False,
            'properties': {k: {'type': t, 'description': d} for k, (t, d) in props.items()}}


PATH = ('string', 'Path relative to the working directory')
TOOLS = [
    {'name': 'bash', 'description': 'Run a bash command in the working directory. No network. 60 second limit per command.',
     'inputSchema': schema(['command'], command=('string', 'Command to run'))},
    {'name': 'read_file', 'description': 'Read a text file, optionally from a first line and for a number of lines.',
     'inputSchema': schema(['path'], path=PATH, offset=('integer', 'First line, from 1'), limit=('integer', 'Number of lines'))},
    {'name': 'write_file', 'description': 'Create or overwrite a text file.',
     'inputSchema': schema(['path', 'content'], path=PATH, content=('string', 'Full content'))},
    {'name': 'edit_file', 'description': 'Replace text that occurs exactly once in a file.',
     'inputSchema': schema(['path', 'old', 'new'], path=PATH, old=('string', 'Exact text'), new=('string', 'Replacement'))},
]


def container_args(workspace, name):
    """Arguments shared by participant runs and grading. Nothing else is mounted."""
    uid = os.getuid() if hasattr(os, 'getuid') and os.getuid() else 65534
    args = ['docker', 'run', '--rm', '--name', name, '--hostname', 'participant', '--network', 'none', '--read-only',
            '--tmpfs', '/tmp:size=128m,mode=1777', '--user', f'{uid}:{uid}', '--cap-drop', 'ALL',
            '--security-opt', 'no-new-privileges', '--pids-limit', '128', '--memory', '1g', '--cpus', '2',
            '-e', 'HOME=/tmp', '-e', 'LANG=C.UTF-8', '-e', 'PYTHONDONTWRITEBYTECODE=1', '-w', '/work',
            '-v', f'{workspace}:/work']
    if (workspace / 'library').is_dir():
        args += ['-v', f'{workspace / "library"}:/work/library:ro']
    return args


class Run:
    calls = 0
    start = None

    def begin(self):
        os.close(os.open(RUN / 'claimed', os.O_CREAT | os.O_EXCL | os.O_WRONLY))
        subprocess.run([*container_args(RUN / 'workspace', CONTAINER), '-d', IMAGE, 'sleep', str(MAX_SECONDS + 300)],
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        self.start = time.time()

    def log(self, **record):
        with open(RUN / 'tools.jsonl', 'a', encoding='utf8') as f:
            f.write(json.dumps(record, ensure_ascii=False) + '\n')

    def call(self, name, args):
        if self.start is None:
            self.begin()
        self.calls += 1
        now = time.time()
        limit = 'tool' if self.calls > MAX_CALLS else 'time' if now - self.start > MAX_SECONDS else None
        if limit:
            self.log(n=self.calls, tool=name, args=args, blocked=limit)
            (RUN / 'limit').write_text(limit)  # the runner stops the participant on this file
            return f'The {limit} limit of this run was reached.', True
        if name == 'bash':
            command, stdin = ['timeout', '-k', '2', '60', 'bash', '-s'], args['command']
        elif name in ('read_file', 'write_file', 'edit_file'):
            command = ['python3', '-I', '-c', FILE_HELPER]
            stdin = json.dumps({**args, 'op': name.split('_')[0]})
        else:
            return 'Unknown tool', True
        p = subprocess.run(['docker', 'exec', '-i', CONTAINER, *command], input=stdin.encode(),
                           stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        out = p.stdout.decode('utf8', 'replace')
        self.log(n=self.calls, tool=name, args=args, exit=p.returncode, seconds=round(time.time() - now, 3), output=out)
        if len(out) > MAX_OUTPUT:
            out = out[:MAX_OUTPUT] + '\n[output truncated]'
        if name == 'bash' and p.returncode:
            out += f'\n[exit code {p.returncode}]'
        return out or '[no output]', name != 'bash' and p.returncode != 0


def main():
    run = Run()
    for raw in sys.stdin.buffer:
        m = json.loads(raw)
        if 'id' not in m:
            continue
        method, params = m.get('method'), m.get('params') or {}
        reply = {'jsonrpc': '2.0', 'id': m['id']}
        if method == 'initialize':
            reply['result'] = {'protocolVersion': params.get('protocolVersion', '2025-06-18'),
                               'capabilities': {'tools': {}}, 'serverInfo': {'name': 'sandbox', 'version': '1'}}
        elif method == 'tools/list':
            reply['result'] = {'tools': TOOLS}
        elif method == 'ping':
            reply['result'] = {}
        elif method == 'tools/call':
            try:
                text, bad = run.call(params['name'], params.get('arguments') or {})
            except Exception as e:  # an infrastructure fault, never the participant's failure
                (RUN / 'infrastructure-error').write_text(f'{type(e).__name__}: {e}')
                text, bad = 'The workspace is unavailable.', True
            reply['result'] = {'content': [{'type': 'text', 'text': text}], 'isError': bad}
        else:
            reply['error'] = {'code': -32601, 'message': 'Method not found'}
        sys.stdout.buffer.write((json.dumps(reply, ensure_ascii=False) + '\n').encode())
        sys.stdout.buffer.flush()


if __name__ == '__main__':
    RUN, IMAGE, CONTAINER = Path(sys.argv[1]), sys.argv[2], sys.argv[3]
    MAX_CALLS, MAX_SECONDS = int(sys.argv[4]), int(sys.argv[5])
    main()
