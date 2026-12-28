"""Przymiotniki w stopniu równym, bez makronów.

Centralny leksykon: (Nom. m, f, n; temat; wzorzec; polskie znaczenia;
męskoosobowy Nom. pl. po polsku; rzeczowniki do zdań).
Wzorce: 12 = I/II deklinacja, 3i = III i-temat, 3c = III spółgłoskowa.
"""
from dataclasses import dataclass
import random
import re
import unicodedata

GENDERS = ('m', 'f', 'n')
GENDER_LABELS = {'m': 'masculinum [męski]', 'f': 'femininum [żeński]', 'n': 'neutrum [nijaki]'}
CASE_ORDER = ('nom','gen','dat','acc','abl','voc')
NUMBER_ORDER = ('sg','pl')

ADJECTIVE_GROUPS = {
    'I/II deklinacja – zestaw 1': [
        ('bonus','bona','bonum','bon','12','dobry','dobrzy','amicus poeta puella consilium'),
        ('malus','mala','malum','mal','12','zły','źli','servus femina consilium'),
        ('magnus','magna','magnum','magn','12','wielki; duży','wielcy','gladius villa oppidum'),
        ('parvus','parva','parvum','parv','12','mały; niewielki','mali','equus villa animal'),
        ('novus','nova','novum','nov','12','nowy','nowi','liber via templum'),
        ('antiquus','antiqua','antiquum','antiqu','12','starożytny; dawny','starożytni','liber villa templum'),
        ('longus','longa','longum','long','12','długi','dłudzy','gladius via iter'),
        ('latus','lata','latum','lat','12','szeroki','szerocy','gladius via flumen'),
        ('altus','alta','altum','alt','12','wysoki; głęboki','wysocy','murus turris templum'),
        ('pulcher','pulchra','pulchrum','pulchr','12','piękny','piękni','equus puella oppidum'),
        ('miser','misera','miserum','miser','12','nieszczęśliwy','nieszczęśliwi','puer puella animal'),
        ('laetus','laeta','laetum','laet','12','wesoły; radosny','weseli','puer puella animal'),
        ('clarus','clara','clarum','clar','12','sławny; znakomity','sławni','rex poeta femina oppidum'),
        ('obscurus','obscura','obscurum','obscur','12','ciemny; mroczny','ciemni','silva villa caelum'),
        ('durus','dura','durum','dur','12','twardy','twardzi','gladius terra saxum'),
        ('frigidus','frigida','frigidum','frigid','12','zimny; chłodny','zimni','ventus aqua mare'),
        ('calidus','calida','calidum','calid','12','ciepły; gorący','ciepli','ventus aqua mare'),
        ('plenus','plena','plenum','plen','12','pełny','pełni','hortus villa templum'),
        ('vacuus','vacua','vacuum','vacu','12','pusty','puści','hortus villa templum'),
        ('certus','certa','certum','cert','12','pewny','pewni','amicus via consilium'),
    ],
    'I/II deklinacja – zestaw 2': [
        ('liber','libera','liberum','liber','12','wolny','wolni','puer femina animal'),
        ('niger','nigra','nigrum','nigr','12','czarny','czarni','equus rosa animal'),
        ('albus','alba','album','alb','12','biały','biali','equus rosa animal'),
        ('ruber','rubra','rubrum','rubr','12','czerwony','czerwoni','gladius rosa saxum'),
        ('aureus','aurea','aureum','aure','12','złoty','złoci','gladius corona donum'),
        ('argenteus','argentea','argenteum','argente','12','srebrny','srebrni','gladius corona donum'),
        ('romanus','romana','romanum','roman','12','rzymski','rzymscy','miles villa templum'),
        ('latinus','latina','latinum','latin','12','łaciński','łacińscy','liber lingua verbum'),
        ('graecus','graeca','graecum','graec','12','grecki','greccy','miles villa templum'),
        ('publicus','publica','publicum','public','12','publiczny','publiczni','hortus via consilium'),
        ('privatus','privata','privatum','privat','12','prywatny','prywatni','hortus villa consilium'),
        ('sacer','sacra','sacrum','sacr','12','święty; poświęcony','święci','hortus silva templum'),
        ('sanctus','sancta','sanctum','sanct','12','święty; nienaruszalny','święci','rex femina templum'),
        ('infirmus','infirma','infirmum','infirm','12','słaby','słabi','puer puella animal'),
        ('validus','valida','validum','valid','12','silny; mocny','silni','miles femina animal'),
        ('quietus','quieta','quietum','quiet','12','spokojny','spokojni','equus puella mare'),
        ('doctus','docta','doctum','doct','12','uczony; wykształcony','uczeni','magister magistra'),
        ('iustus','iusta','iustum','iust','12','sprawiedliwy','sprawiedliwi','rex femina consilium'),
        ('iniustus','iniusta','iniustum','iniust','12','niesprawiedliwy','niesprawiedliwi','rex femina consilium'),
        ('carus','cara','carum','car','12','drogi; ukochany','drodzy','amicus amica donum'),
    ],
    'III deklinacja – zestaw 1': [
        ('fortis','fortis','forte','fort','3i','odważny; dzielny','odważni','miles nauta femina animal'),
        ('brevis','brevis','breve','brev','3i','krótki','krótcy','gladius via iter'),
        ('facilis','facilis','facile','facil','3i','łatwy','łatwi','liber via opus'),
        ('difficilis','difficilis','difficile','difficil','3i','trudny','trudni','liber via opus'),
        ('gravis','gravis','grave','grav','3i','ciężki; poważny','ciężcy','gladius corona donum'),
        ('levis','levis','leve','lev','3i','lekki','lekcy','gladius corona donum'),
        ('tristis','tristis','triste','trist','3i','smutny','smutni','puer puella animal'),
        ('dulcis','dulcis','dulce','dulc','3i','słodki','słodcy','cibus aqua granum'),
        ('utilis','utilis','utile','util','3i','użyteczny; przydatny','użyteczni','liber via consilium'),
        ('turpis','turpis','turpe','turp','3i','haniebny; brzydki','haniebni','servus femina consilium'),
        ('celer','celeris','celere','celer','3i','szybki','szybcy','equus puella animal'),
        ('acer','acris','acre','acr','3i','ostry','ostrzy','gladius sagitta saxum'),
        ('alacer','alacris','alacre','alacr','3i','energiczny; żwawy','energiczni','puer puella animal'),
        ('ingens','ingens','ingens','ingent','3i','ogromny','ogromni','murus silva templum'),
        ('felix','felix','felix','felic','3i','szczęśliwy','szczęśliwi','puer puella animal'),
        ('audax','audax','audax','audac','3i','śmiały; zuchwały','śmiali','miles puella animal'),
        ('prudens','prudens','prudens','prudent','3i','roztropny; przezorny','roztropni','rex femina consilium'),
        ('sapiens','sapiens','sapiens','sapient','3i','mądry','mądrzy','magister poeta magistra consilium'),
        ('potens','potens','potens','potent','3i','potężny','potężni','rex femina oppidum'),
        ('vetus','vetus','vetus','veter','3c','stary','starzy','liber villa templum'),
    ],
}

@dataclass(frozen=True)
class Adjective:
    latin: str
    nom_f: str
    nom_n: str
    stem: str
    pattern: str
    polish: str
    polish_personal_plural: str
    nouns: tuple
    group: str

    @property
    def dictionary(self):
        if self.pattern == '12':
            return ', '.join((self.latin,self.nom_f,self.nom_n))
        if self.latin == self.nom_f == self.nom_n:
            return f'{self.latin}, {self.stem}is'
        if self.latin == self.nom_f:
            return f'{self.latin}, {self.nom_n}'
        return ', '.join((self.latin,self.nom_f,self.nom_n))

    @property
    def note(self):
        if self.pattern == '12':
            grammar = 'Rodzaj żeński: I deklinacja; męski i nijaki: II deklinacja.'
        elif self.pattern == '3c':
            grammar = 'III deklinacja, typ spółgłoskowy: Abl. lp. -e, Gen. lm. -um, Nom./Acc. nijakie lm. -a.'
        else:
            count = len(set((self.latin,self.nom_f,self.nom_n)))
            grammar = f'III deklinacja, i-temat, {count} ' + ('końcówka' if count == 1 else 'końcówki') + ' w Nom. lp.; Abl. lp. -i, Gen. lm. -ium, nijakie lm. -ia.'
        nuance = MEANING_NOTES.get(self.latin,'')
        return grammar + ('\n'+nuance if nuance else '')

MEANING_NOTES = {
    'sacer': 'Sacer: poświęcony bóstwu; sanctus: święty, czcigodny, nienaruszalny.',
    'sanctus': 'Sanctus: święty, czcigodny, nienaruszalny; sacer: poświęcony bóstwu.',
    'altus': 'Altus może oznaczać wysoki albo głęboki, zależnie od rzeczownika.',
    'antiquus': 'Antiquus: dawny, starożytny; vetus: stary, od dawna istniejący.',
    'vetus': 'Vetus: stary; antiquus: dawny, starożytny.',
    'liber': 'Liber, libera, liberum = wolny; nie myl z rzeczownikiem liber, libri = książka.',
    'latus': 'Latus, lata, latum = szeroki; nie myl z rzeczownikiem latus, lateris = bok.',
    'fortis': 'Fortis: odważny, dzielny, także silny; validus: silny, mocny, sprawny.',
    'validus': 'Validus: silny lub mocny; fortis często dotyczy odwagi.',
}

ADJECTIVES = {}
for group, records in ADJECTIVE_GROUPS.items():
    for m,f,n,stem,pattern,pol,personal,nouns in records:
        if m in ADJECTIVES:
            raise ValueError(f'Powtórzony przymiotnik: {m}')
        ADJECTIVES[m] = Adjective(m,f,n,stem,pattern,pol,personal,tuple(nouns.split()),group)

FIRST_SECOND = {
    'm': {'sg': ('','i','o','um','o',''), 'pl': ('i','orum','is','os','is','i')},
    'f': {'sg': ('a','ae','ae','am','a','a'), 'pl': ('ae','arum','is','as','is','ae')},
    'n': {'sg': ('um','i','o','um','o','um'), 'pl': ('a','orum','is','a','is','a')},
}

def decline_adjective(adj, case, number, gender):
    """Łacińska forma hasła; jawny wzorzec oraz temat w leksykonie."""
    if case not in CASE_ORDER or number not in NUMBER_ORDER or gender not in GENDERS:
        raise ValueError('Nieznany przypadek, liczba lub rodzaj')
    nom = {'m':adj.latin,'f':adj.nom_f,'n':adj.nom_n}[gender]
    if adj.pattern == '12':
        if number == 'sg' and case in ('nom','voc'):
            if case == 'voc' and gender == 'm' and nom.endswith('us'):
                return nom[:-2] + 'e'
            return nom
        return adj.stem + FIRST_SECOND[gender][number][CASE_ORDER.index(case)]
    if adj.pattern not in ('3i','3c'):
        raise ValueError(f'Nieznany wzorzec: {adj.pattern}')
    i = adj.pattern == '3i'
    if number == 'sg':
        if case in ('nom','voc') or (case == 'acc' and gender == 'n'):
            return nom
        ending = {'gen':'is','dat':'i','acc':'em','abl':'i' if i else 'e'}[case]
    elif case in ('nom','acc','voc'):
        ending = ('ia' if i else 'a') if gender == 'n' else 'es'
    else:
        ending = ('ium' if i else 'um') if case == 'gen' else 'ibus'
    return adj.stem + ending

def adjective_forms(adj, case, number, gender):
    """Formy szkolne oraz klasyczna oboczność Acc. pluralis -is i-tematów."""
    canonical = decline_adjective(adj,case,number,gender)
    if adj.pattern == '3i' and case == 'acc' and number == 'pl' and gender != 'n':
        return (canonical, adj.stem + 'is')
    return (canonical,)

def normalize(text):
    return re.sub(r'\s+', ' ', unicodedata.normalize('NFC',text).casefold().strip())

def glosses(adj):
    return {normalize(x) for x in adj.polish.split(';')}

def vocabulary_candidates(adj):
    return [a for a in ADJECTIVES.values() if glosses(adj) & glosses(a)]

def dictionary_answers(adj):
    # W zwykłej fiszce wystarczy forma słownikowa męska; można podać całą.
    return (adj.latin, adj.dictionary)

def check_vocabulary(adj, direction, answer):
    answer = normalize(answer)
    if direction == 'la_pl':
        parts = [normalize(x) for x in re.split(r'[;/]',answer)]
        return adj if parts and all(x in glosses(adj) for x in parts) else None
    parts = lambda s: tuple(x for x in re.split(r'[,/;\s]+',normalize(s)) if x)
    return next((a for a in vocabulary_candidates(adj)
                 if any(parts(answer)==parts(v) for v in dictionary_answers(a))),None)

def match_paradigm(adj, values):
    """Wszystkie podane pola muszą pasować do tego samego lematu."""
    for other in vocabulary_candidates(adj):
        if all(normalize(v) in adjective_forms(other,*k) for k,v in values.items()):
            return other
    return None

ADJ_SCOPES = (
    ('Nom. lp. – trzy rodzaje (3 formy)','basic'),
    ('Nom. lp. + Gen. lp. – trzy rodzaje (6 form)','gen'),
    ('Nom. lp. + Gen. lp. + losowy przypadek / liczba (9 form)','random'),
    ('Wszystkie przypadki lp. (18 form)','singular'),
    ('Wszystkie przypadki lm. (18 form)','plural'),
    ('Pełna odmiana (36 form)','full'),
)

def adjective_specs(scope, extra=None):
    if scope == 'basic': pairs = [('nom','sg')]
    elif scope == 'gen': pairs = [('nom','sg'),('gen','sg')]
    elif scope == 'random':
        if extra is None: raise ValueError('Brak wylosowanego przypadku')
        pairs = [('nom','sg'),('gen','sg'),extra]
    elif scope in ('singular','plural','full'):
        numbers = {'singular':('sg',),'plural':('pl',),'full':NUMBER_ORDER}[scope]
        pairs = [(c,n) for n in numbers for c in CASE_ORDER]
    else: raise ValueError('Nieznany zakres')
    return [(c,n,g) for c,n in pairs for g in GENDERS]

def random_extra():
    return random.choice([(c,n) for n in NUMBER_ORDER for c in CASE_ORDER
                          if (c,n) not in [('nom','sg'),('gen','sg')]])
