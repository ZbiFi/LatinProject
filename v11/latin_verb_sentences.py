"""Semantycznie dobrane zdania z czasownikami w praesens indicativi activi.

Dla kazdego hasla jawnie podajemy polskie formy osobowe - bez
niepewnego automatycznego odmieniania polszczyzny. Budujemy szesc
zdan (osoby 1-3, liczba pojedyncza i mnoga), losujemy 1-2 na lekcje.
"""
from dataclasses import dataclass
import random
from latin_verbs import VERBS, conjugate

# Kolejnosc: ja, ty, on/ona, my, wy, oni/one.
# Zapis "forma1|...|forma6" - kazda forma jest niezalezna.
POLISH_PRESENT_RAW = {
'amo':'kocham|kochasz|kocha|kochamy|kochacie|kochają',
'laudo':'chwalę|chwalisz|chwali|chwalimy|chwalicie|chwalą',
'porto':'niosę|niesiesz|niesie|niesiemy|niesiecie|niosą',
'voco':'wołam|wołasz|woła|wołamy|wołacie|wołają',
'laboro':'pracuję|pracujesz|pracuje|pracujemy|pracujecie|pracują',
'habito':'mieszkam|mieszkasz|mieszka|mieszkamy|mieszkacie|mieszkają',
'specto':'oglądam|oglądasz|ogląda|oglądamy|oglądacie|oglądają',
'narro':'opowiadam|opowiadasz|opowiada|opowiadamy|opowiadacie|opowiadają',
'do':'daję|dajesz|daje|dajemy|dajecie|dają',
'sto':'stoję|stoisz|stoi|stoimy|stoicie|stoją',
'ambulo':'spaceruję|spacerujesz|spaceruje|spacerujemy|spacerujecie|spacerują',
'canto':'śpiewam|śpiewasz|śpiewa|śpiewamy|śpiewacie|śpiewają',
'clamo':'krzyczę|krzyczysz|krzyczy|krzyczymy|krzyczycie|krzyczą',
'paro':'przygotowuję|przygotowujesz|przygotowuje|przygotowujemy|przygotowujecie|przygotowują',
'servo':'zachowuję|zachowujesz|zachowuje|zachowujemy|zachowujecie|zachowują',
'puto':'uważam|uważasz|uważa|uważamy|uważacie|uważają',
'rogo':'pytam|pytasz|pyta|pytamy|pytacie|pytają',
'pugno':'walczę|walczysz|walczy|walczymy|walczycie|walczą',
'exspecto':'czekam|czekasz|czeka|czekamy|czekacie|czekają',
'iuvo':'pomagam|pomagasz|pomaga|pomagamy|pomagacie|pomagają',
'video':'widzę|widzisz|widzi|widzimy|widzicie|widzą',
'habeo':'mam|masz|ma|mamy|macie|mają',
'moneo':'ostrzegam|ostrzegasz|ostrzega|ostrzegamy|ostrzegacie|ostrzegają',
'teneo':'trzymam|trzymasz|trzyma|trzymamy|trzymacie|trzymają',
'doceo':'uczę|uczysz|uczy|uczymy|uczycie|uczą',
'timeo':'boję się|boisz się|boi się|boimy się|boicie się|boją się',
'debeo':'muszę|musisz|musi|musimy|musicie|muszą',
'moveo':'poruszam|poruszasz|porusza|poruszamy|poruszacie|poruszają',
'sedeo':'siedzę|siedzisz|siedzi|siedzimy|siedzicie|siedzą',
'iubeo':'rozkazuję|rozkazujesz|rozkazuje|rozkazujemy|rozkazujecie|rozkazują',
'maneo':'pozostaję|pozostajesz|pozostaje|pozostajemy|pozostajecie|pozostają',
'taceo':'milczę|milczysz|milczy|milczymy|milczycie|milczą',
'placeo':'podobam się|podobasz się|podoba się|podobamy się|podobacie się|podobają się',
'valeo':'jestem zdrowy|jesteś zdrowy|jest zdrowy|jesteśmy zdrowi|jesteście zdrowi|są zdrowi',
'pareo':'jestem posłuszny|jesteś posłuszny|jest posłuszny|jesteśmy posłuszni|jesteście posłuszni|są posłuszni',
'careo':'nie mam|nie masz|nie ma|nie mamy|nie macie|nie mają',
'ardeo':'płonę|płoniesz|płonie|płoniemy|płoniecie|płoną',
'luceo':'świecę|świecisz|świeci|świecimy|świecicie|świecą',
'rideo':'śmieję się|śmiejesz się|śmieje się|śmiejemy się|śmiejecie się|śmieją się',
'respondeo':'odpowiadam|odpowiadasz|odpowiada|odpowiadamy|odpowiadacie|odpowiadają',
'lego':'czytam|czytasz|czyta|czytamy|czytacie|czytają',
'scribo':'piszę|piszesz|pisze|piszemy|piszecie|piszą',
'mitto':'wysyłam|wysyłasz|wysyła|wysyłamy|wysyłacie|wysyłają',
'duco':'prowadzę|prowadzisz|prowadzi|prowadzimy|prowadzicie|prowadzą',
'dico':'mówię|mówisz|mówi|mówimy|mówicie|mówią',
'pono':'kładę|kładziesz|kładzie|kładziemy|kładziecie|kładą',
'vivo':'żyję|żyjesz|żyje|żyjemy|żyjecie|żyją',
'vinco':'zwyciężam|zwyciężasz|zwycięża|zwyciężamy|zwyciężacie|zwyciężają',
'curro':'biegnę|biegniesz|biegnie|biegniemy|biegniecie|biegną',
'rego':'rządzę|rządzisz|rządzi|rządzimy|rządzicie|rządzą',
'bibo':'piję|pijesz|pije|pijemy|pijecie|piją',
'disco':'uczę się|uczysz się|uczy się|uczymy się|uczycie się|uczą się',
'credo':'wierzę|wierzysz|wierzy|wierzymy|wierzycie|wierzą',
'peto':'dążę|dążysz|dąży|dążymy|dążycie|dążą',
'quaero':'szukam|szukasz|szuka|szukamy|szukacie|szukają',
'defendo':'bronię|bronisz|broni|bronimy|bronicie|bronią',
'vendo':'sprzedaję|sprzedajesz|sprzedaje|sprzedajemy|sprzedajecie|sprzedają',
'ago':'działam|działasz|działa|działamy|działacie|działają',
'gero':'prowadzę|prowadzisz|prowadzi|prowadzimy|prowadzicie|prowadzą',
'traho':'ciągnę|ciągniesz|ciągnie|ciągniemy|ciągniecie|ciągną',
'capio':'biorę|bierzesz|bierze|bierzemy|bierzecie|biorą',
'facio':'robię|robisz|robi|robimy|robicie|robią',
'fugio':'uciekam|uciekasz|ucieka|uciekamy|uciekacie|uciekają',
'iacio':'rzucam|rzucasz|rzuca|rzucamy|rzucacie|rzucają',
'rapio':'porywam|porywasz|porywa|porywamy|porywacie|porywają',
'accipio':'otrzymuję|otrzymujesz|otrzymuje|otrzymujemy|otrzymujecie|otrzymują',
'recipio':'przyjmuję|przyjmujesz|przyjmuje|przyjmujemy|przyjmujecie|przyjmują',
'incipio':'zaczynam|zaczynasz|zaczyna|zaczynamy|zaczynacie|zaczynają',
'percipio':'dostrzegam|dostrzegasz|dostrzega|dostrzegamy|dostrzegacie|dostrzegają',
'concipio':'pojmuję|pojmujesz|pojmuje|pojmujemy|pojmujecie|pojmują',
'decipio':'oszukuję|oszukujesz|oszukuje|oszukujemy|oszukujecie|oszukują',
'excipio':'wyjmuję|wyjmujesz|wyjmuje|wyjmujemy|wyjmujecie|wyjmują',
'suscipio':'podejmuję|podejmujesz|podejmuje|podejmujemy|podejmujecie|podejmują',
'cupio':'pragnę|pragniesz|pragnie|pragniemy|pragniecie|pragną',
'aspicio':'spoglądam|spoglądasz|spogląda|spoglądamy|spoglądacie|spoglądają',
'conspicio':'zauważam|zauważasz|zauważa|zauważamy|zauważacie|zauważają',
'respicio':'oglądam się|oglądasz się|ogląda się|oglądamy się|oglądacie się|oglądają się',
'prospicio':'przewiduję|przewidujesz|przewiduje|przewidujemy|przewidujecie|przewidują',
'adicio':'dodaję|dodajesz|dodaje|dodajemy|dodajecie|dodają',
'abicio':'odrzucam|odrzucasz|odrzuca|odrzucamy|odrzucacie|odrzucają',
'audio':'słyszę|słyszysz|słyszy|słyszymy|słyszycie|słyszą',
'venio':'przychodzę|przychodzisz|przychodzi|przychodzimy|przychodzicie|przychodzą',
'invenio':'znajduję|znajdujesz|znajduje|znajdujemy|znajdujecie|znajdują',
'dormio':'śpię|śpisz|śpi|śpimy|śpicie|śpią',
'sentio':'czuję|czujesz|czuje|czujemy|czujecie|czują',
'scio':'wiem|wiesz|wie|wiemy|wiecie|wiedzą',
'nescio':'nie wiem|nie wiesz|nie wie|nie wiemy|nie wiecie|nie wiedzą',
'aperio':'otwieram|otwierasz|otwiera|otwieramy|otwieracie|otwierają',
'custodio':'strzegę|strzeżesz|strzeże|strzeżemy|strzeżecie|strzegą',
'servio':'służę|służysz|służy|służymy|służycie|służą',
'finio':'kończę|kończysz|kończy|kończymy|kończycie|kończą',
'punio':'karzę|karzesz|karze|karzemy|karzecie|karzą',
'munio':'umacniam|umacniasz|umacnia|umacniamy|umacniacie|umacniają',
'salio':'skaczę|skaczesz|skacze|skaczemy|skaczecie|skaczą',
'reperio':'odnajduję|odnajdujesz|odnajduje|odnajdujemy|odnajdujecie|odnajdują',
'impedio':'przeszkadzam|przeszkadzasz|przeszkadza|przeszkadzamy|przeszkadzacie|przeszkadzają',
'nutrio':'żywię|żywisz|żywi|żywimy|żywicie|żywią',
'vestio':'ubieram|ubierasz|ubiera|ubieramy|ubieracie|ubierają',
'sepelio':'grzebię|grzebiesz|grzebie|grzebiemy|grzebiecie|grzebią',
'partio':'dzielę|dzielisz|dzieli|dzielimy|dzielicie|dzielą',
'sum':'jestem|jesteś|jest|jesteśmy|jesteście|są',
'possum':'mogę|możesz|może|możemy|możecie|mogą',
'volo':'chcę|chcesz|chce|chcemy|chcecie|chcą',
'nolo':'nie chcę|nie chcesz|nie chce|nie chcemy|nie chcecie|nie chcą',
'malo':'wolę|wolisz|woli|wolimy|wolicie|wolą',
'eo':'idę|idziesz|idzie|idziemy|idziecie|idą',
'fero':'niosę|niesiesz|niesie|niesiemy|niesiecie|niosą',
'fio':'staję się|stajesz się|staje się|stajemy się|stajecie się|stają się',
'redeo':'wracam|wracasz|wraca|wracamy|wracacie|wracają',
'prosum':'przynoszę pożytek|przynosisz pożytek|przynosi pożytek|przynosimy pożytek|przynosicie pożytek|przynoszą pożytek',
}
POLISH_PRESENT = {name: tuple(raw.split('|')) for name, raw in POLISH_PRESENT_RAW.items()}
if set(VERBS) != set(POLISH_PRESENT):
    raise ValueError('Brak polskich form: ' + str(set(VERBS) - set(POLISH_PRESENT)))
if any(len(forms)!=6 for forms in POLISH_PRESENT.values()):
    raise ValueError('Niepelna odmiana czasownika po polsku')

# Parowanie dopełnień i okoliczników - bez nonsensownych połączeń.
# Łacina, polski. Każdy przykład pozostaje w praesens.
CONTEXTS = {}
def context(names, latin, polish):
    for name in names.split():
        CONTEXTS[name] = (latin, polish)
context('amo laudo video specto', 'puellam', 'dziewczynę')
context('porto fero teneo capio rapio accipio recipio', 'librum', 'książkę')
context('voco iubeo moneo doceo punio', 'servum', 'niewolnika')
context('laboro habito maneo sedeo sto dormio', 'in villa', 'w willi')
context('narro scribo lego dico respondeo', 'de Roma', 'o Rzymie')
context('do mitto vendo paro aperio custodio servio', 'hodie', 'dzisiaj')
context('ambulo curro venio eo redeo fugio salio', 'ad villam', 'do willi')
context('canto clamo rideo taceo', 'in horto', 'w ogrodzie')
context('servo defendo rego duco vinco pugno', 'patriam', 'ojczyznę')
context('rogo exspecto iuvo', 'hodie', 'dzisiaj')
context('habeo moveo pono traho abicio adicio iacio', 'librum', 'książkę')
context('timeo careo', 'periculo', 'niebezpieczeństwa')
context('debeo volo nolo malo possum cupio', 'laborare', 'pracować')
context('placeo', 'magistro', 'nauczycielowi')
context('valeo pareo', 'hodie', 'dzisiaj')
context('ardeo luceo', 'in nocte', 'w nocy')
context('vivo', 'in urbe', 'w mieście')
context('disco', 'multa', 'wielu rzeczy')
context('bibo', 'aquam', 'wodę')
context('disco scio nescio credo percipio concipio prospicio', 'multa', 'wiele rzeczy')
context('peto quaero invenio reperio conspicio aspicio', 'amicum', 'przyjaciela')
context('ago gero suscipio incipio finio', 'opus', 'pracę')
context('decipio', 'hostem', 'wroga')
context('excipio', 'librum', 'książkę')
context('respicio', 'subito', 'nagle')
context('audio sentio', 'ventum', 'wiatr')
context('impedio', 'amicum', 'przyjacielowi')
context('nutrio vestio', 'puerum', 'chłopca')
context('munio', 'oppidum', 'miasteczko')
context('sepelio', 'militem', 'żołnierza')
context('partio', 'pecuniam', 'pieniądze')
context('sum', 'in villa', 'w willi')
context('fio', 'magister', 'nauczycielem')
context('prosum iuvo', 'amico', 'przyjacielowi')
context('puto', 'de vita', 'o życiu')
context('facio', 'opus', 'pracę')
context('conspicio', 'stellas', 'gwiazdy')
context('percipio', 'verba', 'słowa')
context('scio nescio', 'multa', 'wiele rzeczy')
context('prospicio', 'periculum', 'niebezpieczeństwo')
context('iuvo', 'amicum', 'przyjaciela')
context('timeo', 'hostem', 'wroga')
context('careo', 'pecunia', 'pieniędzy')
context('peto', 'gloriam', 'chwały')
context('credo', 'amico', 'przyjacielowi')
context('pareo', 'magistro', 'nauczycielowi')
context('debeo', 'laborare', 'pracować')
context('servio', 'domino', 'panu')
context('respondeo', 'magistro', 'nauczycielowi')
context('oro', 'hodie', 'dzisiaj')

# Unikamy blednych połączeń: dla znaczen złożonych wybieramy naturalne pary.
# Specjalne wyjątki (nolo, volo, possum, fio) to bezokolicznik lub okolicznik.
context('volo nolo malo possum', 'venire', 'przyjść')
context('fugio', 'ex urbe', 'z miasta')
context('incipio finio', 'opus', 'pracę')
context('exspecto', 'amicum', 'na przyjaciela')
context('rogo', 'magistrum', 'nauczyciela')
context('pugno', 'pro patria', 'za ojczyznę')
context('vinco', 'hostem', 'wroga')
context('duco', 'servum', 'niewolnika')
context('gero', 'bellum', 'wojnę')
context('iubeo', 'servum laborare', 'niewolnikowi pracować')
context('aspicio', 'amicum', 'na przyjaciela')
context('doceo', 'discipulum', 'ucznia')
context('moneo', 'puerum', 'chłopca')
context('prosum', 'patriae', 'ojczyźnie')
context('sentio', 'ventum', 'wiatr')
context('maneo', 'in urbe', 'w mieście')
context('puto', 'de bello', 'o wojnie')
context('paro', 'cenam', 'kolację')
context('do', 'donum', 'prezent')
context('mitto', 'epistulam', 'list')
context('vendo', 'equum', 'konia')
context('servo', 'pecuniam', 'pieniądze')
context('defendo', 'urbem', 'miasta')
context('rego', 'populum', 'ludem')
context('suscipio', 'opus', 'pracę')
context('facio', 'opus', 'pracę')
context('peto', 'gloriam', 'do chwały')
context('puto', 'bellum malum esse', 'że wojna jest zła')
context('rapio', 'pecuniam', 'pieniądze')
context('custodio', 'portam', 'bramy')
context('salio', 'in horto', 'w ogrodzie')
context('luceo', 'in tenebris', 'w ciemnościach')

SUBJECT_LATIN = ('Ego', 'Tu', 'Puer', 'Nos', 'Vos', 'Pueri')
SUBJECT_POLISH = ('Ja', 'Ty', 'Chłopiec', 'My', 'Wy', 'Chłopcy')

@dataclass(frozen=True)
class VerbSentence:
    latin: str
    person: int
    sentence: str
    polish_sentence: str
    polish_hint: str
    expected: str
    group: str


def make_verb_sentences(groups, per_verb=2):
    """Losuje pytania: 1-2 rozne osoby na haslo, maksimum 50 w GUI."""
    selected = [v for v in VERBS.values() if v.group in groups]
    random.shuffle(selected)
    questions = []
    for verb in selected:
        persons = random.sample(range(6), min(per_verb, 6))
        latin_tail, polish_tail = CONTEXTS.get(verb.latin, ('hodie', 'dzisiaj'))
        for person in persons:
            polish_form = POLISH_PRESENT[verb.latin][person]
            questions.append(VerbSentence(
                verb.latin, person,
                f'{SUBJECT_LATIN[person]} ____ {latin_tail}.',
                f'{SUBJECT_POLISH[person]} {polish_form}{"," if polish_tail.startswith("że ") else ""} {polish_tail}.',
                polish_form, conjugate(verb, person), verb.group))
    random.shuffle(questions)
    return questions
