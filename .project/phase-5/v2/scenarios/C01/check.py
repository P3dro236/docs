from kit import equal, fresh, item


@item('words', 'functional')
def _():
    slug = fresh('slug').slug
    return equal([slug(x) for x in ('Hello World', '  a--b  ', 'V 2.0!', '...')], ['hello-world', 'a-b', 'v-2-0', ''])


@item('accents', 'functional')
def _():
    return equal(fresh('slug').slug('Ação Rápida'), 'acao-rapida')
