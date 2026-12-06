TRENER ŁACINY – III DEKLINACJA, ZESTAWY 2 I 3

Uruchomienie: python latin_vocab_trainer.py
Wymagania: Python 3.10+ z Tkinter; bez zewnętrznych bibliotek.

SŁOWNICTWO
- 180 rzeczowników w 9 zestawach po 20.
- Nowe: III deklinacja – zestaw 2 oraz III deklinacja – zestaw 3.
- Łącznie 60 rzeczowników III deklinacji.
- Dwa nowe zestawy umieszczono bezpośrednio za III deklinacją – zestaw 1.
- Pozostałe 140 rzeczowników i 110 czasowników zachowano.

NOWE TYPY ODMIANY
- III deklinacja: rzeczowniki na tematach spółgłoskowych, i-tematy,
  typ mieszany oraz neutra na -e, -al, -ar.
- III deklinacja – zestaw 2: m.in. nox/noctis (noctium),
  ars/artis (artium), hostis/hostis (hostium), turris/turris
  (turrim, turri, turrium), dens/dentis (dentium).
- III deklinacja – zestaw 3: m.in. mare/maris (maria, mari),
  animal/animalis (animalia), iter/itineris (itinera),
  opus/operis (opera), genus/generis (genera).

POPRAWKI KONTROLNE
- Uzupełniono końcówkę -ium w III deklinacji (Gen. pluralis)
  dla rzeczowników typu nox, ars, hostis, dens i innych z bazy.
- Wprowadzono -ia (Nom./Acc./Voc. pluralis) i -i (Abl. sg.)
  dla rzeczowników nijakich o i-temacie.
- Dla turris wybrano klasyczne turrim i turri; znane są też
  warianty turrem i turre. Program wymaga jednej formy podstawowej.
- Poprawiono wołacz lp. II deklinacji rodzaju męskiego na -ius,
  np. filius -> fili, socius -> soci, nuntius -> nunti.
- Zachowano filia -> filiabus, dea -> deabus w Dat./Abl. pluralis.

UWAGA O WARIANTACH
- Słowniki notują rzadkie i oboczne formy niektórych słów.
- Dla mare program stosuje podręcznikowy Gen. pluralis marium;
  w klasycznych tekstach forma ta jest praktycznie niepoświadczona.
- Nie rozszerzano tu obsługi wyjątkowej liczby mnogiej deus.
- Dwa zestawy dają po 20 pytań na tryb słówek i odmiany oraz
  do 40 pytań zdań (po 2 odmienne przypadki na hasło).
- Wspólny limit nowo losowanych pytań w rundzie: 50.
- Błędne odpowiedzi mogą wracać jako dodatkowe powtórki.

STATYSTYKI
- Pakiet NIE zawiera pliku latin_statistics.json.
- Przenieś swój dotychczasowy latin_statistics.json do folderu
  z nową wersją; istniejące wyniki zostaną zachowane.
- Statystyki zapisywane są dopiero po zakończonej rundzie.

TESTY
- Uruchom: python test_declensions.py
- Testy sprawdzają 180 rzeczowników, 24 kompletne paradygmaty
  oraz generowanie pytań dla nowych i istniejących zestawów.

PLIKI
latin_data.py – centralne słownictwo
latin_practice.py – odmiana rzeczowników i generator zdań
latin_sentences.py, latin_legacy.py – bank zdań rzeczowników
latin_verbs.py, latin_verb_sentences.py – czasowniki
latin_study.py – tabele odmiany
latin_vocab_trainer.py – interfejs programu
latin_statistics.py – zapis historii
