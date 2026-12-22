TRENER ŁACINY – RZECZOWNIKI, CZASOWNIKI I PRZYIMKI

Uruchamianie: python latin_vocab_trainer.py
Python 3.10+ z Tkinter, bez dodatkowych bibliotek.

Nowy dział „Przyimki”:
- 40 haseł w pięciu grupach według rządzonego przypadku,
- tłumaczenia łacina → polski, polski → łacina, kierunek losowy,
- ćwiczenia ze zdaniami: dwa zdania na przyimek (z wyjątkiem samodzielnych
  losowych wariantów); dla in, sub, super, subter przykład na oba przypadki,
- nowa karta w „Nauka – tabele”, z rekcją, znaczeniami i przykładami.
- warianty a/ab i e/ex są akceptowane w tłumaczeniach i w zdaniach;
  stylistycznie dobiera się je zwykle do następującego słowa.

Maksymalnie 50 nowych pytań na rundę; powtórki błędów dodatkowo.

Zachowano moduły rzeczowników i czasowników (180 + 110 haseł),
statystyki i istniejące konfiguracje sesji. Nowe lekcje przyimków
mają osobny identyfikator kategorii, nie kolidują z historią.

Plik latin_statistics.json nie jest dołączony, aby nie nadpisać wyników.
Skopiuj swój aktualny latin_statistics.json do folderu z programem.

Skład projektu:
latin_vocab_trainer.py – okno ćwiczeń i statystyki
latin_prepositions.py – 40 przyimków, rekcja, bank zdań
latin_study.py – Nauka, w tym karta Przyimki
latin_verbs.py i latin_verb_sentences.py – czasowniki
latin_data.py, latin_practice.py, latin_sentences.py, latin_legacy.py – rzeczowniki
latin_statistics.py – historia

test_declensions.py – poprzednie testy deklinacji
test_prepositions.py – testy nowego działu i kompatybilności

UWAGI:
Przyimek wskazuje przede wszystkim rekcję, nie polski przypadek.
Przyimki in, sub, super, subter mogą łączyć się z Accusativus i Ablativus.
Warianty super i subter z Ablativus są rzadsze i zależne od kontekstu.
Przyimki są nieodmienne. W tłumaczeniach akceptowane są poszczególne
znaczenia rozdzielone średnikami; ten sam polski przekład może jednak
pasować do więcej niż jednego łacińskiego przyimka.
