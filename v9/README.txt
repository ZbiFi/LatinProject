TRENER LACINY – RZECZOWNIKI + CZASOWNIKI + TABELE NAUKI

URUCHOMIENIE
1. Rozpakuj pliki do jednego katalogu.
2. Uruchom: python latin_vocab_trainer.py
3. Wymagania: Python 3 z Tkinter. Nie potrzeba dodatkowych bibliotek.

DZIALY
RZECZOWNIKI: pozostaje dotychczasowy zbior 140 hasel (7 grup),
trzy tryby: tlumaczenia, zdania i odmiana oraz dotychczasowe wyjatki.
CZASOWNIKI: 46 hasel w 6 grupach (I, II, III, III -io, IV,
nieregularne). Dwa tryby: tlumaczenia (polski/lacina/losowo)
i odmiana: PRAESENS INDICATIVI ACTIVI (6 osob).
Zasieg odmiany czasownikow: tylko czas terazniejszy, tryb oznajmujacy,
strona czynna. Bez makronow. Nieregularne: sum, esse.

NAUKA – TABELE
Przycisk obok statystyk otwiera oddzielne okno z kartami:
- Rzeczowniki – pelna odmiana, wszystkie przypadki w lp. i lm.
- Czasowniki – 6 osob w praesens.
Nowe grupy w istniejacych dzialach pojawiaja sie automatycznie.

STATYSTYKI
Zapis do latin_statistics.json NASTEPUJE TYLKO PO UKONCZENIU LEKCJI.
Historie konfigurowane sa osobno dla kazdej kombinacji.
Wczesniejsze statystyki rzeczownikow zachowuja stare identyfikatory.
Czasowniki sa wydzielone osobnym polem 'category' w identyfikatorze.
Usuwanie jednego wyniku i reset calej historii nadal dzialaja.
Przy aktualizacji PRZENIES SWOJ dotychczasowy latin_statistics.json
obok programu; paczka go nie zawiera, aby nie nadpisac Twoich wynikow.

LIMIT PYTAN
Maksymalnie 50 pytan poczatkowych; powtorki bledow sa dodatkowe.
Przelaczenie dzialu / trybu / reset w trakcie lekcji ja przerywa,
a nie zapisuje nieukonczonej sesji.

ROZBUDOWA
latin_data.py – rzeczowniki
latin_verbs.py – czasowniki i odmiana praesens
latin_practice.py – silnik rzeczownikow i generator zdan
latin_study.py – tabele nauki
latin_statistics.py – zapis i usuwanie historii
latin_vocab_trainer.py – glowny interfejs
latin_sentences.py / latin_legacy.py – zdania rzeczownikow

Dalsze czasy czasownikow, tryby i strony wymagaja nowych regul,
nie sa automatycznie generowane z obecnej bazy.
