"""The participant tool server in a real container. Needs Docker, calls no model."""
import json, subprocess, tempfile, unittest, uuid
from pathlib import Path

import base
import common, server


class ServerTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temporary = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        cls.folder = Path(cls.temporary.name).resolve()
        work = cls.folder / 'workspace'
        (work / 'library').mkdir(parents=True)
        work.chmod(0o777); (work / 'library').chmod(0o755); cls.folder.chmod(0o755)
        (work / 'a.txt').write_text('x\ny'); (work / 'a.txt').chmod(0o666)
        cls.name = 'p5-test-' + uuid.uuid4().hex[:8]
        cls.run_ = server.Run(cls.folder, common.CONFIG['image'], cls.name, 12, 900)

    @classmethod
    def tearDownClass(cls):
        subprocess.run(['docker', 'rm', '-f', cls.name], capture_output=True)
        cls.temporary.cleanup()

    def bash(self, command):
        text, _ = self.run_.call('bash', {'command': command})
        return text, common.lines(self.folder / 'tools.jsonl')[-1]

    def test_1_intermediate_failures(self):
        text, record = self.bash('false; ls nothing-here | cat; (exit 3); echo "$?"')
        self.assertTrue(text.endswith('3\n'))
        self.assertEqual(record['exit'], 0)
        self.assertIn([1], [s['status'] for s in record['failed_steps']])
        self.assertIn([2, 0], [s['status'] for s in record['failed_steps']])

    def test_2_commands_behave_as_without_recording(self):
        self.assertEqual(self.bash('false; echo $?; true | false; echo ${PIPESTATUS[*]}; echo "${#BASH_ARGV[@]}"')[0].split('\n')[:2], ['1', '0 1'])

    def test_3_raw_and_delivered_output(self):
        text, record = self.bash('seq 1 20000; exit 4')
        self.assertEqual(record['truncated'], {'shown': 30000, 'total': len(record['raw'])})
        self.assertEqual(record['delivered'], text)
        self.assertIn('[output truncated: ', text)
        self.assertTrue(text.endswith('[exit code 4]'))
        self.assertEqual(common.sha(record['raw']), record['raw_sha256'])

    def test_4_files(self):
        self.assertEqual(self.run_.call('edit_file', {'path': 'a.txt', 'old': 'x', 'new': 'é'})[1], False)
        self.assertEqual(self.run_.call('read_file', {'path': 'a.txt'})[0], 'é\ny')
        self.assertEqual(self.run_.call('read_file', {'path': 'missing'})[1], True)

    def test_5_isolation(self):
        text, _ = self.bash('touch library/x; touch /etc/x; id -u; ls /work; python3 -c "import socket; socket.create_connection((\'1.1.1.1\', 443), 2)"')
        self.assertIn('Read-only file system', text)
        self.assertIn('unreachable', text)
        probe = json.loads((self.folder / 'sandbox.json').read_text())
        self.assertEqual((probe['probe']['network'], probe['probe']['interfaces'], probe['probe']['reference_writable']), (False, ['lo'], False))
        self.assertEqual(probe['container']['network_mode'], 'none')
        self.assertEqual(probe['container']['mounts'], [['/work', 'rw'], ['/work/library', 'ro']])

    def test_6_limit(self):
        while self.run_.calls < self.run_.max_calls:
            self.bash('true')
        text, record = self.bash('echo no')
        self.assertEqual(record['blocked'], 'tool')
        self.assertTrue((self.folder / 'limit').exists())


if __name__ == '__main__':
    unittest.main()
