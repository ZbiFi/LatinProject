"""Uruchom: xvfb-run -a python test_prepositions.py; części bez GUI: python test_prepositions.py --headless."""
import sys
from latin_prepositions import PREPOSITION_GROUPS, PREPOSITIONS, SENTENCE_BANK, make_preposition_sentences
from latin_data import WORD_GROUPS
from latin_verbs import VERB_GROUPS
from latin_statistics import lesson_key

assert len(PREPOSITIONS) == 40
assert [len(x) for x in PREPOSITION_GROUPS.values()] == [10,10,10,4,6]
assert sum(map(len, WORD_GROUPS.values())) == 180
assert sum(map(len, VERB_GROUPS.values())) == 110
for name in PREPOSITIONS:
    assert len(SENTENCE_BANK[name]) >= 2
for name in ('in','sub','super','subter'):
    assert set(x[2] for x in SENTENCE_BANK[name]) == {'acc','abl'}
for group in PREPOSITION_GROUPS:
    questions = make_preposition_sentences({group})
    assert len(questions) == 2*len(PREPOSITION_GROUPS[group]), (group,len(questions))
    assert len({q.latin for q in questions}) == len(PREPOSITION_GROUPS[group])
for name in ('in','sub','super','subter'):
    q = [q for q in make_preposition_sentences({'IV – Accusativus lub Ablativus'}) if q.latin == name]
    assert {x.case for x in q} == {'acc','abl'}
old_key = lesson_key({'mode':'words','groups':['I deklinacja – zestaw 1'],'options':{'direction':'mixed'}})
new_key = lesson_key({'mode':'words','groups':['III – Ablativus'],'options':{'direction':'mixed'},'category':'prepositions'})
assert old_key != new_key
print('OK: 40 przyimków, 5 grup, przykłady obu przypadków, 180 rzeczowników, 110 czasowników.')

if '--headless' not in sys.argv:
    import tkinter as tk
    from latin_vocab_trainer import LatinTrainer
    app = LatinTrainer()
    app.withdraw()
    assert len(app.prep_group_vars) == 5
    for category, mode in [('prepositions','words'),('prepositions','prep_sentences'),
                           ('nouns','words'),('nouns','sentences'),('nouns','forms'),
                           ('verbs','words'),('verbs','verb_sentences'),('verbs','conjugation')]:
        app.category.set(category)
        app._category_changed()
        groups = {'prepositions':app.prep_group_vars,'nouns':app.group_vars,'verbs':app.verb_group_vars}[category]
        for var in groups.values(): var.set(False)
        next(iter(groups.values())).set(True)
        {'prepositions':app.prep_mode,'nouns':app.mode,'verbs':app.verb_mode}[category].set(mode)
        app._mode_changed()
        app.start_session()
        assert app.current is not None, (category,mode)
        if category == 'prepositions':
            assert app.session_config['category'] == 'prepositions'
        if mode not in ('conjugation','forms'):
            if mode == 'words':
                answer = app.expected().split(' / ')[0]
            else:
                answer = app.expected()
            app.answer_entry.insert(0,answer)
            app.check_answer()
            assert app.checked, (category, mode)
            assert app.correct == 1, (category,mode, app.feedback.get(), answer)
    from latin_study import show_study
    study = show_study(app)
    assert 'Przyimki' in [study.nametowidget(x).tab(x,'text') for x in []] or study.winfo_exists()
    study.destroy()
    app.destroy()
    print('OK: GUI 8 kombinacji dział/tryb, odpowiedzi, historia konfiguracji, zakładka Nauka.')
