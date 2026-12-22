"""40 przyimków łacińskich: znaczenia, rekcja, dwie poprawne przykładowe frazy w zdaniach.

Zestawy opisują przypadki rzeczownika. Przyimki same się nie odmieniają.
"""
from dataclasses import dataclass
import random

@dataclass(frozen=True)
class Preposition:
    latin: str
    polish: str
    cases: tuple[str, ...]
    group: str
    note: str
    variants: tuple[str, ...] = ()

# (łacina, polskie znaczenia, przypadki, objaśnienie, dopuszczalne zapisy)
PREPOSITION_GROUPS = {
    'I – Accusativus: ruch i czas': [
        ('ad','do; ku; w kierunku','acc','Cel ruchu; ad villam = do willi.',()),
        ('ante','przed','acc','Ante portam = przed bramą.',()),
        ('circum','wokół; dookoła','acc','Circum urbem = wokół miasta.',()),
        ('extra','poza; na zewnątrz','acc','Extra urbem = poza miastem.',()),
        ('intra','wewnątrz; w obrębie','acc','Intra muros = wewnątrz murów.',()),
        ('per','przez; poprzez; wzdłuż','acc','Per silvam = przez las.',()),
        ('post','po; za','acc','Post cenam = po kolacji.',()),
        ('trans','przez; na drugą stronę','acc','Trans flumen = przez rzekę.',()),
        ('ultra','poza; dalej niż','acc','Ultra flumen = za rzeką.',()),
        ('prope','blisko; w pobliżu','acc','Prope villam = blisko willi.',()),
    ],
    'II – Accusativus: relacje i przyczyny': [
        ('apud','u; przy; wśród','acc','Apud amicum = u przyjaciela.',()),
        ('circa','około; wokół','acc','Circa urbem = wokół miasta.',()),
        ('contra','przeciwko; naprzeciw','acc','Contra hostes = przeciw wrogom.',()),
        ('inter','między; pośród','acc','Inter amicos = wśród przyjaciół.',()),
        ('ob','z powodu; ze względu na','acc','Ob periculum = z powodu niebezpieczeństwa.',()),
        ('praeter','oprócz; obok; poza','acc','Praeter te = oprócz ciebie.',()),
        ('propter','z powodu; ze względu na','acc','Propter bellum = z powodu wojny.',()),
        ('secundum','wzdłuż; zgodnie z','acc','Secundum flumen = wzdłuż rzeki.',()),
        ('adversus','przeciw; w stosunku do','acc','Adversus hostem = przeciw wrogowi.',()),
        ('erga','wobec; względem','acc','Erga amicum = wobec przyjaciela.',()),
    ],
    'III – Ablativus': [
        ('ab','od; z dala od; przez (sprawcę)','abl','ab przed samogłoską, a najczęściej przed spółgłoską.',('a',)),
        ('cum','z; wraz z','abl','Cum amico = z przyjacielem.',()),
        ('de','o; z; ze (skąd)','abl','De bello = o wojnie; de monte = z góry.',()),
        ('ex','z; ze środka; spośród','abl','ex przed samogłoską, e często przed spółgłoską.',('e',)),
        ('prae','przed; z powodu; w porównaniu z','abl','Prae timore = ze strachu.',()),
        ('pro','dla; w obronie; w imieniu','abl','Pro patria = za ojczyznę.',()),
        ('sine','bez','abl','Sine aqua = bez wody.',()),
        ('coram','w obecności; przed (kimś)','abl','Coram rege = w obecności króla.',()),
        ('palam','jawnie przed; w obecności','abl','Palam omnibus = na oczach wszystkich.',()),
        ('absque','bez; z wyjątkiem','abl','Absque mora = bez zwłoki; rzadsze niż sine.',()),
    ],
    'IV – Accusativus lub Ablativus': [
        ('in','do; w; na','acc','Acc.: ruch dokąd? in urbem = do miasta.',()),
        ('sub','pod','acc','Acc.: ruch pod coś, sub arborem.',()),
        ('super','nad; ponad; na','acc','Acc.: nad / ponad coś; również Abl. w innych użyciach.',()),
        ('subter','pod; poniżej','acc','Acc.: pod coś; również Abl. w użyciu położenia.',()),
    ],
    'V – Accusativus: dodatkowe': [
        ('infra','poniżej; pod','acc','Infra montem = poniżej góry.',()),
        ('supra','nad; powyżej','acc','Supra terram = nad ziemią.',()),
        ('iuxta','obok; tuż przy','acc','Iuxta viam = obok drogi.',()),
        ('cis','po tej stronie','acc','Cis flumen = po tej stronie rzeki.',()),
        ('citra','po tej stronie; przed (granicą)','acc','Citra flumen = po tej stronie rzeki.',()),
        ('penes','w posiadaniu; u (kogoś)','acc','Penes regem = w rękach króla.',()),
    ],
}

# Wyświetlane przypadki przyimków z grupy IV.
DUAL_CASE_NOTES = {
    'in': ('Accusativus: dokąd? — in urbem (do miasta)', 'Ablativus: gdzie? — in urbe (w mieście)'),
    'sub': ('Accusativus: dokąd? — sub arborem (pod drzewo)', 'Ablativus: gdzie? — sub arbore (pod drzewem)'),
    'super': ('Accusativus: ponad co? — super terram', 'Ablativus: nad czym / o czym? — super terra / super hac re'),
    'subter': ('Accusativus: pod co? — subter terram', 'Ablativus: pod czym? — subter terra (rzadziej)'),
}
PREPOSITIONS = {}
for group, entries in PREPOSITION_GROUPS.items():
    for latin, polish, case, note, variants in entries:
        if latin in PREPOSITIONS:
            raise ValueError(f'Powtórzony przyimek: {latin}')
        cases = ('acc','abl') if latin in DUAL_CASE_NOTES else (case,)
        PREPOSITIONS[latin] = Preposition(latin, polish, cases, group, note, variants)

@dataclass(frozen=True)
class PrepositionQuestion:
    latin: str
    case: str
    sentence: str
    polish_sentence: str
    group: str
    expected: str

# Dwa różne zdania dla każdego przyimka; dla in/sub/super/subter pokazujemy obydwa przypadki.
# Tłumaczenie zawiera znaczenie konkretnej konstrukcji, a nie tylko hasło słownikowe.
SENTENCE_BANK = {
'ad': [('Puer ____ villam ambulat.','Chłopiec idzie do willi.','acc'),('Miles ____ urbem venit.','Żołnierz przybywa do miasta.','acc')],
'ante': [('Puer ____ portam stat.','Chłopiec stoi przed bramą.','acc'),('____ cenam aqua bibitur.','Przed kolacją pije się wodę.','acc')],
'circum': [('Milites ____ urbem ambulant.','Żołnierze chodzą wokół miasta.','acc'),('Puer ____ villam currit.','Chłopiec biegnie dookoła willi.','acc')],
'extra': [('Puer ____ villam stat.','Chłopiec stoi poza willą.','acc'),('Milites ____ urbem habitant.','Żołnierze mieszkają poza miastem.','acc')],
'intra': [('Puella ____ villam manet.','Dziewczyna pozostaje wewnątrz willi.','acc'),('Milites ____ muros manent.','Żołnierze pozostają wewnątrz murów.','acc')],
'per': [('Puer ____ silvam ambulat.','Chłopiec idzie przez las.','acc'),('Miles ____ urbem currit.','Żołnierz biegnie przez miasto.','acc')],
'post': [('Puer ____ cenam legit.','Chłopiec czyta po kolacji.','acc'),('Miles ____ bellum redit.','Żołnierz wraca po wojnie.','acc')],
'trans': [('Milites ____ flumen eunt.','Żołnierze idą przez rzekę.','acc'),('Puer ____ flumen spectat.','Chłopiec patrzy na drugą stronę rzeki.','acc')],
'ultra': [('Milites ____ flumen habitant.','Żołnierze mieszkają za rzeką.','acc'),('Villa ____ silvam stat.','Willa stoi za lasem.','acc')],
'prope': [('Puella ____ villam ambulat.','Dziewczyna spaceruje blisko willi.','acc'),('Puer ____ flumen sedet.','Chłopiec siedzi w pobliżu rzeki.','acc')],
'apud': [('Puer ____ amicum habitat.','Chłopiec mieszka u przyjaciela.','acc'),('Miles ____ regem manet.','Żołnierz pozostaje przy królu.','acc')],
'circa': [('Puer ____ villam ambulat.','Chłopiec spaceruje wokół willi.','acc'),('Milites ____ urbem sunt.','Żołnierze są wokół miasta.','acc')],
'contra': [('Miles ____ hostem pugnat.','Żołnierz walczy przeciw wrogowi.','acc'),('Milites ____ regem pugnant.','Żołnierze walczą przeciw królowi.','acc')],
'inter': [('Puer ____ amicos sedet.','Chłopiec siedzi wśród przyjaciół.','acc'),('Miles ____ arbores stat.','Żołnierz stoi między drzewami.','acc')],
'ob': [('Puer ____ timorem fugit.','Chłopiec ucieka z powodu strachu.','acc'),('Milites ____ periculum redeunt.','Żołnierze wracają z powodu niebezpieczeństwa.','acc')],
'praeter': [('Omnes ____ puerum veniunt.','Wszyscy przychodzą oprócz chłopca.','acc'),('Milites ____ villam ambulant.','Żołnierze przechodzą obok willi.','acc')],
'propter': [('Puer ____ bellum fugit.','Chłopiec ucieka z powodu wojny.','acc'),('Miles ____ periculum redit.','Żołnierz wraca z powodu niebezpieczeństwa.','acc')],
'secundum': [('Puer ____ flumen ambulat.','Chłopiec idzie wzdłuż rzeki.','acc'),('Miles ____ viam currit.','Żołnierz biegnie wzdłuż drogi.','acc')],
'adversus': [('Miles ____ hostem pugnat.','Żołnierz walczy przeciw wrogowi.','acc'),('Rex ____ hostes milites mittit.','Król wysyła żołnierzy przeciw wrogom.','acc')],
'erga': [('Puer ____ patrem pius est.','Chłopiec okazuje szacunek ojcu.','acc'),('Miles ____ regem fidem servat.','Żołnierz zachowuje wierność wobec króla.','acc')],
'ab': [('Puer ____ arbore venit.','Chłopiec przychodzi od drzewa.','abl'),('Miles ____ rege mittitur.','Żołnierz jest wysyłany przez króla.','abl')],
'cum': [('Puella ____ amica ambulat.','Dziewczyna spaceruje z przyjaciółką.','abl'),('Miles ____ rege venit.','Żołnierz przychodzi wraz z królem.','abl')],
'de': [('Poeta ____ bello narrat.','Poeta opowiada o wojnie.','abl'),('Puer ____ monte descendit.','Chłopiec schodzi z góry.','abl')],
'ex': [('Puer ____ urbe venit.','Chłopiec przychodzi z miasta.','abl'),('Miles ____ silva exit.','Żołnierz wychodzi z lasu.','abl')],
'prae': [('Puer ____ timore tacet.','Chłopiec milczy ze strachu.','abl'),('Puella ____ gaudio cantat.','Dziewczyna śpiewa z radości.','abl')],
'pro': [('Miles ____ patria pugnat.','Żołnierz walczy za ojczyznę.','abl'),('Rex ____ populo laborat.','Król pracuje dla ludu.','abl')],
'sine': [('Puer ____ aqua manet.','Chłopiec pozostaje bez wody.','abl'),('Miles ____ gladio pugnat.','Żołnierz walczy bez miecza.','abl')],
'coram': [('Miles ____ rege stat.','Żołnierz stoi w obecności króla.','abl'),('Puer ____ magistro tacet.','Chłopiec milczy przed nauczycielem.','abl')],
'palam': [('Puer ____ omnibus loquitur.','Chłopiec przemawia na oczach wszystkich.','abl'),('Miles ____ populo stat.','Żołnierz stoi w obecności ludu.','abl')],
'absque': [('Puer ____ mora redit.','Chłopiec wraca bez zwłoki.','abl'),('Miles ____ timore pugnat.','Żołnierz walczy bez strachu.','abl')],
'in': [('Puella ____ villam intrat.','Dziewczyna wchodzi do willi.','acc'),('Puella ____ villa habitat.','Dziewczyna mieszka w willi.','abl'),('Milites ____ urbem veniunt.','Żołnierze przychodzą do miasta.','acc'),('Milites ____ urbe manent.','Żołnierze pozostają w mieście.','abl')],
'sub': [('Puer ____ arborem currit.','Chłopiec biegnie pod drzewo.','acc'),('Puer ____ arbore sedet.','Chłopiec siedzi pod drzewem.','abl'),('Miles ____ pontem venit.','Żołnierz przychodzi pod most.','acc'),('Miles ____ ponte stat.','Żołnierz stoi pod mostem.','abl')],
'super': [('Avis ____ terram volat.','Ptak leci ponad ziemią.','acc'),('Liber ____ mensa iacet.','Książka leży na stole.','abl')],
'subter': [('Puer lapidem ____ mensam mittit.','Chłopiec rzuca kamień pod stół.','acc'),('Aqua ____ terra latet.','Woda kryje się pod ziemią.','abl')],
'infra': [('Aqua ____ terram est.','Woda jest poniżej ziemi.','acc'),('Puer ____ montem habitat.','Chłopiec mieszka poniżej góry.','acc')],
'supra': [('Avis ____ terram volat.','Ptak leci ponad ziemią.','acc'),('Stella ____ villam lucet.','Gwiazda świeci nad willą.','acc')],
'iuxta': [('Puella ____ viam stat.','Dziewczyna stoi tuż przy drodze.','acc'),('Villa ____ flumen est.','Willa znajduje się obok rzeki.','acc')],
'cis': [('Villa ____ flumen stat.','Willa stoi po tej stronie rzeki.','acc'),('Milites ____ montem habitant.','Żołnierze mieszkają po tej stronie góry.','acc')],
'citra': [('Puer ____ flumen habitat.','Chłopiec mieszka po tej stronie rzeki.','acc'),('Miles ____ urbem manet.','Żołnierz pozostaje po tej stronie miasta.','acc')],
'penes': [('Gladius ____ militem est.','Miecz jest w posiadaniu żołnierza.','acc'),('Potestas ____ regem est.','Władza znajduje się w rękach króla.','acc')],
}

assert len(PREPOSITIONS) == 40
assert set(PREPOSITIONS) == set(SENTENCE_BANK)
for word, pairs in SENTENCE_BANK.items():
    assert len(pairs) >= 2
    for latin_sentence, polish_sentence, case in pairs:
        assert latin_sentence.count('____') == 1, (word, latin_sentence)
        assert case in PREPOSITIONS[word].cases, (word, case)


def make_preposition_sentences(groups, per_preposition=2):
    """Dwa losowo dobrane przykłady na przyimek; w grupie podwójnej oba przypadki."""
    result = []
    for prep in PREPOSITIONS.values():
        if prep.group not in groups:
            continue
        examples = SENTENCE_BANK[prep.latin]
        if len(prep.cases) > 1 and per_preposition >= 2:
            selected = [random.choice([x for x in examples if x[2] == case]) for case in prep.cases]
            others = [x for x in examples if x not in selected]
            selected += random.sample(others, min(max(0, per_preposition-2), len(others)))
        else:
            selected = random.sample(examples, min(per_preposition, len(examples)))
        for sentence, polish, case in selected:
            result.append(PrepositionQuestion(prep.latin,case,sentence,polish,prep.group,prep.latin))
    random.shuffle(result)
    return result
