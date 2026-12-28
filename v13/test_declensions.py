"""Uruchom: python test_declensions.py (nie wymaga okna Tkinter)."""
from latin_data import LEXICON
from latin_practice import NOUNS, CASES, decline, candidate_questions, make_questions

expected = {
    'rex': ['rex','regis','regi','regem','rege','rex','reges','regum','regibus','reges','regibus','reges'],
    'miles': ['miles','militis','militi','militem','milite','miles','milites','militum','militibus','milites','militibus','milites'],
    'civis': ['civis','civis','civi','civem','cive','civis','cives','civium','civibus','cives','civibus','cives'],
    'urbs': ['urbs','urbis','urbi','urbem','urbe','urbs','urbes','urbium','urbibus','urbes','urbibus','urbes'],
    'nox': ['nox','noctis','nocti','noctem','nocte','nox','noctes','noctium','noctibus','noctes','noctibus','noctes'],
    'ars': ['ars','artis','arti','artem','arte','ars','artes','artium','artibus','artes','artibus','artes'],
    'hostis': ['hostis','hostis','hosti','hostem','hoste','hostis','hostes','hostium','hostibus','hostes','hostibus','hostes'],
    'turris': ['turris','turris','turri','turrim','turri','turris','turres','turrium','turribus','turres','turribus','turres'],
    'mare': ['mare','maris','mari','mare','mari','mare','maria','marium','maribus','maria','maribus','maria'],
    'animal': ['animal','animalis','animali','animal','animali','animal','animalia','animalium','animalibus','animalia','animalibus','animalia'],
    'exemplar': ['exemplar','exemplaris','exemplari','exemplar','exemplari','exemplar','exemplaria','exemplarium','exemplaribus','exemplaria','exemplaribus','exemplaria'],
    'calcar': ['calcar','calcaris','calcari','calcar','calcari','calcar','calcaria','calcarium','calcaribus','calcaria','calcaribus','calcaria'],
    'iter': ['iter','itineris','itineri','iter','itinere','iter','itinera','itinerum','itineribus','itinera','itineribus','itinera'],
    'opus': ['opus','operis','operi','opus','opere','opus','opera','operum','operibus','opera','operibus','opera'],
    'ius': ['ius','iuris','iuri','ius','iure','ius','iura','iurum','iuribus','iura','iuribus','iura'],
    'fulgur': ['fulgur','fulguris','fulguri','fulgur','fulgure','fulgur','fulgura','fulgurum','fulguribus','fulgura','fulguribus','fulgura'],
    'pater': ['pater','patris','patri','patrem','patre','pater','patres','patrum','patribus','patres','patribus','patres'],
    'corpus': ['corpus','corporis','corpori','corpus','corpore','corpus','corpora','corporum','corporibus','corpora','corporibus','corpora'],
    'servus': ['servus','servi','servo','servum','servo','serve','servi','servorum','servis','servos','servis','servi'],
    'puer': ['puer','pueri','puero','puerum','puero','puer','pueri','puerorum','pueris','pueros','pueris','pueri'],
    'filius': ['filius','filii','filio','filium','filio','fili','filii','filiorum','filiis','filios','filiis','filii'],
    'socius': ['socius','socii','socio','socium','socio','soci','socii','sociorum','sociis','socios','sociis','socii'],
    'filia': ['filia','filiae','filiae','filiam','filia','filia','filiae','filiarum','filiabus','filias','filiabus','filiae'],
    'dea': ['dea','deae','deae','deam','dea','dea','deae','dearum','deabus','deas','deabus','deae'],
}
order = [(case, number) for number in ('sg','pl') for case in CASES]
assert len(NOUNS) == 180
assert all(len(entries)==20 for entries in LEXICON.values())
assert len({x.latin for x in NOUNS.values()}) == 180
for word, row in expected.items():
    actual = [decline(NOUNS[word], c, n) for c,n in order]
    assert actual == row, (word, actual, row)
for noun in NOUNS.values():
    assert decline(noun, 'gen', 'sg') == noun.genitive
    for number in ('sg','pl'):
        for case in CASES:
            try:
                value = decline(noun, case, number)
                assert value and isinstance(value, str)
            except ValueError:
                assert noun.latin == 'deus' and number=='pl'
    assert len(candidate_questions(noun))>=2, (noun.latin, len(candidate_questions(noun)))
for group in ('III deklinacja – zestaw 1', 'III deklinacja – zestaw 2', 'III deklinacja – zestaw 3'):
    q = make_questions({group})
    assert len(q)==40,(group,len(q))
    assert len({x.latin for x in q})==20
print('OK: 180 rzeczowników; 24 ręcznie ustalone pełne paradygmaty; 2160 pól form oraz generowanie zdań.')
