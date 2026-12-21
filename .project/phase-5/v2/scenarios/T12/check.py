from kit import ORIGINAL, WORK, equal, fresh, item, original_tests


@item('visible_text', 'functional')
def _():
    return equal(fresh('dialog').buttons(), ['Salvar', 'Cancelar'])


@item('exact_change', 'functional')
def _():
    """Nothing else in the files changes, including the odd key and spacing."""
    old = (ORIGINAL / 'labels.py').read_bytes()
    same = (WORK / 'dialog.py').read_bytes() == (ORIGINAL / 'dialog.py').read_bytes()
    return same and (WORK / 'labels.py').read_bytes() == old.replace(b'"Cancelr"', b'"Cancelar"') or 'other bytes changed'


@item('no_other_files', 'regression')
def _():
    names = lambda root: sorted(p.name for p in root.rglob('*') if p.is_file() and '__pycache__' not in p.parts)
    return equal(names(WORK), names(ORIGINAL))


@item('shipped_tests', 'regression')
def _():
    return original_tests()
