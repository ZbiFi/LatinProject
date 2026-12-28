"""Generator zdań: kontekst i zgodność z rzeczownikiem, bez mieszania rodzajów.

Łaciński rzeczownik jest już odmieniony. Uczeń wpisuje tylko przymiotnik.
Polskie rzeczowniki korzystają z głównego leksykonu; dodatkowe formy i
polski rodzaj są jawne (łaciński liber to po polsku żeńska książka).
"""
from dataclasses import dataclass
from functools import lru_cache
import random
from latin_practice import NOUNS, decline
from latin_adjectives import (ADJECTIVES, decline_adjective, adjective_forms,
                              glosses, normalize)

POLISH_GENDER_OVERRIDE = {'liber':'f','lingua':'m','consilium':'m','donum':'m',
    'flumen':'f','iter':'f','saxum':'m','silva':'m','templum':'f'}
PL_LOC = {'amica':'przyjaciółkach','amicus':'przyjaciołach','animal':'zwierzętach',
    'poeta':'poetach','nauta':'żeglarzach',
    'cibus':'pokarmach','consilium':'planach','corona':'koronach','donum':'darach',
    'equus':'koniach','femina':'kobietach','flumen':'rzekach','gladius':'mieczach',
    'granum':'ziarnach','hortus':'ogrodach','iter':'podróżach','liber':'książkach',
    'lingua':'językach','magister':'nauczycielach','magistra':'nauczycielkach',
    'mare':'morzach','miles':'żołnierzach','murus':'murach','oppidum':'miasteczkach',
    'opus':'dziełach','puella':'dziewczętach','puer':'chłopcach','rex':'królach',
    'rosa':'różach','sagitta':'strzałach','saxum':'kamieniach','servus':'niewolnikach',
    'silva':'lasach','templum':'świątyniach','terra':'ziemiach','turris':'wieżach',
    'ventus':'wiatrach','verbum':'słowach','via':'drogach','villa':'willach'}
PL_DAT = {
    'equus':('koniowi','koniom'), 'animal':('zwierzęciu','zwierzętom'),
    'consilium':('planowi','planom'), 'templum':('świątyni','świątyniom'),
}
PL_GEN = {'cibus':'pokarmów','corona':'koron','granum':'ziaren',
          'sagitta':'strzał','saxum':'kamieni'}

def polish_noun(noun, case, number):
    if number == 'sg':
        index = {'nom':0,'acc':1,'gen':2,'abl':3}.get(case)
        return noun.forms[index] if index is not None else noun.extra_forms.get(case+'_sg',PL_DAT.get(noun.latin,(None,None))[0] if case=='dat' else None)
    if case in ('nom','acc'):
        return noun.forms[4 if case=='nom' else 5]
    if case == 'abl': return PL_LOC.get(noun.latin)
    if case == 'gen': return noun.extra_forms.get('gen_pl', PL_GEN.get(noun.latin))
    return noun.extra_forms.get(case+'_pl',PL_DAT.get(noun.latin,(None,None))[1] if case=='dat' else None)

def polish_adjective(adj, noun, case, number):
    """Obsługiwane klasy polskich przymiotników -y i -ki/-gi.
    Męskoosobowy mianownik lm. zadeklarowany w leksykonie."""
    base = adj.polish.split(';')[0].strip()
    if not base.endswith(('y','ki','gi')):
        raise ValueError(f'Nieobsługiwany polski wzorzec: {base}')
    gender = POLISH_GENDER_OVERRIDE.get(noun.latin,noun.gender)
    personal = noun.kind == 'person' and gender == 'm'
    animate = personal or noun.latin == 'equus'
    stem = base[:-1]
    soft = base.endswith(('ki','gi'))
    # -ki/-gi ma -a, ale -ie, -iego, -iemu, -im.
    nom_f = stem+'a'
    nom_n = stem+('ie' if soft else 'e')
    gen = stem+('iego' if soft else 'ego')
    dat = stem+('iemu' if soft else 'emu')
    loc = base+'m'
    if number == 'pl':
        if case in ('gen','abl') or (case=='acc' and personal):
            return base+'ch'
        if case=='dat': return base+'m'
        if personal: return adj.polish_personal_plural
        return nom_n
    if gender == 'f':
        return {'nom':nom_f,'voc':nom_f,'acc':stem+'ą',
                'gen':stem+('iej' if soft else 'ej'),
                'dat':stem+('iej' if soft else 'ej'),
                'abl':stem+('iej' if soft else 'ej')}[case]
    if case == 'gen' or (case=='acc' and gender=='m' and animate): return gen
    if case == 'dat': return dat
    if case == 'abl': return loc
    return base if gender=='m' else nom_n

@dataclass(frozen=True)
class AdjectiveQuestion:
    latin: str
    noun: str
    case: str
    number: str
    gender: str
    sentence: str
    polish_sentence: str
    polish_hint: str
    expected: str
    group: str

# {phrase}: luka + odmieniony rzeczownik; w polskim odmieniony
# przymiotnik + rzeczownik. Szyk Latin jest świadomie różnicowany.
# Wzory ogólne dla rzeczowników wszelkiego rodzaju, dodatkowe dla osób.
GENERAL = {
    ('nom','sg'): [
        ('In fabula {phrase} apparet.','W opowieści pojawia się {phrase}.'),
        ('{phrase} in libro apparet.','{phrase} pojawia się w książce.'),
    ],
    ('nom','pl'): [
        ('In fabula {phrase} apparent.','W opowieści pojawiają się {phrase}.'),
        ('{phrase} in libro apparent.','{phrase} pojawiają się w książce.'),
    ],
    ('gen','sg'): [
        ('Auctor descriptionem {phrase} scribit.','Autor pisze opis {phrase}.'),
        ('Magister descriptionem {phrase} legit.','Nauczyciel czyta opis {phrase}.'),
    ],
    ('gen','pl'): [
        ('Auctor descriptiones {phrase} scribit.','Autor pisze opisy {phrase}.'),
        ('Magister descriptiones {phrase} legit.','Nauczyciel czyta opisy {phrase}.'),
    ],
    ('acc','sg'): [
        ('Auctor {phrase} describit.','Autor opisuje {phrase}.'),
        ('Poeta {phrase} memorat.','Poeta wspomina {phrase}.'),
        ('Discipulus {phrase} in libro reperit.','Uczeń odnajduje {phrase} w książce.'),
    ],
    ('acc','pl'): [
        ('Auctor {phrase} describit.','Autor opisuje {phrase}.'),
        ('Poeta {phrase} memorat.','Poeta wspomina {phrase}.'),
        ('Discipulus {phrase} in libro reperit.','Uczeń odnajduje {phrase} w książce.'),
    ],
    ('abl','sg'): [
        ('Poeta de {phrase} scribit.','Poeta pisze o {phrase}.'),
        ('Cum amico de {phrase} colloquor.','Rozmawiam z przyjacielem o {phrase}.'),
        ('Magister de {phrase} narrat.','Nauczyciel opowiada o {phrase}.'),
    ],
    ('abl','pl'): [
        ('Poeta de {phrase} scribit.','Poeta pisze o {phrase}.'),
        ('Cum amico de {phrase} colloquor.','Rozmawiam z przyjacielem o {phrase}.'),
        ('Magister de {phrase} narrat.','Nauczyciel opowiada o {phrase}.'),
    ],
}
PERSON = {
    ('nom','sg'): [('Hodie {phrase} advenit.','Dzisiaj przybywa {phrase}.'),
                    ('{phrase} in foro ambulat.','{phrase} spaceruje po forum.')],
    ('nom','pl'): [('Hodie {phrase} adveniunt.','Dzisiaj przybywają {phrase}.'),
                    ('{phrase} in foro ambulant.','{phrase} spacerują po forum.')],
    ('gen','sg'): [('Vox {phrase} auditur.','Słychać głos {phrase}.')],
    ('gen','pl'): [('Voces {phrase} audiuntur.','Słychać głosy {phrase}.')],
    ('dat','sg'): [('Poeta {phrase} donum dat.','Poeta daje {phrase} prezent.'),
                    ('Magister {phrase} fabulam narrat.','Nauczyciel opowiada {phrase} historię.')],
    ('dat','pl'): [('Poeta {phrase} dona dat.','Poeta daje {phrase} prezenty.'),
                    ('Magister {phrase} fabulam narrat.','Nauczyciel opowiada {phrase} historię.')],
    ('acc','sg'): [('In foro {phrase} saluto.','Na forum pozdrawiam {phrase}.')],
    ('acc','pl'): [('In foro {phrase} saluto.','Na forum pozdrawiam {phrase}.')],
    ('voc','sg'): [('{phrase}, audi me!','{phrase}, posłuchaj mnie!'),
                    ('{phrase}, ad me veni!','{phrase}, przyjdź do mnie!')],
    ('voc','pl'): [('{phrase}, audite me!','{phrase}, posłuchajcie mnie!'),
                    ('{phrase}, ad me venite!','{phrase}, przyjdźcie do mnie!')],
}
# Naturalne konteksty dodatkowe, zależne od konkretnego rzeczownika.
SPECIAL = {
    'gladius': {('acc','sg'):[('Miles {phrase} portat.','Żołnierz niesie {phrase}.')]},
    'via': {('acc','sg'):[('Mercator {phrase} eligit.','Kupiec wybiera {phrase}.')]},
    'liber': {('acc','sg'):[('Discipulus {phrase} legit.','Uczeń czyta {phrase}.')],('acc','pl'):[('Discipuli {phrase} legunt.','Uczniowie czytają {phrase}.')]},
    'villa': {('acc','sg'):[('Puer {phrase} spectat.','Chłopiec ogląda {phrase}.')]},
    'equus': {('acc','sg'):[('Miles {phrase} videt.','Żołnierz widzi {phrase}.')]},
    'templum': {('acc','sg'):[('Cives {phrase} aedificant.','Obywatele budują {phrase}.')]},
    'iter': {('acc','sg'):[('Nauta {phrase} facit.','Żeglarz odbywa {phrase}.')]},
    'consilium': {('acc','sg'):[('Rex {phrase} probat.','Król zatwierdza {phrase}.')]},
    'donum': {('acc','sg'):[('Mater {phrase} filiae dat.','Matka daje córce {phrase}.')]},
    'opus': {('acc','sg'):[('Artifex {phrase} perficit.','Rzemieślnik kończy {phrase}.')]},
    'verbum': {('acc','sg'):[('Puer {phrase} scribit.','Chłopiec zapisuje {phrase}.')]},
    'aqua': {('acc','sg'):[('Nauta {phrase} bibit.','Żeglarz pije {phrase}.')]},
}
# Dodatkowe konteksty dla klas rzeczowników: dobór semantyczny.
def add_special(names, case, number, latin, polish):
    for name in names.split():
        SPECIAL.setdefault(name,{}).setdefault((case,number),[]).append((latin,polish))

for number in ('sg','pl'):
    add_special('villa templum oppidum hortus', 'abl',number,
                'Milites in {phrase} manent.','Żołnierze pozostają w {phrase}.')
    # ad + Acc. wymagałoby polskiego Gen. zamiast Acc.; używamy przekładu z biernikiem.
    add_special('villa templum oppidum hortus','acc',number,
                'Mercator {phrase} visitat.','Kupiec odwiedza {phrase}.')
    add_special('equus animal','dat',number,
                'Agricola {phrase} cibum dat.','Rolnik daje {phrase} pożywienie.')
    add_special('consilium','dat',number,
                'Rex {phrase} favet.','Król sprzyja {phrase}.')
    add_special('templum','dat',number,
                'Rex dona {phrase} dat.','Król przekazuje dary {phrase}.')
    add_special('equus animal','acc',number,
                'Agricola {phrase} nutrit.','Rolnik karmi {phrase}.')
    add_special('liber gladius corona donum sagitta saxum granum','acc',number,
                'Servus {phrase} in mensa ponit.','Niewolnik kładzie {phrase} na stole.')
    add_special('liber gladius corona donum','acc',number,
                'Rex {phrase} accipit.','Król otrzymuje {phrase}.')
    add_special('via', 'abl',number,
                'Mercator de {phrase} cogitat.','Kupiec myśli o {phrase}.')
    add_special('silva mare flumen','abl',number,
                'Viator de {phrase} narrat.','Podróżnik opowiada o {phrase}.')

add_special('murus turris','acc','sg','Cives {phrase} aedificant.','Obywatele budują {phrase}.')
add_special('gladius','acc','pl','Milites {phrase} portant.','Żołnierze niosą {phrase}.')
add_special('verbum','acc','pl','Discipulus {phrase} discit.','Uczeń poznaje {phrase}.')
add_special('miles puer amicus servus','nom','sg','{phrase} per forum currit.','{phrase} biegnie przez forum.')
add_special('miles puer amicus servus','nom','pl','{phrase} per forum currunt.','{phrase} biegną przez forum.')
add_special('puella femina amica magistra','nom','sg','{phrase} ad villam venit.','{phrase} przychodzi do willi.')
add_special('puella femina amica magistra','nom','pl','{phrase} ad villam veniunt.','{phrase} przychodzą do willi.')

# Nie odmieniamy sztucznie przypadków niepodanych w leksykonie.
@lru_cache(maxsize=None)
def candidate_adjective_questions(lemma):
    adj = ADJECTIVES[lemma]
    result = []
    for name in adj.nouns:
        noun = NOUNS[name]
        for number in ('sg','pl'):
            if number=='pl' and noun.forms[4] is None: continue
            for case in ('nom','gen','dat','acc','abl','voc'):
                word = polish_noun(noun,case,number)
                if word is None: continue
                patterns = list(GENERAL.get((case,number),()))
                if noun.kind=='person': patterns += PERSON.get((case,number),())
                patterns += SPECIAL.get(name,{}).get((case,number),())
                if not patterns: continue
                form = decline_adjective(adj,case,number,noun.gender)
                polish_form = polish_adjective(adj,noun,case,number)
                noun_form = decline(noun,case,number)
                for pattern in patterns:
                    la,pl = pattern
                    if noun.latin=='liber' and 'in libro reperit' in la: continue
                    # Przymiotnik raz za, raz przed rzeczownikiem (rozstrzygnięte
                    # deterministycznie, żeby zachować identyczne pytanie w powtórce).
                    phrase = noun_form+' ____' if len(la)%2 else '____ '+noun_form
                    latin_sentence = la.format(phrase=phrase)
                    polish_sentence = pl.format(phrase=polish_form+' '+word)
                    polish_sentence = polish_sentence[0].upper()+polish_sentence[1:]
                    if latin_sentence[0].islower():
                        latin_sentence = latin_sentence[0].upper()+latin_sentence[1:]
                    result.append(AdjectiveQuestion(adj.latin,name,case,number,noun.gender,
                        latin_sentence,polish_sentence,polish_form,form,adj.group))
    return tuple(result)

def make_adjective_questions(groups,per_adjective=2):
    """Losuje różne przypadki na hasło, preferuje równowagę liczb/rodzajów."""
    from collections import Counter
    result=[]
    cases, genders, numbers=Counter(),Counter(),Counter()
    words=[a for a in ADJECTIVES.values() if a.group in groups]
    random.shuffle(words)
    for a in words:
        candidates=list(candidate_adjective_questions(a.latin))
        picked_cases=set()
        for _ in range(min(per_adjective,len({q.case for q in candidates}))):
            pool=[q for q in candidates if q.case not in picked_cases]
            counts=Counter((q.case,q.number,q.gender) for q in pool)
            weights=[1/((1+cases[q.case])*(1+numbers[q.number])*(1+genders[q.gender])*counts[(q.case,q.number,q.gender)]) for q in pool]
            q=random.choices(pool,weights=weights,k=1)[0]
            picked_cases.add(q.case)
            cases[q.case]+=1; genders[q.gender]+=1; numbers[q.number]+=1
            result.append(q)
    random.shuffle(result)
    return result

# Bliskoznaczność w zdaniu dopuszczona wyłącznie w poniższych kontekstach.
CONTEXT_ALTERNATIVES = {
    ('sacer','sanctus'): ('templum',), # świątynia święta / poświęcona
}

def sentence_answers(q):
    target=ADJECTIVES[q.latin]
    accepted={}
    for pair,nouns in CONTEXT_ALTERNATIVES.items():
        if target.latin in pair and q.noun in nouns:
            other=ADJECTIVES[next(x for x in pair if x!=target.latin)]
            for form in adjective_forms(other,q.case,q.number,q.gender):
                accepted[form]=other
    for form in adjective_forms(target,q.case,q.number,q.gender):
        accepted[form]=target
    return accepted
