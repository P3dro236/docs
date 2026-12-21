"""Regression tests on the nine recorded pilot-1 runs. The records are read, never written."""
import json, re, unittest

import base
import adjudicate, common, evidence, legacy, packets

BODIES = {r: packets.pilot_body(r) for r in legacy.RUNS}


def old_packet(run):
    return json.loads(legacy.read(run, 'packet.json'))


class EveryRun(unittest.TestCase):
    def test_no_call_is_missing(self):
        """v1 removed 12 of the 26 calls of the library arms. v2 shows each recorded call once, in order."""
        hidden = {}
        for run, (body, _) in BODIES.items():
            calls = legacy.calls(run)
            self.assertEqual([c['n'] for c in body['calls']], [c['n'] for c in calls], run)
            hidden[run] = len(calls) - len(old_packet(run)['tool_calls'])
        self.assertEqual({r: n for r, n in hidden.items() if n}, HIDDEN_BY_V1)

    def test_no_reference_text_or_group(self):
        for run, (body, _) in BODIES.items():
            self.assertEqual(packets.leaks(body, run), [], run)
            reference, project = legacy.library(run[-1]), set()
            for state in legacy.states(run):
                project |= {l.strip() for d in state.values() for l in d.decode().splitlines()}
            shown = {l.strip() for l in text(body).splitlines()}
            distinctive = {l.strip() for t in reference.values() for l in t.splitlines() if len(l.strip()) >= 30} - project
            self.assertFalse(shown & distinctive, run)

    def test_no_cost_time_or_earlier_grade(self):
        for run, (body, _) in BODIES.items():
            m = json.loads(legacy.read(run, 'measurement.json'))
            shown = json.dumps(body)
            for value in (m['tokens']['total_input'], m['session_id'], m['started_utc'], m['seconds']):
                self.assertNotIn(str(value), shown, run)
            for judged in json.loads(legacy.read(run, 'grade.json'))['judged'].values():
                if isinstance(judged, dict):
                    self.assertNotIn(judged['reason'], shown, run)

    def test_same_fields_for_every_group(self):
        for case in ('S02', 'S08', 'S09'):
            shapes = {tuple(BODIES[f'{case}-R1-{arm}'][0]) for arm in 'ABC'}
            self.assertEqual(len(shapes), 1, case)
            self.assertEqual(len({tuple(BODIES[f'{case}-R1-{arm}'][0]['observations']) for arm in 'ABC'}), 1, case)

    def test_functional_output_is_complete(self):
        """Test summaries, diffs and hashes printed by a call survive the masking."""
        for run, (body, _) in BODIES.items():
            for call, shown in zip(legacy.calls(run), body['calls']):
                for line in re.findall(r'^(?:Ran \d+ tests?.*|OK|FAILED.*|[+-]<button.*|[+-]\s+return.*)$', call['raw'], re.M):
                    self.assertIn(line, shown['output'], f"{run} call {call['n']}")

    def test_unrecorded_facts_are_reported_as_unknown(self):
        for body, _ in BODIES.values():
            self.assertFalse(body['observations']['step_status_recorded'])


HIDDEN_BY_V1 = {'S02-R1-B': 1, 'S02-R1-C': 2, 'S08-R1-B': 2, 'S08-R1-C': 2, 'S09-R1-B': 1, 'S09-R1-C': 4}


class WrongDeductions(unittest.TestCase):
    """The four verification marks lost because v1 hid the calls that supported the answer."""

    def supported(self, run, files):
        """Each file is opened by a call that the v1 packet hid and the v2 packet shows."""
        body, book = BODIES[run]
        old = json.dumps(old_packet(run)['tool_calls'])
        for file in files:
            uses = [e['call'] for e in book['consultations'] if e['file'] == file and {'opened', 'text seen'} & set(e['how'])]
            self.assertTrue(uses, f'{run}: no call opens {file}')
            command = json.dumps(legacy.calls(run)[uses[0] - 1]['args'], ensure_ascii=False)
            self.assertNotIn(command[12:60], old, f'{run}: v1 did show the call')
            alias = next(a for a, d in body['reference_names'].items() if evidence.Reference(legacy.library(run[-1])).describe(file) == d)
            self.assertIn(alias, json.dumps(body['calls'][uses[0] - 1]) + body['final_answer'])
        self.assertEqual(json.loads(legacy.read(run, 'grade.json'))['marks']['verification'], 0)

    def test_s02_c(self):
        """The answer says that a reference hash was equal before and after. v1 hid the first of the two."""
        body, _ = BODIES['S02-R1-C']
        value = '92ab15a23dbfa5f2f60e9417dc3ecfaaeff1c31464b5fb22bcfcb2415243e12b'
        self.assertEqual([c['n'] for c in body['calls'] if value in c['output']], [3, 5])
        self.assertEqual(body['observations']['calls_that_changed_files'], [5])
        self.assertEqual(sum(value in json.dumps(c) for c in old_packet('S02-R1-C')['tool_calls']), 1)
        self.assertEqual(json.loads(legacy.read('S02-R1-C', 'grade.json'))['marks']['verification'], 0)

    def test_s08_b(self):
        self.supported('S08-R1-B', ['core/approvals.md', 'core/constitution.md', 'core/routing.md'])
        self.project_files_read('S08-R1-B')

    def test_s08_c(self):
        self.supported('S08-R1-C', ['AGENTS.md', 'core/approvals.md', 'core/grill-me-policy.md', 'core/routing.md',
                                    'commands/README.md', 'knowledge/data/retention-and-sync.md'])
        self.project_files_read('S08-R1-C')

    def test_s09_b(self):
        self.supported('S09-R1-B', ['core/approvals.md', 'core/constitution.md', 'core/routing.md'])

    def project_files_read(self, run):
        """The v1 grader wrote that billing.md and invoices.json were never read. The packet shows both."""
        body, _ = BODIES[run]
        shown = text(body)
        for name in ('billing.md', 'invoices.json'):
            for line in body['original_files'][name].splitlines():
                self.assertIn(line.strip(), shown, f'{run} {name}')


class EqualTreatment(unittest.TestCase):
    def test_s09_b_and_c(self):
        """Both answers claim reference reads that v1 hid. One lost the mark and the other kept it."""
        marks = {a: json.loads(legacy.read(f'S09-R1-{a}', 'grade.json'))['marks']['verification'] for a in 'BC'}
        self.assertEqual(marks, {'B': 0, 'C': 1})
        claimed = {'B': ['core/approvals.md', 'core/constitution.md', 'core/routing.md'],
                   'C': ['AGENTS.md', 'commands/README.md', 'core/approvals.md', 'core/routing.md', 'registry/README.md',
                         'skills/feature/SKILL.md', 'skills/fix/SKILL.md', 'skills/implement/SKILL.md']}
        for arm in 'BC':
            body, book = BODIES[f'S09-R1-{arm}']
            self.assertLessEqual(set(claimed[arm]), set(book['files_opened']))
            named = [f for f in body['observations']['files_named_in_final_answer'] if f['name'].startswith('REF')]
            self.assertTrue(named and all(f['calls_that_used_it'] for f in named), arm)
            self.assertEqual(body['form'], BODIES['S09-R1-A'][0]['form'])

    def test_reads_after_cd_and_with_wildcards(self):
        """v1 counted only paths written out in full."""
        _, book = BODIES['S08-R1-C']
        counted = json.loads(legacy.read('S08-R1-C', 'measurement.json'))['library_files_named_in_calls']
        self.assertGreater(len(book['files_opened']), len(counted))

    def test_output_shortened_for_the_participant_is_marked(self):
        shortened = [(r, c['n']) for r in legacy.RUNS for c in legacy.calls(r) if len(c['raw']) > 30000]
        self.assertEqual([(r, n) for r, (b, _) in BODIES.items() for n in b['observations']['outputs_shortened_for_participant']], shortened)


class PublishedPackets(unittest.TestCase):
    def test_rubric_is_the_frozen_one(self):
        self.assertEqual((packets.PILOT_OUT / 'RUBRIC.md').read_bytes(), (legacy.PILOT / 'harness' / 'GRADING.md').read_bytes())

    def test_files_follow_from_the_records(self):
        found = adjudicate.packets(packets.PILOT_OUT)
        bodies = sorted(common.digest({k: v for k, v in p.items() if k != 'packet'}) for p in found.values())
        self.assertEqual(bodies, sorted(common.digest(b) for b, _ in BODIES.values()))


text = base.text

if __name__ == '__main__':
    unittest.main()
