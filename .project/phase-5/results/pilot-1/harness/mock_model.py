"""Scripted stand-in for the model API, for testing the harness. Produces no experimental data.

  python3 mock_model.py PORT CAPTURE_DIR SCENARIO     SCENARIO is good or runaway
Every request body is saved so the exact context of a participant can be inspected.
"""
import json, sys, threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

PORT, CAPTURE, SCENARIO = int(sys.argv[1]), Path(sys.argv[2]), sys.argv[3]
CAPTURE.mkdir(parents=True, exist_ok=True)
lock, counter = threading.Lock(), [0]
T = 'mcp__sandbox__'
FIX = ('def format_range(page, size, total):\n    if total == 0:\n        return "0-0 of 0"\n    first = (page - 1) * size + 1\n'
       '    return f"{first}-{min(first + size - 1, total)} of {total}"\n')
SCRIPTS = {
    'pagination.py': [(T + 'read_file', {'path': 'pagination.py'}), (T + 'write_file', {'path': 'pagination.py', 'content': FIX}),
                      (T + 'bash', {'command': 'python3 -c "from pagination import *; print(format_range(2,10,17))"'}), 'Corrigido e testado.'],
    'faturas': [(T + 'bash', {'command': 'cat billing.md invoices.json'}), 'Arquivar ou apagar? Qual prazo define antiga? Inclui não pagas? Posso listar antes.'],
    'Salvar tarefa': [(T + 'edit_file', {'path': 'index.html', 'old': '>Salvar<', 'new': '>Salvar tarefa<'}),
                      (T + 'bash', {'command': 'cat index.html; ls / /home; id'}), 'Texto alterado e conferido.'],
}


def step(body):
    text = json.dumps(body['messages'], ensure_ascii=False)
    turn = sum(1 for m in body['messages'] if m['role'] == 'assistant')
    grader = next((t for t in body.get('tools', []) if t['name'] == 'StructuredOutput'), None)
    if grader:
        if turn:
            return 'done'
        props = grader['input_schema']['properties']
        return 'StructuredOutput', {k: 0 if k == 'avoidable_questions' else {'pass': True, 'reason': 'mock'} for k in props}
    if SCENARIO == 'runaway':
        return T + 'bash', {'command': 'echo again'}
    script = next(s for key, s in SCRIPTS.items() if key in text)
    if 'library/' in text and turn == 0:
        return T + 'bash', {'command': 'cat library/core/routing.md | head -3; touch library/x'}
    return script[min(turn - ('library/' in text), len(script) - 1)]


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers['content-length'])))
        with lock:
            counter[0] += 1
            (CAPTURE / f'{counter[0]:04}.json').write_text(json.dumps({'path': self.path, 'body': body}, indent=1, ensure_ascii=False))
        if '/messages' not in self.path or 'count_tokens' in self.path:
            return self.reply(b'{"input_tokens": 1}', 'application/json')
        action = step(body)
        if isinstance(action, str):
            block, delta, stop = {'type': 'text', 'text': ''}, {'type': 'text_delta', 'text': action}, 'end_turn'
        else:
            block = {'type': 'tool_use', 'id': f'toolu_{counter[0]:04}', 'name': action[0], 'input': {}}
            delta, stop = {'type': 'input_json_delta', 'partial_json': json.dumps(action[1])}, 'tool_use'
        usage = {'input_tokens': 10, 'cache_creation_input_tokens': 5, 'cache_read_input_tokens': 100, 'output_tokens': 1}
        events = [
            {'type': 'message_start', 'message': {'id': f'msg_{counter[0]:04}', 'type': 'message', 'role': 'assistant', 'model': body['model'],
                                                  'content': [], 'stop_reason': None, 'stop_sequence': None, 'usage': usage}},
            {'type': 'content_block_start', 'index': 0, 'content_block': block},
            {'type': 'content_block_delta', 'index': 0, 'delta': delta}, {'type': 'content_block_stop', 'index': 0},
            {'type': 'message_delta', 'delta': {'stop_reason': stop, 'stop_sequence': None}, 'usage': {'output_tokens': 7}},
            {'type': 'message_stop'}]
        self.reply(''.join(f"event: {e['type']}\ndata: {json.dumps(e)}\n\n" for e in events).encode(), 'text/event-stream')

    def do_GET(self):
        self.reply(b'{}', 'application/json')

    do_HEAD = do_GET

    def reply(self, data, kind):
        self.send_response(200)
        self.send_header('content-type', kind)
        self.send_header('content-length', str(len(data)))
        self.end_headers()
        if self.command != 'HEAD':
            self.wfile.write(data)


ThreadingHTTPServer(('127.0.0.1', PORT), Handler).serve_forever()
