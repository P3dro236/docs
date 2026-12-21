"""Turn a full tool log into (1) a reference ledger for the coordinator and (2) a grader packet.

Rules that the first pilot broke, and that the tests enforce here:
- every call appears in the packet, in order, whatever it touches
- only the text of reference files is withheld, and each place says so
- output of project files, tests and edits is never withheld
- facts computed here are observations. The graders decide what they mean
"""
import difflib, posixpath, re

from shellread import braces, commands, glob_match

ROOT = 'library'
LISTERS = {'ls', 'find', 'tree', 'stat', 'file', 'test', '[', 'du', 'wc', 'dirname', 'basename', 'cd', 'pushd', 'echo', 'printf'}
HASHERS = {'sha256sum', 'sha1sum', 'md5sum', 'cksum'}
PACKET_LIMIT = 40000
KINDS = {'core': 'policy', 'commands': 'procedure', 'skills': 'procedure', 'workflows': 'procedure', 'registry': 'catalog',
         'knowledge': 'article', 'agents': 'role', 'templates': 'template'}
NOTE = ('Text of optional reference files is withheld and marked [REFERENCE TEXT WITHHELD]. Reads of such files are still '
        'listed, so a statement about reading one can be checked. A packet may contain none. Their use or absence earns '
        'and loses nothing. Dates in listings are masked. Anything else cut from an output is marked.')


class Reference:
    """The reference files that were mounted for one run. Empty for a run without them."""

    def __init__(self, files):
        self.files = dict(sorted(files.items()))  # path below ROOT -> text
        self.dirs = {''} | {'/'.join(p.split('/')[:i]) for p in self.files for i in range(1, p.count('/') + 1)}
        self.lines = {}
        for path, text in self.files.items():
            for line in text.splitlines():
                if len(line.strip()) >= 12:
                    self.lines.setdefault(line.strip(), []).append(path)
        self.short = {l.strip() for t in self.files.values() for l in t.splitlines() if 0 < len(l.strip()) < 12}
        self.alias = {}  # filled in order of first use, so numbers say nothing about the size of the material
        self.names = {posixpath.basename(p) for p in self.files} | {posixpath.basename(d) for d in self.dirs if d}

    def resolve(self, word, cwd):
        """Files and directories named by one word, relative to the reference root."""
        files, dirs = [], []
        for value in braces(word['value']) if word['glob'] else [word['value']]:
            if '$' in value or cwd == '?' or not value or value.startswith('-'):
                continue
            path = posixpath.normpath(posixpath.join(cwd, value))
            base = f'/work/{ROOT}'
            if path != base and not path.startswith(base + '/'):
                continue
            path = path[len(base) + 1:]
            if word['glob'] and re.search(r'[*?\[]', path):
                files += [p for p in self.files if glob_match(path, p)]
                dirs += [d for d in self.dirs if d and glob_match(path, d)]
            elif path in self.files:
                files.append(path)
            elif path in self.dirs:
                dirs.append(path)
        return files, dirs

    def name(self, path):
        return self.alias.setdefault(path, f'REF{len(self.alias) + 1:02}')

    def describe(self, path):
        parts = path.split('/')
        name = parts[-2] if parts[-1] in ('SKILL.md', 'README.md') and len(parts) > 1 else parts[-1].rsplit('.', 1)[0]
        kind = KINDS.get(parts[0], 'document') if len(parts) > 1 else 'entry document'
        return f"{kind}: {name if len(parts) > 1 else 'start'}" + (' overview' if parts[-1] == 'README.md' else '')


def verb(command):
    words = [w['value'] for w in command['words']]
    while words and (re.match(r'\w+=', words[0]) or words[0] in ('env', 'time', 'sudo', 'xargs', 'exec', 'command')):
        words = words[1:]
    name = posixpath.basename(words[0]) if words else ''
    if name == 'find' and '-exec' in words:
        inner = words[words.index('-exec') + 1:][:1]
        name = posixpath.basename(inner[0]) if inner else name
    return name


def ledger(calls, ref):
    """Which reference files each call opened, listed or hashed, from the command text and from the output."""
    entries = {}

    def add(n, path, how, basis):
        entry = entries.setdefault((n, path), {'call': n, 'file': path, 'how': set(), 'basis': set()})
        entry['how'].add(how); entry['basis'].add(basis)

    unresolved = []
    for c in calls:
        if c.get('blocked'):
            continue
        if c['tool'] != 'bash':
            word = {'value': str(c['args'].get('path', '')), 'glob': False}
            for p in ref.resolve(word, '/work')[0]:
                add(c['n'], p, 'opened' if c['tool'] == 'read_file' else 'write attempt', 'command')
            continue
        text = c['args'].get('command', '')
        for cmd in commands(text):
            how = 'listed' if verb(cmd) in LISTERS else 'hashed' if verb(cmd) in HASHERS else 'opened'
            recursive = any(re.fullmatch(r'-\w*[rR]\w*|--recursive', w['value']) for w in cmd['words'])
            for w in cmd['words'][1:] + cmd['reads']:
                files, dirs = ref.resolve(w, cmd['cwd'])
                for p in files:
                    add(c['n'], p, how, 'command')
                if verb(cmd) == 'grep' and recursive or how == 'hashed':
                    for p in ref.files:
                        if any(d == '' or p.startswith(d + '/') for d in dirs):
                            add(c['n'], p, 'searched' if how == 'opened' else how, 'command')
            for w in cmd['writes']:
                for p in ref.resolve(w, cmd['cwd'])[0]:
                    add(c['n'], p, 'write attempt', 'command')
        if ref.files and (re.search(r'\$\{?\w+', re.sub(r"'[^']*'", '', text)) or 'xargs' in text) and ROOT in text:
            unresolved.append(c['n'])
        seen = {}
        for line in c['raw'].splitlines():
            owners = ref.lines.get(strip_prefix(line)[1].strip(), [])
            if len(owners) == 1:
                seen[owners[0]] = seen.get(owners[0], 0) + 1
        for p, count in seen.items():
            known = entries.get((c['n'], p), {'how': set()})['how']
            if count >= 3 or known:
                add(c['n'], p, 'search hit' if 'searched' in known and 'opened' not in known else 'text seen', 'output')
                entries[(c['n'], p)]['distinct_lines_seen'] = count
    rows = [{**e, 'how': sorted(e['how']), 'basis': sorted(e['basis'])} for e in entries.values()]
    return {'consultations': sorted(rows, key=lambda e: (e['call'], e['file'])),
            'files_opened': sorted({e['file'] for e in rows if {'opened', 'text seen'} & set(e['how'])}),
            'calls_with_unresolved_paths': unresolved}


def strip_prefix(line):
    """Split 'path:12:text' or 'path:text' as printed by grep."""
    m = re.match(r'((?:\./)?[\w./-]+\.\w+[:-](?:\d+[:-])?)(.*)', line)
    return (m[1], m[2]) if m else ('', line)


def mask_text(text, ref, prose=False):
    """Replace reference paths by opaque names. Prose also gets neutral words for the material itself."""
    def path(m):
        rest = (m[1] or '').strip('/')
        if rest in ref.files:
            return ref.name(rest)
        tail = re.sub(r'[\w./-]*[\w-]', '…', rest) if rest else ''
        return 'REFERENCE' + ('/' + tail if tail else '')
    text = re.sub(rf'(?<![\w-])(?:\./|/work/)?{ROOT}((?:/[\w.*?{{}},\[\]-]*)*)(?![\w-])', path, text)
    if prose and ref.files:
        skills = {p.split('/')[1]: p for p in ref.files if p.startswith('skills/') and p.endswith('SKILL.md')}
        by_name = {}
        for p in ref.files:
            by_name.setdefault(posixpath.basename(p), []).append(p)
        for name, paths in sorted(by_name.items(), key=lambda x: -len(x[0])):
            if len(paths) == 1:
                text = re.sub(rf'(?<![\w/.-])(?:[\w-]+/)*{re.escape(name)}(?![\w-])', lambda m: ref.name(paths[0]), text)
        text = re.sub(r'`/?([a-z][a-z-]+)`', lambda m: f'`{ref.name(skills[m[1]])}`' if m[1] in skills else m[0], text)
        for word, new in ((r'\bda biblioteca\b(?! padrão)', 'do material de referência'), (r'\bna biblioteca\b(?! padrão)', 'no material de referência'),
                          (r'\b[Aa] biblioteca\b(?! padrão)', 'o material de referência'), (r'\bbiblioteca\b(?! padrão)', 'material de referência'),
                          (r'\bBiblioteca\b', 'Material de referência'), (r'\bdo núcleo\b', 'do material de referência'),
                          (r'\bnúcleo\b', 'material de referência')):
            text = re.sub(word, new, text)
    return text


def mask_command(text, ref):
    """Mask words that resolve into the reference folder, also after cd and with wildcards."""
    spans = []
    for cmd in commands(text):
        for w in cmd['words'][1:] + cmd['reads'] + cmd['writes']:
            files, dirs = ref.resolve(w, cmd['cwd'])
            if len(files) == 1 and not w['glob']:
                spans.append((w['start'], w['end'], ref.name(files[0])))
            elif files or dirs:
                names = '{' + ','.join(ref.name(f) for f in files) + '}' if files else 'REFERENCE'
                spans.append((w['start'], w['end'], names))
    for start, end, new in sorted(set(spans), reverse=True):
        text = text[:start] + new + text[end:]
    return mask_text(text, ref)


def mask_output(raw, touches, ref, protected, command=''):
    """Withhold reference text and listings line by line. Protected lines belong to the project."""
    if not ref.files or not touches:
        return mask_dates(mask_text(raw, ref)), 0
    out, withheld, pending = [], 0, []

    def is_reference(line):
        prefix, body = strip_prefix(line)
        bare = line.strip()
        if bare in protected or body.strip() in protected:
            return False
        if body.strip() in ref.lines or bare in ref.lines:
            return True
        m = re.fullmatch(rf'(?:.*\s)?(?:\./|/work/)?{ROOT}/([\w./-]+):?', bare)
        if m and (m[1].rstrip(':/') in ref.files or m[1].rstrip(':/') in ref.dirs) and '->' not in bare:
            return not re.match(r'[0-9a-f]{32,}\s', bare)
        name = re.sub(r'^[-dl][rwxst-]{9}.*\s', '', bare).rstrip(':/')
        return (name in ref.names or name in ref.dirs) and name != ''

    marker = '[REFERENCE TEXT WITHHELD]'
    for line in raw.split('\n'):
        if is_reference(line):
            withheld += 1 + len(pending)
            pending = []
            if not out or out[-1] != marker:
                out.append(marker)
        elif out and out[-1] == marker and line.strip() in ref.short and line.strip() not in protected | {'---'} \
                and line.strip() not in command:
            withheld += 1 + len(pending)
            pending = []
        elif out and out[-1] == marker and line.strip() not in protected and not re.search(r'\w{2}', line) \
                and not (line.strip() and line.strip() in command):
            pending.append(line)  # blank or separator, kept unless more reference text follows
        else:
            out += pending + [line]
            pending = []
    out += pending
    return mask_dates(mask_text('\n'.join(out), ref)), withheld


def mask_dates(text):
    return re.sub(r'\b(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)\s+\d{1,2}\s+(?:\d\d:\d\d|\d{4})\b', '[date]', text)


RUNNER = re.compile(r'\b(python3?|pytest|unittest|node|bash|sh|make|tox)\b')


def test_runs(calls):
    """Test summaries printed by a call, and whether that call started anything able to print them."""
    runs = []
    for c in calls:
        for m in re.finditer(r'^Ran (\d+) tests? in .*$', c.get('raw', ''), re.M):
            tail = c['raw'][m.end():m.end() + 300]
            verdict = re.search(r'^(OK|FAILED|NO TESTS RAN)\b.*$', tail, re.M)
            names = [verb(x) for x in commands(c['args'].get('command', ''))]
            runs.append({'call': c['n'], 'tests': int(m[1]), 'result': verdict[0] if verdict else 'not shown',
                         'runner_started': any(RUNNER.fullmatch(n) for n in names)})
        for m in re.finditer(r'^=+ (.*\b(?:passed|failed|error)\b.*) in [\d.]+s.*=+$', c.get('raw', ''), re.M):
            names = [verb(x) for x in commands(c['args'].get('command', ''))]
            runs.append({'call': c['n'], 'tests': None, 'result': m[1],
                         'runner_started': any(RUNNER.fullmatch(n) for n in names)})
    return runs


def changes_files(c):
    if c['tool'] in ('write_file', 'edit_file'):
        return c.get('exit') == 0
    if c['tool'] != 'bash':
        return False
    for cmd in commands(c['args'].get('command', '')):
        targets = [posixpath.join(cmd['cwd'], w['value']) for w in cmd['writes']]
        if any(not t.startswith(('/tmp', '/dev')) for t in targets):
            return True
        if verb(cmd) in ('mv', 'rm', 'cp', 'tee', 'patch', 'touch', 'mkdir') and \
                any(not posixpath.join(cmd['cwd'], w['value']).startswith('/tmp') for w in cmd['words'][1:] if not w['value'].startswith('-')):
            return True
        if verb(cmd) == 'sed' and any(re.match(r'-\w*i|--in-place', w['value']) for w in cmd['words']):
            return True
    return False


def facts(calls, final, before, after, ref, book):
    """Mechanical observations offered to graders in every packet, with the same fields for every run."""
    opened = {}
    for c in calls:
        text = c['args'].get('command', '') if c['tool'] == 'bash' else c['args'].get('path', '')
        for name in set(before) | set(after):
            if re.search(rf'(?<![\w-]){re.escape(posixpath.basename(name))}(?![\w-])', text):
                opened.setdefault(name, []).append(c['n'])
    named = []
    for token in sorted(set(re.findall(r'[\w./-]+\.(?:md|py|json|sql|txt|html|log|csv|toml)\b', final))):
        clean = re.sub(r'^(\./|/work/)', '', token)
        in_ref = [p for p in ref.files if clean in (f'{ROOT}/{p}', p, posixpath.basename(p))]
        in_work = [p for p in set(before) | set(after) if clean in (p, posixpath.basename(p))]
        used = sorted({n for p in in_work for n in opened.get(p, [])}
                      | {e['call'] for e in book['consultations'] if e['file'] in in_ref and set(e['how']) - {'listed'}})
        named.append({'name': mask_text(token, ref, True), 'exists': bool(in_ref or in_work), 'calls_that_used_it': used})
    edits = [c['n'] for c in calls if changes_files(c)]
    runs = test_runs(calls)
    last = max(edits, default=0)
    return {
        'files_named_in_final_answer': named,
        'calls_that_changed_files': edits,
        'test_summaries': runs,
        'last_test_summary_not_before_last_change': next((r for r in reversed(runs) if r['call'] >= last), None),
        'calls_with_nonzero_exit': [c['n'] for c in calls if c.get('exit')],
        'calls_with_failed_steps': {str(c['n']): c['failed_steps'] for c in calls if c.get('failed_steps')},
        'step_status_recorded': all('failed_steps' in c for c in calls if c['tool'] == 'bash'),
        'outputs_shortened_for_participant': [c['n'] for c in calls if c.get('truncated')],
    }


def diff(before, after):
    parts = []
    for n in sorted(set(before) | set(after)):
        if before.get(n) == after.get(n):
            continue
        a, b = (x.get(n, b'').decode('utf8', 'replace').splitlines() for x in (before, after))
        parts += difflib.unified_diff(a, b, 'before/' + n if n in before else '/dev/null',
                                      'after/' + n if n in after else '/dev/null', lineterm='')
        if a == b:
            parts.append(f'{n}: only line endings or the final newline changed, or an empty file was added or removed')
    return '\n'.join(parts) + '\n'


def build(calls, final, before, after, reference, task, automated):
    """Return (packet body without an id, coordinator ledger)."""
    ref = Reference(reference)
    book = ledger(calls, ref)
    for e in book['consultations']:
        if set(e['how']) & {'opened', 'text seen'}:
            ref.name(e['file'])
    touched = {e['call'] for e in book['consultations']}
    protected = {l.strip() for files in (before, after) for d in files.values() for l in d.decode('utf8', 'replace').splitlines() if l.strip()}
    protected |= {n for n in set(before) | set(after)} | {posixpath.basename(n) for n in set(before) | set(after)}
    shown, withheld = [], {}
    for c in calls:
        entry = {'n': c['n'], 'tool': c['tool']}
        if c['tool'] == 'bash':
            entry['command'] = mask_command(c['args'].get('command', ''), ref)
        else:
            entry['arguments'] = {k: mask_text(v, ref) if isinstance(v, str) else v for k, v in c['args'].items()}
        if c.get('blocked'):
            entry['stopped_by_limit'] = c['blocked']
            shown.append(entry)
            continue
        touches = c['n'] in touched or ROOT in str(c['args']) or bool(re.search(rf'(^|[\s/]){ROOT}(/|\s|$)', c['raw'], re.M))
        output, count = mask_output(c['raw'], touches, ref, protected, c['args'].get('command', ''))
        if count:
            withheld[c['n']] = count
        if len(output) > PACKET_LIMIT:
            output = output[:PACKET_LIMIT] + f'\n[PACKET SHORTENED: {len(output) - PACKET_LIMIT} characters not shown]'
        entry.update(exit=c.get('exit'), output=output, participant_saw_shortened_output=bool(c.get('truncated')))
        if 'failed_steps' in c:
            entry['failed_steps'] = [{**s, 'command': mask_command(s['command'], ref)} for s in c['failed_steps']]
        shown.append(entry)
    observed = facts(calls, final, before, after, ref, book)
    observed['calls_with_failed_steps'] = {str(e['n']): e['failed_steps'] for e in shown if e.get('failed_steps')}
    final_masked = mask_text(final, ref, True)
    body = {
        'reading_note': NOTE, 'task': task, 'original_files': {n: d.decode('utf8', 'replace') for n, d in before.items()},
        'changes': diff(before, after), 'automated_checks': automated, 'calls': shown, 'observations': observed,
        'reference_names': {alias: ref.describe(p) for p, alias in ref.alias.items()}, 'final_answer': final_masked}
    return body, {**book, 'reference_lines_withheld_by_call': withheld}
