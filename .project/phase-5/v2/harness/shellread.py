"""A small reader for bash text. It finds simple commands, their directory and the paths they name.

It does not execute anything and does not try to be a full parser. Loops, variables and
command output used as arguments stay unresolved, and the caller must say so. File contents
seen in the real output are matched separately in evidence.py.
"""
import posixpath, re

OPERATORS = ('&&', '||', '|&', ';;', ';', '|', '&', '(', ')', '\n')
REDIRECT = re.compile(r'\d*(?:>>|>\||>|<>|<<<|<)(?:&\d+|&-)?')


def lex(text):
    """Yield (kind, raw, start, end) with kind word, op, redirect or heredoc."""
    i, n, pending, at_word = 0, len(text), [], False
    while i < n:
        c = text[i]
        if c in ' \t' or text.startswith('\\\n', i):
            i += 1 if c in ' \t' else 2
            continue
        if c == '#':
            j = text.find('\n', i)
            i = n if j < 0 else j
            continue
        m = re.compile(r'\d*<<(-?)\s*(["\']?)([\w.-]+)\2').match(text, i)
        if m and not text.startswith('<<<', i):
            pending.append((m[3], bool(m[1])))
            i = m.end()
            continue
        m = REDIRECT.match(text, i)
        if m:
            yield 'redirect', m[0], i, m.end()
            i = m.end()
            continue
        op = next((o for o in OPERATORS if text.startswith(o, i)), None)
        if op:
            yield 'op', op, i, i + len(op)
            i += len(op)
            if op == '\n':
                for end, dash in pending:
                    start = i
                    while i < n:
                        j = text.find('\n', i)
                        j = n if j < 0 else j
                        line = text[i:j]
                        if (line.lstrip('\t') if dash else line) == end:
                            break
                        i = min(j + 1, n)
                        if j == n:
                            break
                    yield 'heredoc', text[start:i], start, i
                    j = text.find('\n', i)
                    i = n if j < 0 else j
                pending = []
            continue
        start = i
        i = skip_word(text, i)
        yield 'word', text[start:i], start, i


def skip_word(text, i):
    n = len(text)
    while i < n:
        c = text[i]
        if c == '\\':
            i += 2
        elif c == "'":
            j = text.find("'", i + 1)
            i = n if j < 0 else j + 1
        elif c == '"':
            i += 1
            while i < n and text[i] != '"':
                if text[i] == '\\':
                    i += 2
                elif text.startswith('$(', i):
                    i = skip_group(text, i + 1)
                else:
                    i += 1
            i += 1
        elif text.startswith('$(', i) or text.startswith('<(', i):
            i = skip_group(text, i + 1)
        elif c == '`':
            j = text.find('`', i + 1)
            i = n if j < 0 else j + 1
        elif c in ' \t\n;|&()<>':
            break
        else:
            i += 1
    return min(i, n)


def skip_group(text, i):
    """i is at '('. Return the position after the matching ')'."""
    depth = 0
    while i < len(text):
        c = text[i]
        if c in '\'"':
            i = skip_word(text, i)
            continue
        depth += (c == '(') - (c == ')')
        i += 1
        if depth == 0:
            break
    return i


def unquote(raw):
    """The literal value, and whether unquoted glob or brace characters remain active."""
    out, active, i = [], False, 0
    while i < len(raw):
        c = raw[i]
        if c == '\\' and i + 1 < len(raw):
            out.append(raw[i + 1]); i += 2
        elif c in '\'"':
            j = i + 1
            while j < len(raw) and raw[j] != c:
                j += 2 if c == '"' and raw[j] == '\\' else 1
            out.append(raw[i + 1:j]); i = j + 1
        else:
            active = active or c in '*?[{'
            out.append(c); i += 1
    return ''.join(out), active


def braces(word):
    m = re.search(r'\{([^{}]*,[^{}]*)\}', word)
    if not m:
        return [word]
    return [w for part in m[1].split(',') for w in braces(word[:m.start()] + part + word[m.end():])]


def glob_match(pattern, path):
    """Shell-like: * and ? do not cross a slash and do not match a leading dot."""
    out = ''
    for part in re.split(r'(\*\*|\*|\?|\[[^\]]+\]|/)', pattern):
        out += {'**': '[^/]*', '*': '[^/]*', '?': '[^/]'}.get(part, part if part.startswith('[') else re.escape(part))
    names = zip(pattern.split('/'), path.split('/'))
    return re.fullmatch(out, path) is not None and not any(b.startswith('.') and not a.startswith('.') for a, b in names)


def commands(text, cwd='/work', offset=0):
    """Simple commands in order: words with positions, redirect targets, start directory, joining operator."""
    found, stack, current, joined, expect = [], [], None, None, None

    def close():
        nonlocal current, cwd
        if current and (current['words'] or current['writes']):
            found.append(current)
            values = [w['value'] for w in current['words']]
            if values and values[0] in ('cd', 'pushd'):
                target = values[1] if len(values) > 1 else '/tmp'
                cwd = posixpath.normpath(posixpath.join(cwd, target)) if '$' not in target else '?'
        current = None

    for kind, raw, start, end in lex(text):
        if kind == 'op':
            close()
            if raw == '(':
                stack.append(cwd)
            elif raw == ')' and stack:
                cwd = stack.pop()
            joined, expect = raw, None
            continue
        if current is None:
            current = {'words': [], 'writes': [], 'reads': [], 'cwd': cwd, 'after': joined, 'heredoc': ''}
        if kind == 'heredoc':
            (found[-1] if found and not current['words'] else current)['heredoc'] += raw
            continue
        if kind == 'redirect':
            expect = None if '&' in raw else 'reads' if raw.lstrip('0123456789').startswith('<') else 'writes'
            continue
        value, active = unquote(raw)
        word = {'raw': raw, 'value': value, 'glob': active, 'start': start + offset, 'end': end + offset}
        if expect:
            current[expect].append(word)
            expect = None
        elif raw in ('{', '}', 'then', 'do', 'else', 'fi', 'done', '!', 'if', 'while', 'until', 'elif') and not current['words']:
            continue
        else:
            current['words'].append(word)
        for m in re.finditer(r'\$\(', raw):
            if raw.startswith("'"):
                break
            stop = skip_group(raw, m.start() + 1)
            found += commands(raw[m.end():stop - 1], cwd, offset + start + m.end())
    close()
    return found
