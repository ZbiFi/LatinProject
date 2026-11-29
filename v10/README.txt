TRENER LACINY - RZECZOWNIKI, CZASOWNIKI I TABELE NAUKI

URUCHAMIANIE
1. Rozpakuj pliki ZIP do jednego folderu.
2. Uruchom: python latin_vocab_trainer.py
3. Wymagania: Python 3.10+ z Tkinter. Bez zewnetrznych bibliotek.

RZECZOWNIKI
- Dotychczasowe 140 rzeczownikow, 7 grup.
- Tryby: tlumaczenia, zdania i odmiana; zachowane opcje.

CZASOWNIKI
- 110 hasel: 20 x 5 grup regularnych (I, II, III, III -io, IV)
  oraz 10 nieregularnych lub o nieregularnej odmianie praesens.
- Zakres: praesens indicativi activi, tj. czas terazniejszy,
  tryb oznajmujacy, strona czynna, bez znakow dlugosci samoglosek.
- Tryby:
  1) Tlumaczenie bezokolicznikow (dwa kierunki lub losowo).
  2) Zdania - widzisz zdanie lacinskie z luka oraz pelne polskie
     tlumaczenie; wpisujesz lacinski czasownik we wlasciwej osobie.
     Na kazdy czasownik generuje sie do 2 pytan z roznych osob.
  3) Odmiana (koniugacja):
     a) 6 osob: pelna odmiana;
     b) 1. os. lp., 2. os. lp., losowa 3. forma (spoza nich).
     Losowa osoba pozostaje ta sama przy powtarzaniu blednego pytania.
- W zdaniach widoczna jest osoba; polskie formy zapisano jawnie,
  by uniknac bledow automatycznej odmiany jezyka polskiego.

PRZYKLADY
  Puer ____ librum. / Chlopiec czyta ksiazke. -> legit
  Nos ____ ad villam. / My przychodzimy do willi. -> venimus
  Ego ____ in villa. / Ja jestem w willi. -> sum

OKNO NAUKA - TABELE
- Osobne karty dla rzeczownikow i czasownikow.
- Nowe hasla pojawiaja sie automatycznie po aktualizacji danych.

STATYSTYKI
- Zapisuja sie TYLKO po ukonczeniu calej lekcji.
- Kazdy dzial, wybrane grupy, tryb i zakres odmiany to osobna
  konfiguracja. Poprzednie identyfikatory sesji nie sa zmieniane.
- Istniejacy latin_statistics.json mozesz zachowac bez migracji.
- Paczka nie zawiera JSON, aby uniknac nadpisania wynikow.
- Usuwanie pojedynczego wyniku i calej historii nadal dziala.

LIMIT
- Maksymalnie 50 nowych pytan na runde; powtorki sa dodatkowe.

PLIKI
latin_vocab_trainer.py - interfejs, cwiczenia, statystyki
latin_verbs.py - czasowniki, odmiana i formy nieregularne
latin_verb_sentences.py - polskie formy i pary zdan do czasownikow
latin_study.py - okno z tabelami
latin_data.py - baza rzeczownikow
latin_practice.py - odmiana rzeczownikow i generator pytan
latin_sentences.py - szablony zdan rzeczownikow
latin_legacy.py - starsze zdania rzeczownikow
latin_statistics.py - historia, zapis i usuwanie sesji

DALSZE ETAPY
Inne czasy, tryby i strony czasownikow wymagaja osobnych regul.
