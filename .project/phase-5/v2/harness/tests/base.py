"""Shared by the test files. Run them from this folder: python3 -m unittest"""
import sys
from pathlib import Path

HARNESS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HARNESS))
sys.dont_write_bytecode = True


def bash(n, command, raw='', exit=0, **more):
    return {'n': n, 'tool': 'bash', 'args': {'command': command}, 'exit': exit, 'raw': raw, 'truncated': None, 'failed_steps': [], **more}


def text(body):
    """Everything a grader sees of the calls."""
    return '\n'.join(str(c.get('command') or c.get('arguments')) + '\n' + c.get('output', '') for c in body['calls'])
