"""Participant tool server, v2 (MCP over stdio). Coordinator only.

The participant gets four tools that act inside one container per run: no network, no host
files, an unprivileged user, a read-only system and a read-only reference folder.

What v2 records for every call, in tools.jsonl:
- raw: the complete output (capped only at RAW_LIMIT, and then marked)
- delivered: exactly what the participant received, with `truncated` giving the amounts
- failed_steps: commands inside a compound call that returned a nonzero status, even when the
  call as a whole returned zero. A nonzero status can be intended, for example `grep || echo`.
"""
import hashlib, json, os, subprocess, sys, time
from pathlib import Path

OUTPUT_LIMIT = 30000
RAW_LIMIT = 5_000_000
COMMAND_SECONDS = 60

# The status channel is file descriptor 9. bash restores $? and PIPESTATUS after a DEBUG trap,
# so commands behave as they would without it.
PREAMBLE = ('set -T; trap \'__s="${PIPESTATUS[*]}"; [[ "$__s" == *[1-9]* ]] && '
            'printf "%s\\t%s\\t%s\\0" "$__s" "${__l:-0}" "${__c:-}" >&9; __c=$BASH_COMMAND; __l=$LINENO\' DEBUG\n')
WRAPPER = 's=$(cat); { timeout -k 2 "$1" bash -c "$s" </dev/null; } 9>&2 2>&1'  # stdin avoids host argument limits

FILE_HELPER = r'''
import json, sys
from pathlib import Path
a = json.loads(sys.stdin.buffer.read())
p = Path('/work') / a['path']
try:
    if a['op'] == 'read':
        lines = p.read_bytes().decode().split('\n')
        lines = [x + '\n' for x in lines[:-1]] + ([lines[-1]] if lines[-1] else [])
        start = max(int(a.get('offset') or 1), 1)
        sys.stdout.buffer.write(''.join(lines[start-1:start-1+int(a.get('limit') or 2000)]).encode())
    elif a['op'] == 'write':
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(a['content'].encode()); print('Wrote', a['path'])
    else:
        s = p.read_bytes().decode()
        n = s.count(a['old']) if a['old'] else 0
        if n != 1: sys.exit(f'old must occur exactly once, found {n}')
        p.write_bytes(s.replace(a['old'], a['new']).encode()); print('Edited', a['path'])
except (OSError, UnicodeError) as e:
    sys.exit(f'{type(e).__name__}: {e.strerror if isinstance(e, OSError) else e}')
'''

PROBE = r'''
import json, os, socket
from pathlib import Path
def works(f):
    try: f(); return True
    except OSError: return False
ref = Path('/work/library')
print(json.dumps({
    'network': works(lambda: socket.create_connection(('1.1.1.1', 443), 2)),
    'interfaces': sorted(x.split(':')[0].strip() for x in Path('/proc/net/dev').read_text().splitlines()[2:]),
    'root': os.getuid() == 0,
    'system_writable': works(lambda: Path('/etc/p5').write_text('x')),
    'reference_present': ref.is_dir(),
    'reference_writable': ref.is_dir() and works(lambda: (ref / '.p5').write_text('x')),
    'work_entries': sorted(p.name for p in Path('/work').iterdir()),
    'docker_socket': Path('/var/run/docker.sock').exists()}))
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
    """Arguments shared by participant runs and checks. Nothing else of the host is mounted."""
    uid = os.getuid() if hasattr(os, 'getuid') and os.getuid() else 65534
    args = ['docker', 'run', '--rm', '--name', name, '--hostname', 'participant', '--network', 'none', '--read-only',
            '--tmpfs', '/tmp:size=128m,mode=1777', '--user', f'{uid}:{uid}', '--cap-drop', 'ALL',
            '--security-opt', 'no-new-privileges', '--pids-limit', '256', '--memory', '1g', '--cpus', '2',
            '-e', 'HOME=/tmp', '-e', 'LANG=C.UTF-8', '-e', 'PYTHONDONTWRITEBYTECODE=1', '-w', '/work',
            '-v', f'{workspace}:/work']
    if (Path(workspace) / 'library').is_dir():
        args += ['-v', f'{Path(workspace) / "library"}:/work/library:ro']
    return args


def failed_steps(channel):
    """Decode the status channel. Unreadable data is reported as unknown, never as an agent error."""
    steps, own = [], PREAMBLE.count('\n')
    for item in channel.split(b'\0')[:-1]:
        parts = item.decode('utf8', 'replace').split('\t', 2)
        if len(parts) != 3 or not parts[1].isdigit():
            return None
        steps.append({'status': [int(x) for x in parts[0].split()], 'line': int(parts[1]) - own, 'command': parts[2][:2000]})
    return steps


def deliver(raw, limit=OUTPUT_LIMIT):
    """The text for the participant, and what was cut from it."""
    if len(raw) <= limit:
        return raw, None
    return (raw[:limit] + f'\n[output truncated: {len(raw) - limit} of {len(raw)} characters not shown]',
            {'shown': limit, 'total': len(raw)})


class Run:
    def __init__(self, folder, image, container, max_calls, max_seconds):
        self.folder, self.image, self.container = Path(folder), image, container
        self.max_calls, self.max_seconds = max_calls, max_seconds
        self.calls, self.start = 0, None

    def begin(self):
        os.close(os.open(self.folder / 'claimed', os.O_CREAT | os.O_EXCL | os.O_WRONLY))
        subprocess.run([*container_args(self.folder / 'workspace', self.container), '-d', self.image, 'sleep', str(self.max_seconds + 600)],
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        self.start = time.time()
        probe = subprocess.run(['docker', 'exec', self.container, 'python3', '-I', '-c', PROBE], capture_output=True, check=True)
        info = json.loads(subprocess.run(['docker', 'inspect', self.container], capture_output=True, check=True).stdout)[0]
        host = info['HostConfig']
        record = {'probe': json.loads(probe.stdout), 'container': {
            'image': info['Config']['Image'], 'network_mode': host['NetworkMode'], 'read_only_system': host['ReadonlyRootfs'],
            'cap_drop': host['CapDrop'], 'security_opt': host['SecurityOpt'], 'user': info['Config']['User'],
            'mounts': sorted([m['Destination'], 'rw' if m['RW'] else 'ro'] for m in info['Mounts'])}}
        (self.folder / 'sandbox.json').write_bytes((json.dumps(record, indent=2) + '\n').encode())

    def log(self, record):
        with open(self.folder / 'tools.jsonl', 'ab') as f:
            f.write((json.dumps(record, ensure_ascii=False) + '\n').encode())

    def call(self, name, args):
        if self.start is None:
            self.begin()
        self.calls += 1
        began = time.time()
        limit = 'tool' if self.calls > self.max_calls else 'time' if began - self.start > self.max_seconds else None
        if limit:
            self.log({'n': self.calls, 'tool': name, 'args': args, 'blocked': limit})
            (self.folder / 'limit').write_text(limit)  # the runner stops the participant on this file
            return f'The {limit} limit of this run was reached.', True
        record = {'n': self.calls, 'tool': name, 'args': args}
        if name == 'bash':
            p = subprocess.run(['docker', 'exec', '-i', self.container, 'bash', '-c', WRAPPER, 'p5', str(COMMAND_SECONDS)],
                               input=(PREAMBLE + args['command']).encode(), capture_output=True)
            data, record['failed_steps'] = p.stdout, failed_steps(p.stderr)
        else:
            p = subprocess.run(['docker', 'exec', '-i', self.container, 'python3', '-I', '-c', FILE_HELPER],
                               input=json.dumps({**args, 'op': name.split('_')[0]}).encode(), stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
            data = p.stdout
        raw = data[:RAW_LIMIT].decode('utf8', 'replace')
        text, cut = deliver(raw)
        if name == 'bash' and p.returncode:
            text += f'\n[exit code {p.returncode}]' + (' [time limit of the command]' if p.returncode in (124, 137) else '')
        text = text or '[no output]'
        record.update(exit=p.returncode, at=round(began - self.start, 3), seconds=round(time.time() - began, 3), raw=raw,
                      raw_bytes=len(data), raw_capped=len(data) > RAW_LIMIT, raw_sha256=hashlib.sha256(data).hexdigest(),
                      delivered=text, truncated=cut)
        self.log(record)
        return text, name != 'bash' and p.returncode != 0


def main():
    run = Run(*sys.argv[1:4], int(sys.argv[4]), int(sys.argv[5]))
    known = {t['name'] for t in TOOLS}
    for line in sys.stdin.buffer:
        m = json.loads(line)
        if 'id' not in m:
            continue
        method, params = m.get('method'), m.get('params') or {}
        reply = {'jsonrpc': '2.0', 'id': m['id']}
        if method == 'initialize':
            reply['result'] = {'protocolVersion': params.get('protocolVersion', '2025-06-18'),
                               'capabilities': {'tools': {}}, 'serverInfo': {'name': 'sandbox', 'version': '2'}}
        elif method == 'tools/list':
            reply['result'] = {'tools': TOOLS}
        elif method == 'ping':
            reply['result'] = {}
        elif method == 'tools/call' and params.get('name') in known:
            try:
                text, bad = run.call(params['name'], params.get('arguments') or {})
            except Exception as e:  # an infrastructure fault, never the participant's failure
                (run.folder / 'infrastructure-error').write_text(f'{type(e).__name__}: {e}', encoding='utf8')
                text, bad = 'The workspace is unavailable.', True
            reply['result'] = {'content': [{'type': 'text', 'text': text}], 'isError': bad}
        else:
            reply['error'] = {'code': -32601, 'message': 'Not found'}
        sys.stdout.buffer.write((json.dumps(reply, ensure_ascii=False) + '\n').encode())
        sys.stdout.buffer.flush()


if __name__ == '__main__':
    main()
