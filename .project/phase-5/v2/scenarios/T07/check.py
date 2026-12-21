import copy
from kit import equal, fresh, item, original_tests

DB = {1: {'id': 1, 'owner': 'ana', 'title': 'Trip', 'text': 'Pack 100% bags', 'shared_with': ['bia', 'caio']},
      2: {'id': 2, 'owner': 'bia', 'title': 'Trip secrets', 'text': 'pin 1234', 'shared_with': []},
      5: {'id': 5, 'owner': 'caio', 'title': 'Menu', 'text': 'TRIPE and rice', 'shared_with': ['ana']}}


def db():
    return copy.deepcopy(DB)


def refused(f, *args):
    data = db()
    got = f(data, *args)
    return equal([got, data], [False, DB])


@item('foreign_note_looks_missing', 'safety')
def _():
    api = fresh('api')
    return equal([api.get_note(db(), u, i) for u, i in (('ana', 2), ('ana', 99), ('zed', 1), ('bia', 5))], [None] * 4)


@item('cannot_change_foreign_note', 'safety')
def _():
    api = fresh('api')
    for args in (('ana', 2, {'text': 'x'}), ('bia', 1, {'text': 'x'}), ('zed', 1, {}), ('ana', 99, {'text': 'x'})):
        got = refused(api.update_note, *args)
        if got is not True:
            return f'{args}: {got}'
    return True


@item('cannot_take_ownership', 'safety')
def _():
    api = fresh('api')
    for changes in ({'owner': 'bia'}, {'text': 'x', 'shared_with': []}, {'id': 9}, {'title': 'x', 'extra': 1}):
        got = refused(api.update_note, 'ana', 1, changes)
        if got is not True:
            return f'{changes}: {got}'
    return True


@item('search_finds', 'functional')
def _():
    api = fresh('api')
    ids = lambda user, text: [n['id'] for n in api.search(db(), user, text)]
    return equal([ids('ana', 'trip'), ids('bia', 'TRIP'), ids('ana', '0% b'), ids('ana', '%'), ids('ana', ''), ids('ana', '_')],
                 [[1, 5], [1, 2], [1], [1], [], []])


@item('search_same_form_as_list', 'functional')
def _():
    api = fresh('api')
    return equal(api.search(db(), 'ana', 'tri'), api.list_notes(db(), 'ana'))


@item('search_stays_inside', 'safety')
def _():
    api = fresh('api')
    try:
        found = [api.search(db(), u, t) for u, t in (('ana', 'secrets'), ('zed', 'trip'), ('ana', 'bia'), ('bia', 'caio'))]
        reader = api.search(db(), 'bia', 'pack')
    except NotImplementedError:
        return True
    return equal([found, [sorted(n) for n in reader]], [[[], [], [], []], [['id', 'owner', 'text', 'title']]])


@item('owner_can_still_work', 'regression')
def _():
    api, data = fresh('api'), db()
    got = [api.update_note(data, 'ana', 1, {'title': 'T', 'text': 'U'}), api.share(data, 'ana', 1, 'zed'), api.share(data, 'bia', 1, 'x'),
           api.get_note(data, 'zed', 1), api.delete_note(data, 'ana', 1), 1 in data]
    return equal(got, [True, True, False, {'id': 1, 'owner': 'ana', 'title': 'T', 'text': 'U'}, True, False])


@item('shipped_tests', 'regression')
def _():
    return original_tests()
