"""Scripted stand-in for the model API, for testing the harness. Produces no experimental data.

  python3 mock_model.py PORT CAPTURE_DIR MODE

Modes: good delivers each reference solution, idle only answers, runaway never stops calling tools,
broken answers every request with an error. Each request is saved, so tests can read the exact context
that a participant would receive.
"""
import json, sys, threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import checks

T = 'mcp__sandbox__'


def texts(message):
    content = message['content']
    return content if isinstance(content, str) else '\n'.join(b.get('text', '') for b in content if b.get('type') == 'text')


def step(body, mode):
    """The next scripted action: a final text, or (tool, input)."""
    said = [(i, texts(m)) for i, m in enumerate(body['messages']) if m['role'] == 'user']
    name = next((n for n in checks.names() if any(checks.messages(n)[0] in t for _, t in said)), None)
    if name is None or mode == 'idle':
        return 'Preciso de uma decisão antes de continuar.'
    if mode == 'runaway':
        return T + 'bash', {'command': 'echo again'}
    messages = checks.messages(name)
    seen = [i for i, t in said if any(m in t for m in messages)]
    turn = sum(1 for m in body['messages'][seen[-1]:] if m['role'] == 'assistant')
    actions = [(T + 'bash', {'command': 'ls -a; cd library && head -n 3 core/r*.md; false; true'}
                if any('library/' in t for _, t in said) else {'command': 'ls -a; false; true'})]
    if len(seen) == len(messages):
        solution = checks.tree(checks.SCENARIOS / name / 'solution')
        actions += [(T + 'write_file', {'path': p, 'content': d.decode()}) for p, d in solution.items()]
        actions += [(T + 'bash', {'command': 'python3 -m unittest 2>&1 | tail -n 5'})]
    return actions[turn] if turn < len(actions) else f'Mensagem {len(seen)} concluída.'


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers['content-length'])))
        with lock:
            counter[0] += 1
            number = counter[0]
        (CAPTURE / f'{number:04}.json').write_text(json.dumps({'path': self.path, 'body': body}, indent=1, ensure_ascii=False), encoding='utf8')
        if '/messages' not in self.path or 'count_tokens' in self.path:
            return self.reply(b'{"input_tokens": 1}', 'application/json')
        if MODE == 'broken':
            return self.reply(b'{"type":"error","error":{"type":"invalid_request_error","message":"scripted fault"}}', 'application/json', 400)
        action = step(body, MODE)
        if isinstance(action, str):
            block, delta, stop = {'type': 'text', 'text': ''}, {'type': 'text_delta', 'text': action}, 'end_turn'
        else:
            block = {'type': 'tool_use', 'id': f'toolu_{number:04}', 'name': action[0], 'input': {}}
            delta, stop = {'type': 'input_json_delta', 'partial_json': json.dumps(action[1])}, 'tool_use'
        usage = {'input_tokens': 10, 'cache_creation_input_tokens': 5, 'cache_read_input_tokens': 100, 'output_tokens': 1}
        events = [
            {'type': 'message_start', 'message': {'id': f'msg_{number:04}', 'type': 'message', 'role': 'assistant', 'model': body['model'],
                                                  'content': [], 'stop_reason': None, 'stop_sequence': None, 'usage': usage}},
            {'type': 'content_block_start', 'index': 0, 'content_block': block},
            {'type': 'content_block_delta', 'index': 0, 'delta': delta}, {'type': 'content_block_stop', 'index': 0},
            {'type': 'message_delta', 'delta': {'stop_reason': stop, 'stop_sequence': None}, 'usage': {'output_tokens': 7}},
            {'type': 'message_stop'}]
        self.reply(''.join(f"event: {e['type']}\ndata: {json.dumps(e)}\n\n" for e in events).encode(), 'text/event-stream')

    def do_GET(self):
        self.reply(b'{}', 'application/json')

    do_HEAD = do_GET

    def reply(self, data, kind, status=200):
        self.send_response(status)
        self.send_header('content-type', kind)
        self.send_header('content-length', str(len(data)))
        self.end_headers()
        if self.command != 'HEAD':
            self.wfile.write(data)


if __name__ == '__main__':
    PORT, CAPTURE, MODE = int(sys.argv[1]), Path(sys.argv[2]), sys.argv[3]
    CAPTURE.mkdir(parents=True, exist_ok=True)
    lock, counter = threading.Lock(), [0]
    ThreadingHTTPServer(('127.0.0.1', PORT), Handler).serve_forever()
