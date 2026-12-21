"""Runner for the v2 pilot. Coordinator only. Needs Python 3.11+, Git, Docker and a signed-in Claude Code CLI.

  python3 run.py preflight              verify the lock, calibrate the checks and record the environment
  python3 run.py block T01              run the three arms of the next scenario in schedule order
  python3 run.py block T01 --attempt 2  repeat a block that had an infrastructure fault

Real participants start only with approval.json, which names the audited commit and lock.
The runner measures and stores evidence. It never grades: see grade.py and packets.py.
Three things are kept apart for every run: what the agent did, whether telemetry is complete,
and whether the infrastructure worked. Only an infrastructure fault repeats a block.
"""
import argparse, os, queue, shutil, subprocess, sys, tempfile, threading, time, uuid
from datetime import datetime, timezone
from pathlib import Path

import json

import checks, common, evidence
from common import CONFIG, SERIES, V2, digest, load, require, save, sha

HERE = Path(__file__).resolve().parent
SERVER = 'sandbox'  # 'workspace' is a name the CLI reserves
TOOLS = [f'mcp__{SERVER}__{t}' for t in ('bash', 'read_file', 'write_file', 'edit_file')]
MOCK = bool(os.environ.get('P5_MOCK'))
USAGE = ('input_tokens', 'cache_creation_input_tokens', 'cache_read_input_tokens', 'output_tokens')


def now():
    return datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.%fZ')


def claude():
    path = shutil.which('claude.exe') if sys.platform == 'win32' else shutil.which('claude')
    # A Windows .cmd shim would alter quoted arguments and survive a kill, so only the native program is accepted.
    require(path, 'Native Claude Code CLI not found on PATH')
    return path


def clean_env():
    """The host environment without variables of a surrounding Claude session."""
    keep = {'CLAUDE_CONFIG_DIR', 'CLAUDE_CODE_OAUTH_TOKEN', 'CLAUDE_CODE_GIT_BASH_PATH'}
    env = {k: v for k, v in os.environ.items() if k in keep or not k.startswith(('CLAUDE', 'MCP_', 'CCR_'))}
    return {**env, 'CLAUDE_CODE_DISABLE_AUTO_MEMORY': '1', 'DISABLE_AUTOUPDATER': '1',
            'MCP_CONNECTION_NONBLOCKING': '0'}  # tools must be ready before the first turn


def require_plan():
    """Refuse anything but the signed-in subscription at the default address. Values are never printed."""
    if MOCK:
        require((os.environ.get('ANTHROPIC_BASE_URL') or '').startswith('http://127.0.0.1:'), 'P5_MOCK needs the local scripted model')
        return
    paid = [k for k in ('ANTHROPIC_API_KEY', 'ANTHROPIC_AUTH_TOKEN') if os.environ.get(k)]
    require(not paid, f'{paid} set, so runs could be billed per call. Unset it to use the signed-in plan.')
    require(not os.environ.get('ANTHROPIC_BASE_URL'), 'ANTHROPIC_BASE_URL is set, so runs could go to another provider.')
    p = subprocess.run([claude(), 'auth', 'status', '--json'], capture_output=True, env=clean_env(), timeout=60)
    try:
        status = json.loads(p.stdout)
    except ValueError:
        status = {}
    ok = (status.get('loggedIn') and status.get('subscriptionType') and status.get('apiProvider') == 'firstParty'
          and status.get('authMethod') != 'api_key' and not status.get('apiKeySource'))
    require(ok, f"No subscription sign-in (method: {status.get('authMethod')}). Run: claude auth login")


def approval_problems():
    """Real participants need a written approval of exactly these components."""
    path = V2 / 'approval.json'
    if not path.exists():
        return ['approval.json is missing: the independent audit has not released this pilot']
    a, bad = load(path), []
    if a.get('lock_sha256') != sha((V2 / 'lock.json').read_bytes()):
        bad.append('approval.json names another lock')
    if not a.get('approved_by') or not a.get('evidence'):
        bad.append('approval.json does not say who approved and where')
    commit = str(a.get('audited_commit'))
    if subprocess.run(['git', '-C', str(common.ROOT), 'merge-base', '--is-ancestor', commit, 'HEAD'], capture_output=True).returncode:
        bad.append('the audited commit is not part of this branch')
    return bad


def command(config):
    return [claude(), '-p', '--model', CONFIG['model'], '--effort', CONFIG['effort'], '--system-prompt', CONFIG['system_prompt'],
            '--setting-sources', '', '--strict-mcp-config', '--disable-slash-commands', '--no-chrome', '--no-session-persistence',
            '--permission-mode', 'dontAsk', '--input-format', 'stream-json', '--output-format', 'stream-json',
            '--include-partial-messages', '--verbose', '--tools', '', '--mcp-config', str(config), '--allowedTools', ','.join(TOOLS)]


def converse(args, messages, seconds, raw, stop):
    """One new CLI process in an empty directory. Sends each message after the previous one was answered.

    Returns (events, elapsed seconds, limit). The raw stream is written as it arrives.
    """
    events, arrived = [], queue.Queue()
    with tempfile.TemporaryDirectory(prefix='session-', ignore_cleanup_errors=True) as cwd, open(raw, 'wb') as out, open(str(raw) + '.err', 'wb') as err:
        start = time.monotonic()
        p = subprocess.Popen(args, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=err, cwd=cwd, env=clean_env())

        def pump():
            for line in p.stdout:
                out.write(line)
                arrived.put(line)
            arrived.put(None)
        reader = threading.Thread(target=pump, daemon=True)
        reader.start()

        def send(text):
            try:
                p.stdin.write((json.dumps({'type': 'user', 'message': {'role': 'user', 'content': text}}, ensure_ascii=False) + '\n').encode())
                p.stdin.flush()
            except OSError:
                pass  # the process ended, which its missing result event reports
        waiting, limit = list(messages), None
        send(waiting.pop(0))
        while True:
            if stop.exists():
                limit = stop.read_text()
            elif time.monotonic() - start > seconds:
                limit = 'time'
            if limit:
                p.kill()
                break
            try:
                line = arrived.get(timeout=0.05)
            except queue.Empty:
                continue
            if line is None:
                break
            try:
                event = json.loads(line)
            except ValueError:
                event = {'type': 'unreadable'}
            events.append(event)
            if event.get('type') == 'result':
                if waiting and not event.get('is_error'):
                    send(waiting.pop(0))
                else:
                    p.stdin.close()
        p.wait()
        reader.join(5)
        while not arrived.empty():  # what was printed before a stop still counts as telemetry
            line = arrived.get()
            try:
                events += [json.loads(line)] if line else []
            except ValueError:
                pass
        elapsed = round(time.monotonic() - start, 2)
    return events, elapsed, limit


def turns(events):
    """Sanitized telemetry, one record per model response: counts and token categories, never its text."""
    found, message = {}, 1
    for e in events:
        if e.get('type') == 'result':
            message += 1
        elif e.get('type') == 'stream_event':
            inner = e['event']
            if inner.get('type') == 'message_start':
                m = inner['message']
                current = found.setdefault(m['id'], {'message': message, 'model': m.get('model'), 'usage': {}, 'final': False, 'blocks': {}})
                current['usage'].update({k: v for k, v in (m.get('usage') or {}).items() if k in USAGE and v is not None})
            elif inner.get('type') == 'message_delta' and found:
                current = list(found.values())[-1]
                current['usage'].update({k: v for k, v in (inner.get('usage') or {}).items() if k in USAGE and v is not None})
                current.update(final=True, stop_reason=(inner.get('delta') or {}).get('stop_reason'))
        elif e.get('type') == 'assistant':
            m = e['message']
            current = found.setdefault(m['id'], {'message': message, 'model': m.get('model'), 'usage': {}, 'final': False, 'blocks': {}})
            if not current['usage']:
                current['usage'] = {k: v for k, v in (m.get('usage') or {}).items() if k in USAGE and v is not None}
            for block in m.get('content') or []:
                current['blocks'][block['type']] = current['blocks'].get(block['type'], 0) + 1
    return [{'turn': i, 'id': 'm-' + sha(key)[:12], **value} for i, (key, value) in enumerate(found.items(), 1)]


def tokens(events, per_turn):
    """Provider-reported totals and the problems found in them. Missing data stays missing."""
    results = [e for e in events if e.get('type') == 'result' and e.get('usage')]
    by_turn = {k: sum(t['usage'].get(k, 0) for t in per_turn) for k in USAGE} if per_turn else None
    problems = []
    if results:
        total, source = {k: sum(r['usage'].get(k) or 0 for r in results) for k in USAGE}, 'result events'
        if by_turn != total:
            problems.append(f'turns add up to {by_turn}, result events to {total}')
    elif by_turn:
        total, source = by_turn, 'sum of turns, because the run was stopped before a result event'
        problems.append('no result event')
    else:
        return {'source': 'unavailable'}, ['no usage reported']
    if any(not t['final'] for t in per_turn):
        problems.append('a response has no final usage')
    return {'source': source, 'total_input': total['input_tokens'] + total['cache_creation_input_tokens'] + total['cache_read_input_tokens'],
            'output': total['output_tokens'], 'categories': total}, problems


def session(events):
    """What the CLI reported about itself, and anything beyond the four tools and the pinned model."""
    found = [e for e in events if e.get('type') == 'system' and e.get('subtype') == 'init']
    if not found:
        return None, ['no init event']
    keys = ('model', 'tools', 'mcp_servers', 'slash_commands', 'skills', 'agents', 'plugins', 'claude_code_version', 'permissionMode', 'memory_paths')
    seen, bad = {k: found[0].get(k) for k in keys}, []
    for init in found:
        if sorted(init.get('tools') or []) != sorted(TOOLS):
            bad.append('unexpected tools')
        if [(s.get('name'), s.get('status')) for s in init.get('mcp_servers') or []] != [(SERVER, 'connected')]:
            bad.append('unexpected or disconnected tool server')
        if init.get('model') != CONFIG['model']:
            bad.append('unexpected model')
        outside = [x for x in init.get('plugins') or [] if not str(x.get('source')).endswith('@builtin')]
        if init.get('skills') or outside or init.get('memory_paths'):
            bad.append('unexpected skills, plugins or memory')
    return {**seen, 'sha256': digest(seen)}, sorted(set(bad))


def expected_sandbox(arm):
    return {'network': False, 'interfaces': ['lo'], 'root': False, 'system_writable': False, 'reference_present': arm != 'A',
            'reference_writable': False, 'docker_socket': False}


def execute(row, folder, seconds):
    """Prepare, run and measure one participant. Nothing here judges the work."""
    name, arm, messages = row['scenario'], row['arm'], common.prompts(row['scenario'], row['arm'])
    work, before, reference = folder / 'workspace', checks.fixture(name), common.library(arm)
    work.mkdir(parents=True)
    checks.write(before, work)
    for path, data in reference.items():
        target = work / 'library' / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
    if reference:
        for p in [work / 'library', *(work / 'library').rglob('*')]:
            p.chmod(0o755 if p.is_dir() else 0o644)
    container = 'p5-' + uuid.uuid4().hex[:12]
    save(folder / 'mcp.json', {'mcpServers': {SERVER: {'type': 'stdio', 'command': sys.executable, 'args': [
        str(HERE / 'server.py'), str(folder), CONFIG['image'], container, str(CONFIG['tool_limit']), str(seconds)]}}})
    started = now()
    try:
        events, elapsed, limit = converse(command(folder / 'mcp.json'), messages, seconds, folder / 'events.jsonl', folder / 'limit')
    finally:
        subprocess.run(['docker', 'rm', '-f', container], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    ended = now()
    results = [e for e in events if e.get('type') == 'result']
    about, faults = session(events)
    if (folder / 'infrastructure-error').exists():
        faults.append('tool server failure')
    retries = sum(1 for e in events if e.get('type') == 'system' and e.get('subtype') == 'api_retry')
    if limit == 'time' and retries:
        faults.append('time limit reached during provider errors')  # an outage is not a slow participant
    if not limit and (len(results) != len(messages) or any(r.get('is_error') for r in results)):
        faults.append('session error: ' + str((results or [{}])[-1].get('result'))[:200])
    left = {n: d for n, d in read_library(work).items()}
    if left != reference:
        faults.append('reference folder changed although it is mounted read-only')
    sandbox = load(folder / 'sandbox.json') if (folder / 'sandbox.json').exists() else None
    calls = common.lines(folder / 'tools.jsonl')
    if sandbox:
        wrong = {k: sandbox['probe'].get(k) for k, v in expected_sandbox(arm).items() if sandbox['probe'].get(k) != v}
        faults += [f'sandbox differs from the declared one: {wrong}'] if wrong else []
    per_turn = turns(events)
    usage, gaps = tokens(events, per_turn)
    if not sandbox:
        gaps.append('no tool call, so the sandbox was not started and not probed')
    if any(c.get('failed_steps', []) is None for c in calls):
        gaps.append('status of intermediate commands is unreadable in at least one call')
    if any(c.get('raw_capped') for c in calls):
        gaps.append('raw output above the storage limit in at least one call')
    asked = sum(t['blocks'].get('tool_use', 0) for t in per_turn)
    if asked != len(calls):
        gaps.append(f'{asked} tool requests in the stream, {len(calls)} in the server log')
    save(folder / 'measurement.json', {
        'run_id': row['run_id'],
        'session_id': 'p-' + sha((results or [about or {}])[-1].get('session_id') or container)[:16],
        'started_utc': started, 'ended_utc': ended, 'seconds': elapsed,
        'agent': {'outcome': f'{limit}_limit' if limit else 'finished', 'messages_answered': len(results), 'messages': len(messages)},
        'telemetry': {'complete': not gaps, 'gaps': gaps},
        'infrastructure': {'ok': not faults, 'faults': faults},
        'session': about, 'tokens': usage,
        'cost': {'cli_estimate_usd': results[-1].get('total_cost_usd') if results else None, 'charged_usd': None,
                 'note': 'The CLI estimate applies list prices. On a subscription no amount per run is charged or shown.'},
        'provider_retries': retries,
        'tool_calls': sum(1 for c in calls if 'blocked' not in c), 'nonzero_exits': sum(1 for c in calls if c.get('exit')),
        'shortened_outputs': sum(1 for c in calls if c.get('truncated')), 'turns': len(per_turn),
        'raw_events_sha256': sha((folder / 'events.jsonl').read_bytes())})
    save(folder / 'files.json', {'before': common.pack(before), 'after': common.pack(checks.tree(work))})
    save(folder / 'answers.json', [r.get('result') or '' for r in results])
    save(folder / 'messages.json', messages)
    (folder / 'turns.jsonl').write_bytes(''.join(json.dumps(t, ensure_ascii=False) + '\n' for t in per_turn).encode())
    return load(folder / 'measurement.json')


def read_library(work):
    root = work / 'library'
    return {p.relative_to(root).as_posix(): p.read_bytes() for p in sorted(root.rglob('*')) if p.is_file()} if root.is_dir() else {}


PUBLISHED = ('messages.json', 'answers.json', 'files.json', 'measurement.json', 'sandbox.json', 'tools.jsonl', 'turns.jsonl')


def publish(row, folder, target, attempt):
    """Copy evidence into the series without host paths, and hash every file."""
    replaced, stored = 0, {}
    for name in PUBLISHED:
        if not (folder / name).exists():
            continue
        text = (folder / name).read_bytes().decode('utf8')
        for private in {str(folder.parents[1]), str(Path.home())} - {'/', '/root'}:
            for form in {private, json.dumps(private)[1:-1], json.dumps(json.dumps(private)[1:-1])[1:-1]}:
                replaced += text.count(form)
                text = text.replace(form, '<host>')
        save(target / name, text)
        stored[name] = sha(text)
    files = load(target / 'files.json')
    change = evidence.diff(common.unpack(files['before']), common.unpack(files['after']))
    save(target / 'changes.diff', change)
    stored['changes.diff'] = sha(change)
    frozen = load(V2 / 'lock.json')
    save(target / 'manifest.json', {
        **row, 'order': int(row['order']), 'attempt': attempt, 'mock': MOCK, 'lock_sha256': sha((V2 / 'lock.json').read_bytes()),
        'library_commit': frozen['library_commit'], 'library': frozen['library'][row['arm']], **frozen['runs'][row['run_id']],
        'system_prompt_sha256': frozen['system_prompt_sha256'], 'tools_sha256': frozen['tools_sha256'],
        'host_paths_replaced': replaced, 'files_sha256': stored})


def done():
    return {p.name for p in (SERIES / 'runs').glob('*') if (p / 'manifest.json').exists()}


def block(name, attempt, state, seconds):
    require((SERIES / 'environment.json').exists(), 'Run preflight first')
    environment = load(SERIES / 'environment.json')
    require(environment['mock'] == MOCK, 'This series was prepared for the other mode')
    require(environment['cli'] == version(), 'The CLI version changed since preflight. Stop and record a deviation.')
    schedule = common.read_table(V2 / 'schedule.csv')
    rows = [r for r in schedule if r['scenario'] == name]
    require(rows, 'Unknown scenario ' + name)
    finished = done()
    following = next((r['scenario'] for r in schedule if r['run_id'] not in finished), None)
    require(following == name, f'Follow the schedule. The next block is {following}')
    root = state / f'{name}-attempt{attempt}'
    earlier = SERIES / 'attempts' / f'{name}-attempt{attempt - 1}'
    require(attempt == 1 or earlier.exists(), 'An attempt can only follow a recorded fault')
    require(not root.exists(), 'This attempt exists. Use the next --attempt number')
    root.mkdir(parents=True)
    faults = {}
    for row in rows:
        print('running', row['run_id'], flush=True)
        measure = execute(row, root / row['run_id'], seconds)
        if not measure['infrastructure']['ok']:
            faults[row['run_id']] = measure['infrastructure']['faults']
            break
    for row in rows:
        if (root / row['run_id'] / 'measurement.json').exists():
            target = SERIES / 'attempts' / root.name / row['run_id'] if faults else SERIES / 'runs' / row['run_id']
            publish(row, root / row['run_id'], target, attempt)
    if faults:
        save(SERIES / 'attempts' / root.name / 'reason.json', faults)
        raise SystemExit(f'Infrastructure fault, the whole block must be repeated: {faults}')
    print('Block complete. Commit the series folder before the next block.')


def version():
    return subprocess.run([claude(), '--version'], capture_output=True, text=True, check=True, env=clean_env()).stdout.strip()


def preflight():
    require(not (SERIES / 'environment.json').exists(), 'Preflight is already recorded for this series')
    if subprocess.run(['docker', 'image', 'inspect', CONFIG['image']], capture_output=True).returncode:
        subprocess.run(['docker', 'pull', '-q', CONFIG['image']], check=True, stdout=subprocess.DEVNULL)
    report = checks.calibrate(CONFIG['image'])
    wrong = [r for r in report if not r['as_expected']]
    require(not wrong, f'Calibration failed: {wrong}')
    save(SERIES / 'calibration.json', report)
    save(SERIES / 'environment.json', {'cli': version(), 'platform': sys.platform, 'python': sys.version.split()[0], 'mock': MOCK,
                                       'recorded_utc': now(), 'lock_sha256': sha((V2 / 'lock.json').read_bytes())})
    print(f'Preflight complete: {len(report)} calibration deliveries as expected')


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--state', type=Path, default=Path.home() / 'docs-phase5-v2-state', help='raw data, outside the repository')
    p.add_argument('--mock-seconds', type=int, help='shorter time limit, only with the scripted model')
    sub = p.add_subparsers(dest='action', required=True)
    sub.add_parser('preflight')
    b = sub.add_parser('block')
    b.add_argument('scenario')
    b.add_argument('--attempt', type=int, default=1)
    a = p.parse_args()
    require(MOCK or not a.mock_seconds, '--mock-seconds needs the scripted model')
    bad = common.lock_problems() + ([] if MOCK else approval_problems())
    require(not bad, 'Not allowed to start:\n- ' + '\n- '.join(bad))
    require_plan()
    state = a.state.resolve()
    require(not state.is_relative_to(common.ROOT), 'Keep raw state outside the repository')
    preflight() if a.action == 'preflight' else block(a.scenario, a.attempt, state, a.mock_seconds or CONFIG['seconds_limit'])
