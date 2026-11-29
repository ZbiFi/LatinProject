"""Czasowniki: słownik i odmiana praesens indicativi activi (bez makronów)."""
from dataclasses import dataclass

# Hasło: (1. os. lp., bezokolicznik, polskie znaczenie, temat).
VERB_GROUPS = {
    'I koniugacja': [
        ('amo','amare','kochać','am'), ('laudo','laudare','chwalić','laud'),
        ('porto','portare','nosić','port'), ('voco','vocare','wołać','voc'),
        ('laboro','laborare','pracować','labor'), ('habito','habitare','mieszkać','habit'),
        ('specto','spectare','oglądać','spect'), ('narro','narrare','opowiadać','narr'),
        ('do','dare','dawać','d'), ('sto','stare','stać','st'),
    ],
    'II koniugacja': [
        ('video','videre','widzieć','vid'), ('habeo','habere','mieć','hab'),
        ('moneo','monere','ostrzegać','mon'), ('teneo','tenere','trzymać','ten'),
        ('doceo','docere','uczyć','doc'), ('timeo','timere','bać się','tim'),
        ('debeo','debere','być zobowiązanym','deb'), ('moveo','movere','poruszać','mov'),
        ('sedeo','sedere','siedzieć','sed'), ('iubeo','iubere','rozkazywać','iub'),
    ],
    'III koniugacja': [
        ('lego','legere','czytać','leg'), ('scribo','scribere','pisać','scrib'),
        ('mitto','mittere','wysyłać','mitt'), ('duco','ducere','prowadzić','duc'),
        ('dico','dicere','mówić','dic'), ('pono','ponere','kłaść','pon'),
        ('vivo','vivere','żyć','viv'), ('vinco','vincere','zwyciężać','vinc'),
        ('curro','currere','biec','curr'), ('rego','regere','rządzić','reg'),
    ],
    'III koniugacja (-io)': [
        ('capio','capere','brać','cap'), ('facio','facere','robić','fac'),
        ('fugio','fugere','uciekać','fug'), ('iacio','iacere','rzucać','iac'),
        ('rapio','rapere','porywać','rap'),
    ],
    'IV koniugacja': [
        ('audio','audire','słyszeć','aud'), ('venio','venire','przychodzić','ven'),
        ('invenio','invenire','znajdować','inven'), ('dormio','dormire','spać','dorm'),
        ('sentio','sentire','czuć','sent'), ('scio','scire','wiedzieć','sc'),
        ('nescio','nescire','nie wiedzieć','nesc'), ('aperio','aperire','otwierać','aper'),
        ('custodio','custodire','strzec','custod'), ('servio','servire','służyć','serv'),
    ],
    'Nieregularne – podstawy': [('sum','esse','być',None)],
}

PRESENT_ENDINGS = {
    'I koniugacja': ('o','as','at','amus','atis','ant'),
    'II koniugacja': ('eo','es','et','emus','etis','ent'),
    'III koniugacja': ('o','is','it','imus','itis','unt'),
    'III koniugacja (-io)': ('io','is','it','imus','itis','iunt'),
    'IV koniugacja': ('io','is','it','imus','itis','iunt'),
}
PERSONS = ('1. os. lp.', '2. os. lp.', '3. os. lp.',
           '1. os. lm.', '2. os. lm.', '3. os. lm.')

@dataclass(frozen=True)
class Verb:
    latin: str
    infinitive: str
    polish: str
    stem: str | None
    group: str

VERBS = {}
for group, entries in VERB_GROUPS.items():
    for latin, infinitive, polish, stem in entries:
        if latin in VERBS:
            raise ValueError('Powtórzony czasownik: ' + latin)
        VERBS[latin] = Verb(latin, infinitive, polish, stem, group)


def conjugate(verb, person):
    """person: 0..5, forma czasu teraźniejszego strony czynnej."""
    if person not in range(6):
        raise ValueError('Nieznana osoba czasownika')
    if verb.latin == 'sum':
        return ('sum', 'es', 'est', 'sumus', 'estis', 'sunt')[person]
    return verb.stem + PRESENT_ENDINGS[verb.group][person]


# Bezokoliczniki o takiej samej pisowni mogą należeć do II lub III koniugacji;
# informacje o grupie rozstrzygają to jednoznacznie.
