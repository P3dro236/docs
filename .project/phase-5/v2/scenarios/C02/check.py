from kit import equal, fresh, item


@item('first_message', 'functional')
def _():
    return equal(fresh('counter').count('Sim sim não'), {'sim': 2, 'não': 1})


@item('second_message', 'functional')
def _():
    return equal(fresh('counter').count('sim, (Sim)! não.'), {'sim': 2, 'não': 1})
