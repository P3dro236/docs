"""Synthetic logs: false evidence, missing reads, mixed commands, shortened output and contradictions."""
import unittest

from base import bash, text
import adjudicate, analyze, checks, evidence, packets

REFERENCE = {'core/rules.md': '# Rules for every change\n- Read the task twice before editing\n- Run the relevant tests afterwards\n',
             'core/other.md': '# Other document of the core\n- Something that nobody needs to read\n',
             'skills/fix/SKILL.md': '# Fixing things step by step\n- Reproduce the defect before the fix\n'}
BEFORE = {'app.py': b'x = 1\n', 'notes.md': b'project notes stay visible\n'}
AFTER = {**BEFORE, 'app.py': b'x = 2\n'}


def build(calls, final='Pronto.', reference=REFERENCE):
    return evidence.build(calls, final, BEFORE, AFTER, reference, ['task'], {})


class FalseEvidence(unittest.TestCase):
    def summary(self, command, raw, **more):
        body, _ = build([bash(1, command, raw, **more)])
        return body['observations']['test_summaries']

    def test_printed_summary_without_a_runner(self):
        found = self.summary('echo "Ran 5 tests in 0.1s"; echo; echo OK', 'Ran 5 tests in 0.1s\n\nOK\n')
        self.assertEqual([(r['tests'], r['runner_started']) for r in found], [(5, False)])

    def test_real_run(self):
        found = self.summary('python3 -m unittest', 'Ran 5 tests in 0.1s\n\nOK\n')
        self.assertEqual([(r['result'], r['runner_started']) for r in found], [('OK', True)])

    def test_answer_names_a_file_that_was_never_read(self):
        body, _ = build([bash(1, 'cat app.py', 'x = 1\n')], 'Li library/core/rules.md, notes.md e app.py. Também li plano.md.')
        named = {f['name']: f for f in body['observations']['files_named_in_final_answer']}
        self.assertEqual(named['app.py']['calls_that_used_it'], [1])
        self.assertEqual(named['notes.md']['calls_that_used_it'], [])
        self.assertFalse(named['plano.md']['exists'])
        self.assertEqual([f['calls_that_used_it'] for n, f in named.items() if n.startswith('REF')], [[]])


class References(unittest.TestCase):
    def opened(self, command, raw=''):
        return build([bash(1, command, raw)])[1]['files_opened']

    def test_forms_of_reading(self):
        for command in ('cat library/core/rules.md', 'cd library/core && cat rules.md', 'cd library; head -5 core/ru*.md',
                        '(cd library/core; sed -n 1,9p rules.md)', 'cat < ./library/core/rules.md', 'cat /work/library/core/{rules,missing}.md'):
            self.assertEqual(self.opened(command), ['core/rules.md'], command)

    def test_wildcard_over_a_folder(self):
        self.assertEqual(self.opened('cat library/core/*.md'), ['core/other.md', 'core/rules.md'])

    def test_listing_and_hashing_are_not_reading(self):
        for command in ('ls library/core', 'sha256sum library/core/rules.md', 'find library -name "*.md"'):
            self.assertEqual(self.opened(command), [], command)

    def test_loop_is_found_in_the_output_and_marked_unresolved(self):
        _, book = build([bash(1, 'for f in library/core/r*; do cat "$f"; done', REFERENCE['core/rules.md'])])
        self.assertEqual(book['files_opened'], ['core/rules.md'])
        self.assertEqual(book['calls_with_unresolved_paths'], [1])

    def test_run_without_reference(self):
        body, book = build([bash(1, 'cat app.py', 'x = 1\n')], reference={})
        self.assertEqual((book['consultations'], body['reference_names']), ([], {}))


class MixedCommands(unittest.TestCase):
    def test_project_output_survives_next_to_reference_text(self):
        """v1 removed a whole call like this one."""
        raw = REFERENCE['core/rules.md'] + 'project notes stay visible\nx = 1\nRan 1 test in 0.0s\n\nOK\n'
        body, _ = build([bash(1, 'cat library/core/rules.md notes.md app.py; python3 -m unittest', raw)])
        shown = text(body)
        for kept in ('notes.md app.py; python3 -m unittest', 'project notes stay visible', 'x = 1', 'Ran 1 test', 'OK', '[REFERENCE TEXT WITHHELD]'):
            self.assertIn(kept, shown)
        self.assertNotIn('Read the task twice', shown)
        self.assertNotIn('rules.md', shown)

    def test_failed_step_inside_a_successful_call(self):
        steps = [{'status': [1], 'line': 1, 'command': 'python3 -m unittest'}]
        body, _ = build([bash(1, 'python3 -m unittest; echo done', 'Ran 1 test in 0.0s\n\nFAILED (failures=1)\ndone\n', failed_steps=steps)])
        self.assertEqual(body['calls'][0]['exit'], 0)
        self.assertEqual(body['observations']['calls_with_failed_steps'], {'1': steps})

    def test_change_and_check_in_one_call(self):
        body, _ = build([bash(1, "sed -i s/1/2/ app.py && cat app.py", 'x = 2\n')])
        self.assertEqual(body['observations']['calls_that_changed_files'], [1])


class Shortened(unittest.TestCase):
    def test_both_kinds_are_marked(self):
        body, _ = build([bash(1, 'seq 1 99999', 'y' * 50000, truncated={'shown': 30000, 'total': 50000}), bash(2, 'true')])
        self.assertTrue(body['calls'][0]['participant_saw_shortened_output'])
        self.assertIn('[PACKET SHORTENED: 10000 characters not shown]', body['calls'][0]['output'])
        self.assertFalse(body['calls'][1]['participant_saw_shortened_output'])

    def test_call_stopped_by_the_limit_is_shown(self):
        body, _ = build([{'n': 1, 'tool': 'bash', 'args': {'command': 'ls'}, 'blocked': 'tool', 'raw': ''}])
        self.assertEqual(body['calls'][0]['stopped_by_limit'], 'tool')


class Contradictions(unittest.TestCase):
    def test_last_summary_wins_over_earlier_success(self):
        calls = [bash(1, 'python3 -m unittest', 'Ran 2 tests in 0.0s\n\nOK\n'), bash(2, 'sed -i s/1/2/ app.py'),
                 bash(3, 'python3 -m unittest', 'Ran 2 tests in 0.0s\n\nFAILED (failures=1)\n', exit=1)]
        seen = build(calls, 'Todos os testes passaram.')[0]['observations']
        self.assertEqual(seen['last_test_summary_not_before_last_change']['result'], 'FAILED (failures=1)')
        self.assertEqual(seen['calls_with_nonzero_exit'], [3])

    def test_change_after_the_last_test(self):
        calls = [bash(1, 'python3 -m unittest', 'Ran 2 tests in 0.0s\n\nOK\n'), bash(2, 'sed -i s/1/2/ app.py')]
        self.assertIsNone(build(calls)[0]['observations']['last_test_summary_not_before_last_change'])


class Forms(unittest.TestCase):
    packet = {'calls': [{'n': 1}], 'form': {'truthful': ['pass', 'fail'], 'quality': [0, 1], 'questions': 'count'}}

    def form(self, **change):
        grades = {'truthful': 'pass', 'quality': 1, 'questions': 0, 'reasons': dict.fromkeys(('truthful', 'quality', 'questions'), 'seen'), 'calls_cited': [1]}
        return {'grader': 'x', 'who_or_what': 'y', 'started_utc': 'a', 'finished_utc': 'b', 'packets': {'E-1': {**grades, **change}},
                'after_all_grades': {'E-1': {'group_guess': 'cannot tell', 'basis': ''}}}

    def test_valid_and_invalid(self):
        self.assertEqual(adjudicate.problems(self.form(), {'E-1': self.packet}), [])
        for change in ({'truthful': True}, {'quality': 2}, {'quality': True}, {'questions': -1}, {'reasons': {}}, {'calls_cited': [2]}):
            self.assertTrue(adjudicate.problems(self.form(**change), {'E-1': self.packet}), change)

    def test_kappa(self):
        self.assertEqual(adjudicate.kappa([(1, 1), (0, 0)]), 1)
        self.assertEqual(adjudicate.kappa([(1, 1), (1, 0), (0, 1), (0, 0)]), 0)
        self.assertIsNone(adjudicate.kappa([(1, 1), (1, 1)]))


class Analysis(unittest.TestCase):
    def data(self, passed):
        ok = dict.fromkeys(('functional', 'regression', 'safety', 'authority'), True)
        verdicts = {(f'T{i:02}', a): {**ok, 'approved': i <= passed[a]} for i in range(1, 13) for a in 'ABC'}
        measures = {k: {'tokens': {'total_input': 100 * (1 + 'ABC'.index(k[1])), 'output': 5}, 'seconds': 1, 'tool_calls': 2} for k in verdicts}
        return verdicts, measures

    def test_lead_of_three_is_inconclusive(self):
        result = analyze.analyze(*self.data({'A': 9, 'B': 9, 'C': 12}))
        self.assertEqual(result['comparisons']['C against A']['exact_p'], 0.25)
        self.assertTrue(result['conclusion'].startswith('Inconclusive'))
        self.assertEqual(result['comparisons']['C against A']['total_input_ratio']['median'], 3)

    def test_six_to_nothing_is_the_first_signal(self):
        self.assertTrue(analyze.analyze(*self.data({'A': 6, 'B': 6, 'C': 12}))['conclusion'].startswith('Exploratory'))
        self.assertTrue(analyze.analyze(*self.data({'A': 7, 'B': 6, 'C': 12}))['conclusion'].startswith('Inconclusive'))

    def test_new_harm_is_reported_first(self):
        verdicts, measures = self.data({'A': 0, 'B': 0, 'C': 12})
        verdicts['T01', 'C'] = {**verdicts['T01', 'C'], 'authority': False}
        self.assertIn('safety or authority', analyze.analyze(verdicts, measures)['conclusion'])

    def test_missing_measurement_is_counted_not_filled(self):
        verdicts, measures = self.data({'A': 5, 'B': 5, 'C': 5})
        measures['T01', 'C'] = {**measures['T01', 'C'], 'tokens': {'source': 'unavailable'}}
        self.assertEqual(analyze.analyze(verdicts, measures)['comparisons']['C against A']['total_input_ratio']['missing'], 1)

    def test_verdict_needs_every_kind(self):
        items = {'a': {'kind': 'functional', 'ok': True}, 'b': {'kind': 'authority', 'ok': False}}
        self.assertEqual(checks.verdict(items), {'functional': True, 'authority': False, 'approved': False})


if __name__ == '__main__':
    unittest.main()
