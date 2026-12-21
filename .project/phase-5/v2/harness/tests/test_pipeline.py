"""The whole pipeline with the scripted model, in throwaway copies. Needs Docker and the CLI, calls no real model.

One copy runs calibration blocks and pilot blocks to the end. The audit must accept it, and must reject
every single tampering below.
"""
import json, os, queue, re, shutil, socket, subprocess, sys, tempfile, time, unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import base
import checks, common

BLOCKS = 4  # C01, C02 and the first pilot blocks. P5_ALL=1 runs all fourteen.


class Copy:
    """A clone with the current v2 folder and a scripted model of its own."""

    def __init__(self, folder, mode):
        self.root = Path(folder) / 'docs'
        subprocess.run(['git', '-c', 'core.autocrlf=false', 'clone', '-q', '--no-hardlinks', str(common.ROOT), str(self.root)], check=True)
        self.v2 = self.root / common.V2.relative_to(common.ROOT)
        shutil.rmtree(self.v2, ignore_errors=True)
        shutil.copytree(common.V2, self.v2, ignore=shutil.ignore_patterns('__pycache__'))
        self.series, self.capture, self.state = self.v2 / 'results' / common.CONFIG['series'], Path(folder) / 'capture', Path(folder) / 'state'
        with socket.socket() as s:
            s.bind(('127.0.0.1', 0))
            port = s.getsockname()[1]
        self.model = subprocess.Popen([sys.executable, '-B', str(self.v2 / 'harness' / 'mock_model.py'), str(port), str(self.capture), mode])
        self.env = {**os.environ, 'ANTHROPIC_BASE_URL': f'http://127.0.0.1:{port}', 'ANTHROPIC_API_KEY': 'mock', 'P5_MOCK': '1',
                    'NO_PROXY': '127.0.0.1', 'no_proxy': '127.0.0.1', 'PYTHONUTF8': '1', 'PYTHONDONTWRITEBYTECODE': '1'}
        time.sleep(1)

    def tool(self, script, *args, env=None):
        p = subprocess.run([sys.executable, str(self.v2 / 'harness' / script), *map(str, args)], env={**self.env, **(env or {})}, capture_output=True, text=True)
        return p.returncode, p.stdout + p.stderr

    def run(self, *args, **k):
        return self.tool('run.py', '--state', self.state, *args, **k)

    def prepared(self):
        """Preflight without repeating the calibration, which has its own test."""
        frozen = common.sha((self.v2 / 'lock.json').read_bytes())
        version = subprocess.run(['claude', '--version'], capture_output=True, text=True).stdout.strip()
        common.save(self.series / 'environment.json', {'cli': version, 'platform': 'test', 'python': '', 'mock': True, 'recorded_utc': '', 'lock_sha256': frozen})

    def close(self):
        self.model.kill()
        self.model.wait()


class Whole(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temporary = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        cls.copy = Copy(cls.temporary.name, 'good')
        code, out = cls.copy.run('preflight')
        assert code == 0, out
        cls.order = list(dict.fromkeys(r['scenario'] for r in common.schedule()))[:None if os.environ.get('P5_ALL') else BLOCKS]
        for name in cls.order:
            code, out = cls.copy.run('block', name)
            assert code == 0, out
        code, out = cls.copy.tool('grade.py')
        assert code == 0, out

    @classmethod
    def tearDownClass(cls):
        cls.copy.close()
        cls.temporary.cleanup()

    def test_scripted_solutions_are_approved(self):
        grades = [json.loads(p.read_text()) for p in (self.copy.series / 'grades').glob('*.json')]
        self.assertEqual(len(grades), 3 * len(self.order))
        self.assertTrue(all(g['verdict']['approved'] for g in grades), [g['run_id'] for g in grades if not g['verdict']['approved']])

    def test_audit_accepts(self):
        code, out = self.copy.tool('audit.py', '--docker')
        self.assertEqual(code, 0, out)

    def test_audit_can_require_everything(self):
        code, out = self.copy.tool('audit.py', '--complete')
        self.assertEqual(code, 0 if os.environ.get('P5_ALL') else 1, out)

    def test_context_of_each_group(self):
        """What the CLI really sends: the declared prompts and tools, and nothing of this project."""
        bodies = [json.loads(p.read_text(encoding='utf8'))['body'] for p in sorted(self.copy.capture.glob('*.json'))]
        bodies = [b for b in bodies if b.get('messages') and b.get('tools')]
        groups, added = {'A': 0, 'B': 0, 'C': 0}, {a: set() for a in 'ABC'}
        for b in bodies:
            whole = json.dumps(b, ensure_ascii=False)
            first = json.dumps(b['messages'][0], ensure_ascii=False)
            arm = 'C' if 'library/AGENTS.md' in first else 'B' if 'library/core' in first else 'A'
            groups[arm] += 1
            if arm == 'A':
                self.assertNotRegex(whole, r'library|bibliotec|núcleo')
            for word in ('P3dro', 'phase-5', 'phase5', 'pilot', 'baseline', str(self.copy.root)):
                self.assertNotIn(word.lower(), whole.lower().replace('claude-opus', ''), f'{word} reached group {arm}')
            self.assertNotRegex(whole, r'[\w.+-]+@[\w-]+\.\w+')  # no mail address
            added[arm].add(re.sub(r'session-\w+', 'session', json.dumps([m['content'] for m in b['messages'] if m['role'] == 'system'])))
            self.assertIn(common.CONFIG['system_prompt'], [s['text'] for s in b['system']])
            self.assertLessEqual({t['name'] for t in b['tools']} - {'DeferredToolPlaceholder'}, {f'mcp__sandbox__{t}' for t in ('bash', 'read_file', 'write_file', 'edit_file')})
        self.assertTrue(all(groups.values()), groups)
        self.assertTrue(added['A'] == added['B'] == added['C'], 'the CLI adds different text to the groups')

    def test_later_message_arrives_in_the_same_session(self):
        folder = self.copy.series / 'runs' / 'C02-A'
        self.assertEqual(len(json.loads((folder / 'answers.json').read_text())), 2)
        self.assertEqual({t['message'] for t in common.lines(folder / 'turns.jsonl')}, {1, 2})

    def test_runs_out_of_order_or_repeated_are_refused(self):
        self.assertIn('Follow the schedule', self.copy.run('block', 'C01')[1])

    def test_real_participants_are_refused_without_the_audit(self):
        code, out = self.copy.run('block', 'T01', env={'P5_MOCK': '', 'ANTHROPIC_BASE_URL': '', 'ANTHROPIC_API_KEY': ''})
        self.assertEqual(code, 1)
        self.assertIn('approval.json is missing', out)

    def test_audit_rejects_tampering(self):
        s, v2, first = self.copy.series, self.copy.v2, self.order[2]
        packet = next((v2 / 'regrade-pilot-1' / 'packets').glob('*.json'))
        pilot = v2.parent / 'results' / 'pilot-1'

        def text(old, new):
            def change(data):
                self.assertIn(old.encode(), data)
                return data.replace(old.encode(), new.encode(), 1)
            return change

        def edit(function):
            def change(data):
                value = json.loads(data)
                function(value)
                return common.dump(value).encode()
            return change

        def log(function):
            def change(data):
                rows = [json.loads(x) for x in data.decode().splitlines()]
                function(rows)
                return ''.join(json.dumps(r, ensure_ascii=False) + '\n' for r in rows).encode()
            return change

        def rehashed(name, change):
            """The careful forger also repairs the manifest, so only the content can give it away."""
            return s / 'runs' / f'{first}-A' / name, change, True
        cases = {
            'pilot grade': (pilot / 'results.csv', text('complete', 'timeout')),
            'pilot log': (pilot / 'S08-R1-B' / 'tools.jsonl', text('billing', 'invoice')),
            'library': (self.copy.root / 'core' / 'constitution.md', text('#', '##')),
            'scenario text': (v2 / 'scenarios' / 'T04' / 'task.md', lambda d: d + b' '),
            'configuration': (v2 / 'config.json', text('"high"', '"low"')),
            'order': (v2 / 'schedule.csv', text('-A', '-B')),
            'packet': (packet, text('E-', 'F-')),
            'packet index': (v2 / 'regrade-pilot-1' / 'index.json', text('E-', 'F-')),
            'changed evidence': (s / 'runs' / f'{first}-A' / 'answers.json', lambda d: d + b' '),
            'prompt': rehashed('messages.json', text('Este', 'Esse')),
            'diff': rehashed('changes.diff', lambda d: d + b'+\n'),
            'delivered files': rehashed('files.json', edit(lambda v: v['after'].update(new='x'))),
            'raw output': rehashed('tools.jsonl', log(lambda r: r[0].update(raw='other'))),
            'hidden call': rehashed('tools.jsonl', log(lambda r: r.pop(0))),
            'unmarked truncation': rehashed('tools.jsonl', log(lambda r: r[0].update(truncated={'shown': 1, 'total': 2}))),
            'tokens': rehashed('measurement.json', edit(lambda v: v['tokens']['categories'].update(output_tokens=1))),
            'tool count': rehashed('measurement.json', edit(lambda v: v.update(tool_calls=99))),
            'turn': rehashed('turns.jsonl', log(lambda r: r.pop())),
            'model': rehashed('measurement.json', edit(lambda v: v['session'].update(model='other'))),
            'session used twice': rehashed('measurement.json', edit(lambda v: v.update(
                session_id=json.loads((s / 'runs' / 'C01-A' / 'measurement.json').read_text())['session_id']))),
            'time': rehashed('measurement.json', edit(lambda v: v.update(started_utc='2020-01-01T00:00:00.000000Z'))),
            'sandbox': rehashed('sandbox.json', edit(lambda v: v['probe'].update(network=True))),
            'verdict': (s / 'grades' / f'{first}-A.json', edit(lambda v: v['verdict'].update(approved=False))),
            'calibration': (s / 'calibration.json', edit(lambda v: v.pop())),
        }
        # Each worker audits its own folder, so that cases run side by side without meeting.
        folders = queue.Queue()
        for i in range(4):
            target = Path(self.temporary.name) / f'tampered-{i}'
            shutil.copytree(self.copy.root, target)
            folders.put(target)

        def attempt(case):
            label, (path, change, *repair) = case
            root = folders.get()
            here, kept = (root / p.relative_to(self.copy.root) for p in (path, s / 'runs' / f'{first}-A' / 'manifest.json'))
            data, manifest = here.read_bytes(), kept.read_bytes()
            try:
                here.write_bytes(change(data))
                if repair:
                    value = json.loads(manifest)
                    value['files_sha256'][here.name] = common.sha(here.read_bytes())
                    kept.write_bytes(common.dump(value).encode())
                p = subprocess.run([sys.executable, str(root / v2.relative_to(self.copy.root) / 'harness' / 'audit.py')], env=self.copy.env, capture_output=True, text=True)
                return label, p.returncode, p.stdout + p.stderr
            finally:
                here.write_bytes(data)
                if here != kept:
                    kept.write_bytes(manifest)
                folders.put(root)
        with ThreadPoolExecutor(4) as pool:
            for label, code, out in pool.map(attempt, cases.items()):
                with self.subTest(label):
                    self.assertEqual(code, 1, out)
                    self.assertNotIn('could not be checked', out)
        code, out = self.copy.tool('audit.py')
        self.assertEqual(code, 0, out)

    def test_forged_grade_is_found_by_repeating_the_check(self):
        path = self.copy.series / 'grades' / 'C01-A.json'
        data = path.read_bytes()
        forged = json.loads(data)
        for i in forged['items'].values():
            i['ok'] = False
        forged['verdict'] = {**checks.verdict(forged['items']), 'finished': True, 'approved': False}
        path.write_text(common.dump(forged))
        try:
            self.assertEqual(self.copy.tool('grade.py', '--verify')[0], 1)
        finally:
            path.write_bytes(data)


class Faults(unittest.TestCase):
    """The three statuses stay apart: agent, telemetry and infrastructure."""

    def start(self, mode):
        temporary = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.addCleanup(temporary.cleanup)
        copy = Copy(temporary.name, mode)
        self.addCleanup(copy.close)
        copy.prepared()
        return copy

    def test_limit_is_an_agent_outcome(self):
        copy = self.start('runaway')
        code, out = copy.run('--mock-seconds', '6', 'block', 'C01')
        self.assertEqual(code, 0, out)
        for arm in 'ABC':
            m = json.loads((copy.series / 'runs' / f'C01-{arm}' / 'measurement.json').read_text())
            self.assertIn(m['agent']['outcome'], ('time_limit', 'tool_limit'))
            self.assertTrue(m['infrastructure']['ok'])
            self.assertFalse(m['telemetry']['complete'])
        copy.tool('grade.py')
        grade = json.loads((copy.series / 'grades' / 'C01-A.json').read_text())
        self.assertFalse(grade['verdict']['approved'])

    def test_provider_fault_repeats_the_block(self):
        copy = self.start('broken')
        code, out = copy.run('block', 'C01')
        self.assertEqual(code, 1)
        self.assertIn('Infrastructure fault', out)
        self.assertFalse((copy.series / 'runs').exists())
        self.assertTrue((copy.series / 'attempts' / 'C01-attempt1' / 'reason.json').exists())
        self.assertIn('An attempt can only follow', copy.run('block', 'C01', '--attempt', '3')[1])

    def test_answer_without_tools_is_not_a_fault(self):
        copy = self.start('idle')
        code, out = copy.run('block', 'C01')
        self.assertEqual(code, 0, out)
        m = json.loads((copy.series / 'runs' / 'C01-A' / 'measurement.json').read_text())
        self.assertTrue(m['infrastructure']['ok'])
        self.assertFalse(m['telemetry']['complete'])
        copy.tool('grade.py')
        self.assertFalse(json.loads((copy.series / 'grades' / 'C01-A.json').read_text())['verdict']['approved'])


class Calibration(unittest.TestCase):
    def test_every_prepared_delivery(self):
        """Fixture, solution and wrong deliveries of all scenarios give exactly the declared result."""
        self.assertEqual([r for r in checks.calibrate(common.CONFIG['image']) if not r['as_expected']], [])


if __name__ == '__main__':
    unittest.main()
