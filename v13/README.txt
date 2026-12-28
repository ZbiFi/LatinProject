TRENER ŁACINY – RZECZOWNIKI, CZASOWNIKI, PRZYIMKI I PRZYMIOTNIKI

Uruchom: python latin_vocab_trainer.py
Python 3.10+ z Tkinter; nie wymaga zewnętrznych bibliotek.

NOWY DZIAŁ – PRZYMIOTNIKI
60 haseł w trzech zestawach po 20:
- I/II deklinacja – zestawy 1 i 2: -us/-a/-um oraz -er/-a/-um.
- III deklinacja – zestaw 1: przymiotniki jedno-, dwu- i trzykońcówkowe,
  z i-tematem oraz wyjątkiem spółgłoskowym vetus.

Tryby:
1. Tłumaczenia PL→LA, LA→PL i losowo. W PL→LA wystarczy Nom. sg. m,
   można też wpisać całe hasło słownikowe (np. bonus, bona, bonum).
   Dla jedno-/dwukońcówkowych III deklinacji akceptowana jest właściwa
   forma słownikowa (np. felix, felicis; fortis, forte).
2. Zdania – wpisz tylko łaciński przymiotnik, zgodny z rzeczownikiem.
   Zdanie polskie określa znaczenie i kontekst. Opcjonalna wskazówka
   pokazuje przypadek, liczbę i rodzaj. Domyślnie jest ukryta.
   Dwa różne przypadki na hasło w rundzie, losowo wybrane z banku.
3. Odmiana przymiotnika w sześciu zakresach: Nom. sg. (3 pola),
   Nom. + Gen. sg. (6), Nom. + Gen. sg. + losowy przypadek i liczba (9),
   wszystkie przypadki lp. (18), lm. (18) lub pełna odmiana (36).
   Błędne pola zostają poprawione na czerwono po sprawdzeniu.
   Wszystkie formy alternatywnego przymiotnika muszą być spójne.

W Nauka – tabele znajduje się karta Przymiotniki ze wszystkimi formami m/f/n
w obu liczbach, znaczeniami i notatkami. Dla i-tematów III deklinacji
akceptowana jest też oboczność -is w Acc. pl. m/f. Pełne tabele i ćwiczenia
na razie obejmują stopień równy, bez komparatywu i superlatywu.

Dwa pytania zdaniowe na hasło: jeden zestaw 20 daje 40 pytań.
Zachowano istniejący limit 50 pytań nowych na rundę (dla wszystkich działów).
Błędnie udzielone odpowiedzi mogą wracać później dodatkowo.

ORGANIZACJA KODU
latin_adjectives.py – jedyny leksykon przymiotników:
  nom. m, f, n, temat, wzorzec, polski przekład, polski mianownik męskoosobowy
  lm., lista rzeczowników do kontekstów.
  Wzorzec 12 = I/II, 3i = III i-temat, 3c = III spółgłoskowa.
  Odmiana jest generowana z jawnego wzorca, nie zgadywana po końcówce.
latin_adjective_sentences.py – wspólny bank szablonów, jawne mapowanie
  rodzajów polskich i łacińskich, konteksty i warianty odpowiedzi w zdaniach.
latin_vocab_trainer.py – GUI, ćwiczenia, powtórki, statystyki.
latin_study.py – Nauka, wszystkie cztery zakładki.
latin_data.py / latin_practice.py / latin_sentences.py / latin_legacy.py – rzeczowniki.
latin_verbs.py / latin_verb_sentences.py – czasowniki.
latin_prepositions.py – przyimki.
latin_statistics.py – istniejący zapis historii (bez zmian).

Przy dodawaniu przymiotnika dopisz rekord do ADJECTIVE_GROUPS wraz z jego
tematem i wzorcem. Zdania korzystają z odmienionych rzeczowników z istniejącego
leksykonu. Polski generator obsługuje podstawowe końcówki -y oraz -ki/-gi;
inne polskie typy wymagają dopisania odpowiedniego wzorca. Kontekstowe
alternatywy w zdaniach mogą być rozszerzane w CONTEXT_ALTERNATIVES.

TESTY
python test_adjectives.py
python test_adjective_flow.py
python test_declensions.py
python test_prepositions.py --headless

Do sprawdzenia na komputerze z graficznym środowiskiem:
python test_adjective_flow.py --gui
python test_prepositions.py
Testy logiki i danych nie zastępują ręcznej weryfikacji filologicznej
każdego zdania; ekran Tkinter nie był wizualnie uruchamiany w środowisku testowym.

Wybrane zasady III deklinacji sprawdzone w Allen & Greenough:
https://dcc.dickinson.edu/grammar/latin/3rd-declension-adjectives-case-forms-consonant-stems

INSTALACJA
Rozpakuj ZIP do aktualnego folderu programu i zastąp pliki .py.
Nie usuwaj latin_statistics.json. Archiwum go nie zawiera, a sposób zapisu
starych statystyk został zachowany. Przymiotniki mają nową kategorię historii.
Łącznie: 180 rzeczowników, 110 czasowników, 40 przyimków i 60 przymiotników
= 390 haseł (licząc hasła poszczególnych działów osobno).
