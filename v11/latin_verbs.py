"""Slownik czasownikow i odmiana praesens indicativi activi (bez makronow).

Kazda grupa koniugacji ma 20 hasel. Czasowniki nieregularne sa
przechowywane jawnie jako szesc form, bez ryzykownego zgadywania tematu.
"""
from dataclasses import dataclass

VERB_GROUPS = {
    'I koniugacja': [
        ('amo','amare','kochać','am'), ('laudo','laudare','chwalić','laud'),
        ('porto','portare','nosić','port'), ('voco','vocare','wołać','voc'),
        ('laboro','laborare','pracować','labor'), ('habito','habitare','mieszkać','habit'),
        ('specto','spectare','oglądać','spect'), ('narro','narrare','opowiadać','narr'),
        ('do','dare','dawać','d'), ('sto','stare','stać','st'),
        ('ambulo','ambulare','spacerować','ambul'), ('canto','cantare','śpiewać','cant'),
        ('clamo','clamare','krzyczeć','clam'), ('paro','parare','przygotowywać','par'),
        ('servo','servare','zachowywać','serv'), ('puto','putare','uważać; sądzić','put'),
        ('rogo','rogare','pytać','rog'), ('pugno','pugnare','walczyć','pugn'),
        ('exspecto','exspectare','czekać','exspect'), ('iuvo','iuvare','pomagać','iuv'),
    ],
    'II koniugacja': [
        ('video','videre','widzieć','vid'), ('habeo','habere','mieć','hab'),
        ('moneo','monere','ostrzegać; upominać','mon'), ('teneo','tenere','trzymać','ten'),
        ('doceo','docere','uczyć','doc'), ('timeo','timere','bać się','tim'),
        ('debeo','debere','być zobowiązanym; być winnym','deb'), ('moveo','movere','poruszać','mov'),
        ('sedeo','sedere','siedzieć','sed'), ('iubeo','iubere','rozkazywać','iub'),
        ('maneo','manere','pozostawać','man'), ('taceo','tacere','milczeć','tac'),
        ('placeo','placere','podobać się','plac'), ('valeo','valere','być zdrowym; być silnym','val'),
        ('pareo','parere','być posłusznym; być widocznym','par'), ('careo','carere','być pozbawionym','car'),
        ('ardeo','ardere','płonąć','ard'), ('luceo','lucere','świecić','luc'),
        ('rideo','ridere','śmiać się','rid'), ('respondeo','respondere','odpowiadać','respond'),
    ],
    'III koniugacja': [
        ('lego','legere','czytać','leg'), ('scribo','scribere','pisać','scrib'),
        ('mitto','mittere','wysyłać','mitt'), ('duco','ducere','prowadzić','duc'),
        ('dico','dicere','mówić','dic'), ('pono','ponere','kłaść','pon'),
        ('vivo','vivere','żyć','viv'), ('vinco','vincere','zwyciężać','vinc'),
        ('curro','currere','biec','curr'), ('rego','regere','rządzić','reg'),
        ('bibo','bibere','pić','bib'), ('disco','discere','uczyć się','disc'),
        ('credo','credere','wierzyć','cred'), ('peto','petere','dążyć do','pet'),
        ('quaero','quaerere','szukać','quaer'), ('defendo','defendere','bronić','defend'),
        ('vendo','vendere','sprzedawać','vend'), ('ago','agere','działać','ag'),
        ('gero','gerere','prowadzić; nosić','ger'), ('traho','trahere','ciągnąć','trah'),
    ],
    'III koniugacja (-io)': [
        ('capio','capere','brać','cap'), ('facio','facere','robić','fac'),
        ('fugio','fugere','uciekać','fug'), ('iacio','iacere','rzucać','iac'),
        ('rapio','rapere','porywać','rap'), ('accipio','accipere','otrzymywać','accip'),
        ('recipio','recipere','przyjmować','recip'), ('incipio','incipere','zaczynać','incip'),
        ('percipio','percipere','dostrzegać','percip'), ('concipio','concipere','pojmować','concip'),
        ('decipio','decipere','oszukiwać','decip'), ('excipio','excipere','wyjmować','excip'),
        ('suscipio','suscipere','podejmować','suscip'), ('cupio','cupere','pragnąć','cup'),
        ('aspicio','aspicere','spoglądać','aspic'), ('conspicio','conspicere','zauważać','conspic'),
        ('respicio','respicere','oglądać się','respic'), ('prospicio','prospicere','przewidywać','prospic'),
        ('adicio','adicere','dodawać','adic'), ('abicio','abicere','odrzucać','abic'),
    ],
    'IV koniugacja': [
        ('audio','audire','słyszeć','aud'), ('venio','venire','przychodzić','ven'),
        ('invenio','invenire','znajdować','inven'), ('dormio','dormire','spać','dorm'),
        ('sentio','sentire','czuć','sent'), ('scio','scire','wiedzieć','sc'),
        ('nescio','nescire','nie wiedzieć','nesc'), ('aperio','aperire','otwierać','aper'),
        ('custodio','custodire','strzec','custod'), ('servio','servire','służyć','serv'),
        ('finio','finire','kończyć','fin'), ('punio','punire','karać','pun'),
        ('munio','munire','umacniać','mun'), ('venio','venire','przychodzić','ven'),
        ('reperio','reperire','odnajdywać','reper'), ('impedio','impedire','przeszkadzać','imped'),
        ('nutrio','nutrire','żywić','nutr'), ('vestio','vestire','ubierać','vest'),
        ('dormio','dormire','spać','dorm'), ('partio','partire','dzielić','part'),
    ],
    'Nieregularne – podstawy': [
        ('sum','esse','być',None), ('possum','posse','móc',None),
        ('volo','velle','chcieć',None), ('nolo','nolle','nie chcieć',None),
        ('malo','malle','woleć',None), ('eo','ire','iść',None),
        ('fero','ferre','nieść',None), ('fio','fieri','stawać się',None),
        ('redeo','redire','wracać',None), ('prosum','prodesse','przynosić pożytek',None),
    ],
}

# IV koniugacja: unikalne hasla, w tym czasowniki zlozone; bez duplikatow.
# Zmodyfikowane ponizej w pelni regularne wzorce dopelniaja grupe do 20.
VERB_GROUPS['IV koniugacja'][13] = ('salio','salire','skakać','sal')
VERB_GROUPS['IV koniugacja'][18] = ('sepelio','sepelire','grzebać','sepel')

PRESENT_ENDINGS = {
    'I koniugacja': ('o','as','at','amus','atis','ant'),
    'II koniugacja': ('eo','es','et','emus','etis','ent'),
    'III koniugacja': ('o','is','it','imus','itis','unt'),
    'III koniugacja (-io)': ('io','is','it','imus','itis','iunt'),
    'IV koniugacja': ('io','is','it','imus','itis','iunt'),
}
PERSONS = ('1. os. lp.', '2. os. lp.', '3. os. lp.',
           '1. os. lm.', '2. os. lm.', '3. os. lm.')

IRREGULAR_PRESENT = {
    'sum': ('sum','es','est','sumus','estis','sunt'),
    'possum': ('possum','potes','potest','possumus','potestis','possunt'),
    'volo': ('volo','vis','vult','volumus','vultis','volunt'),
    'nolo': ('nolo','non vis','non vult','nolumus','non vultis','nolunt'),
    'malo': ('malo','mavis','mavult','malumus','mavultis','malunt'),
    'eo': ('eo','is','it','imus','itis','eunt'),
    'fero': ('fero','fers','fert','ferimus','fertis','ferunt'),
    'fio': ('fio','fis','fit','fimus','fitis','fiunt'),
    'redeo': ('redeo','redis','redit','redimus','reditis','redeunt'),
    'prosum': ('prosum','prodes','prodest','prosumus','prodestis','prosunt'),
}

@dataclass(frozen=True)
class Verb:
    latin: str
    infinitive: str
    polish: str
    stem: str | None
    group: str

VERBS = {}
for group, entries in VERB_GROUPS.items():
    if len(entries) != (10 if group == 'Nieregularne – podstawy' else 20):
        raise ValueError('Nieprawidlowa liczba czasownikow: ' + group)
    for latin, infinitive, polish, stem in entries:
        if latin in VERBS:
            raise ValueError('Powtorzony czasownik: ' + latin)
        VERBS[latin] = Verb(latin, infinitive, polish, stem, group)

def conjugate(verb, person):
    """Zwraca szosta forme praesens indicativi activi, person: 0..5."""
    if person not in range(6):
        raise ValueError('Nieznana osoba czasownika')
    if verb.latin in IRREGULAR_PRESENT:
        return IRREGULAR_PRESENT[verb.latin][person]
    return verb.stem + PRESENT_ENDINGS[verb.group][person]
