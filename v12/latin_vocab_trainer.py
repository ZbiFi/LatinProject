#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Łacina – słówka i odmiana w zdaniach. Uruchom: python latin_vocab_trainer.py"""
import random
import re
import tkinter as tk
import unicodedata
from tkinter import ttk, messagebox

from latin_data import WORD_GROUPS
from latin_verbs import VERBS, VERB_GROUPS, PERSONS, conjugate
from latin_verb_sentences import make_verb_sentences
from latin_prepositions import PREPOSITION_GROUPS, PREPOSITIONS, make_preposition_sentences
from latin_study import show_study
from latin_practice import CASES, NUMBERS, NOUNS, decline, make_questions
from latin_statistics import (load_history, save_completed, material_fingerprint,
                              delete_session, delete_lesson)

# Nazwy przypadków wyświetlane w trybie odmiany.
# Polski opis pomaga zapamiętać łacińskie nazewnictwo.
FORM_CASE_LABELS = {
    "nom": "Nominativus [mianownik]",
    "gen": "Genetivus [dopełniacz]",
    "dat": "Dativus [celownik]",
    "acc": "Accusativus [biernik]",
    "abl": "Ablativus [narzędnik]",
    "voc": "Vocativus [wołacz]",
}


def normalized(text):
    """Porównanie bez rozróżniania wielkości liter i nadmiarowych spacji."""
    return re.sub(r"\s+", " ", unicodedata.normalize("NFC", text).casefold().strip())


def translations(text):
    """Średniki w bazie oznaczają alternatywne polskie tłumaczenia."""
    return [normalized(part) for part in text.split(";") if part.strip()]


class LatinTrainer(tk.Tk):
    """GUI obsługuje trzy tryby, wspólne statystyki i powtórki błędów."""

    def __init__(self):
        super().__init__()
        self.title("Łacina – rzeczowniki, czasowniki i przyimki")
        self.geometry("1050x1050")
        self.minsize(830, 760)
        self.configure(bg="#f4f7fb")

        self.group_vars = {name: tk.BooleanVar(value=False) for name in WORD_GROUPS}
        self.verb_group_vars = {name: tk.BooleanVar(value=False) for name in VERB_GROUPS}
        self.prep_group_vars = {name: tk.BooleanVar(value=False) for name in PREPOSITION_GROUPS}
        self.prep_mode = tk.StringVar(value="words")
        self.prep_direction = tk.StringVar(value="mixed")
        self.category = tk.StringVar(value='nouns')
        self.verb_mode = tk.StringVar(value='words')
        self.verb_direction = tk.StringVar(value='mixed')
        self.verb_scope = tk.StringVar(value='full')
        self.verb_random_people = {}
        self.verb_forms_specs = []
        self.mode = tk.StringVar(value="words")
        self.direction = tk.StringVar(value="mixed")
        self.repeat_errors = tk.BooleanVar(value=True)
        self.show_case = tk.BooleanVar(value=False)
        self.forms_scope = tk.StringVar(value="basic")
        self.random_forms = {}  # (losowany przypadek, liczba) na rzeczownik i rundę
        self.forms_specs = []
        self.forms_entries = {}
        self.forms_available = []
        self.verb_form_entries = {}
        self.status = tk.StringVar(value="Wybierz tryb oraz grupy i rozpocznij naukę.")
        self.prompt = tk.StringVar(value="Gotowy do nauki?")
        self.question_label = tk.StringVar(value="")
        self.polish_sentence = tk.StringVar(value="")
        self.hint = tk.StringVar(value="")
        self.progress = tk.StringVar(value="Poprawne: 0   |   Błędne: 0   |   Próby: 0")
        self.feedback = tk.StringVar(value="")
        self.explanation = tk.StringVar(value="")

        self.active_mode = None
        self.active_category = 'nouns'
        self.current = None
        self.current_direction = None
        self.checked = False
        self.deck = []
        self.pending_retry = []  # (pytanie, najwczesniejszy numer kolejnego pytania)
        self.question_index = 0
        self.correct = self.wrong = self.asked = 0
        self.session_config = None
        self.session_label = ''
        self.session_material = ''
        self.session_options = {}
        self.session_questions = 0
        self.first_try_correct = 0
        self.current_repeated = False
        self.direction_counts = {'pl_la': 0, 'la_pl': 0}
        self.field_errors = {}
        self.reveals = 0
        self.session_saved = False

        self._style()
        self._layout()
        self._category_changed()
        self.bind("<Return>", self._enter)
        self.bind("<Control-n>", lambda _event: self.next_question())
        self.bind("<Escape>", lambda _event: self.answer_entry.delete(0, tk.END))

    def _style(self):
        style = ttk.Style(self)
        if "clam" in style.theme_names():
            style.theme_use("clam")
        style.configure("TFrame", background="#f4f7fb")
        style.configure("TLabel", background="#f4f7fb", foreground="#27364a", font=("Arial", 11))
        style.configure("Title.TLabel", font=("Arial", 21, "bold"), foreground="#172a44")
        style.configure("Sub.TLabel", font=("Arial", 10), foreground="#60748b")
        style.configure("Prompt.TLabel", font=("Arial", 22, "bold"), foreground="#123e72")
        style.configure("Polish.TLabel", font=("Arial", 14), foreground="#172a44")
        style.configure("Feedback.TLabel", font=("Arial", 12, "bold"))
        style.configure("TCheckbutton", background="#f4f7fb", font=("Arial", 10))
        style.configure("TRadiobutton", background="#f4f7fb", font=("Arial", 10))
        style.configure("TButton", font=("Arial", 11), padding=(12, 7))
        style.configure("Accent.TButton", font=("Arial", 11, "bold"), padding=(14, 8))
        style.configure("TLabelframe", background="#f4f7fb")
        style.configure("TLabelframe.Label", background="#f4f7fb", font=("Arial", 10, "bold"))

    def _layout(self):
        root = ttk.Frame(self, padding=20)
        root.pack(fill="both", expand=True)
        ttk.Label(root, text="Łacina • słówka, zdania i odmiana", style="Title.TLabel").pack(anchor="w")
        ttk.Label(root, text="Wybierz dział, zakres materiału i rodzaj ćwiczeń.",
                  style="Sub.TLabel").pack(anchor="w", pady=(3, 10))

        categories = ttk.LabelFrame(root, text="Dział gramatyki", padding=8)
        categories.pack(fill="x", pady=(0, 8))
        for label, value in (("Rzeczowniki", "nouns"), ("Czasowniki", "verbs"),
                             ("Przyimki", "prepositions")):
            ttk.Radiobutton(categories, text=label, variable=self.category, value=value,
                            command=self._category_changed).pack(side="left", padx=(0, 28))

        self.noun_options = ttk.Frame(root)
        self.noun_options.pack(fill='x')
        modes = ttk.LabelFrame(self.noun_options, text="Rzeczowniki – rodzaj ćwiczeń", padding=8)
        modes.pack(fill="x", pady=(0, 8))
        for label, value in (("Tłumaczenia", "words"),
                             ("Zdania – przetłumacz i odmień", "sentences"),
                             ("Odmiana rzeczownika", "forms")):
            ttk.Radiobutton(modes, text=label, variable=self.mode, value=value,
                            command=self._mode_changed).pack(side="left", padx=(0, 22))

        options = ttk.Frame(self.noun_options)
        options.pack(fill="x")
        groups = ttk.LabelFrame(options, text="Deklinacje / zestawy", padding=8)
        groups.pack(side="left", fill="both", expand=True, padx=(0, 6))
        for name, var in self.group_vars.items():
            ttk.Checkbutton(groups, text=f"{name} ({len(WORD_GROUPS[name])} słów)",
                            variable=var).pack(anchor="w", pady=1)

        right = ttk.Frame(options)
        right.pack(side="left", fill="both", expand=True, padx=(6, 0))
        self.direction_frame = ttk.LabelFrame(right, text="Kierunek – tłumaczenia", padding=7)
        self.direction_frame.pack(fill="x", pady=(0, 7))
        self.direction_buttons = []
        for text, value in (("Polski → łacina", "pl_la"), ("Łacina → polski", "la_pl"),
                            ("Oba kierunki (losowo)", "mixed")):
            b = ttk.Radiobutton(self.direction_frame, text=text, variable=self.direction, value=value)
            b.pack(anchor="w")
            self.direction_buttons.append(b)
        ttk.Checkbutton(right, text="Pokaż przypadek (wskazówka w zdaniach)",
                        variable=self.show_case, command=self._update_case_hint).pack(anchor="w")

        self.forms_options = ttk.LabelFrame(self.noun_options, text="Zakres odmiany rzeczownika", padding=7)
        self.forms_options.pack(fill="x", pady=(7, 0))
        self.forms_scope_options = (
            ("Nom. sg. + Gen. sg.", "basic"),
            ("Wszystkie przypadki liczby pojedynczej", "singular"),
            ("Nom. sg. + Gen. sg. + liczba mnoga", "plural"),
            ("Nom. sg. + Gen. sg. + losowy przypadek (lp. lub lm.)", "random"),
            ("Pełna odmiana (lp. + lm.)", "full"),
        )
        self.forms_scope_labels = {value: label for label, value in self.forms_scope_options}
        self.forms_scope_by_label = {label: value for label, value in self.forms_scope_options}
        self.forms_scope_select = ttk.Combobox(
            self.forms_options, state="readonly", width=63,
            values=[label for label, _ in self.forms_scope_options])
        self.forms_scope_select.current(0)
        self.forms_scope_select.pack(anchor="w", fill="x")
        self.forms_scope_select.bind("<<ComboboxSelected>>", self._change_forms_scope)

        self.verb_options = ttk.Frame(root)
        verb_modes = ttk.LabelFrame(self.verb_options, text="Czasowniki – rodzaj ćwiczeń", padding=8)
        verb_modes.pack(fill="x", pady=(0, 8))
        for label, value in (("Tłumaczenia bezokoliczników", "words"),
                             ("Zdania – przetłumacz i odmień", "verb_sentences"),
                             ("Odmiana – Praesens activi", "conjugation")):
            ttk.Radiobutton(verb_modes, text=label, variable=self.verb_mode, value=value,
                            command=self._mode_changed).pack(side="left", padx=(0, 22))
        self.verb_direction_frame = ttk.LabelFrame(self.verb_options, text='Kierunek tłumaczenia', padding=7)
        self.verb_direction_frame.pack(fill='x', pady=(0, 7))
        for label, value in (("Polski → łacina", 'pl_la'),
                             ("Łacina → polski", 'la_pl'),
                             ("Oba kierunki (losowo)", 'mixed')):
            ttk.Radiobutton(self.verb_direction_frame, text=label, variable=self.verb_direction,
                            value=value).pack(side='left', padx=(0, 22))
        verb_groups = ttk.LabelFrame(self.verb_options, text="Koniugacje / zestawy", padding=8)
        self.verb_groups_frame = verb_groups
        verb_groups.pack(fill="x")
        for i, (name, var) in enumerate(self.verb_group_vars.items()):
            ttk.Checkbutton(verb_groups, text=f"{name} ({len(VERB_GROUPS[name])} słów)",
                            variable=var).grid(row=i//2, column=i%2, sticky='w', padx=(0, 28), pady=2)
        self.verb_scope_frame = ttk.LabelFrame(self.verb_options, text='Zakres odmiany czasownika', padding=7)
        self.verb_scope_frame.pack(fill='x', pady=(7, 0))
        ttk.Radiobutton(self.verb_scope_frame, text='Wszystkie osoby (6 form)',
                        variable=self.verb_scope, value='full',
                        command=self._mode_changed).pack(side='left', padx=(0, 22))
        ttk.Radiobutton(self.verb_scope_frame, text='1. os. lp. + 2. os. lp. + 1 losowa pozostała',
                        variable=self.verb_scope, value='random',
                        command=self._mode_changed).pack(side='left')
        ttk.Label(self.verb_options, text='Praesens indicativi activi • czas teraźniejszy, strona czynna.',
                  style='Sub.TLabel').pack(anchor='w', pady=(7, 0))

        self.prep_options = ttk.Frame(root)
        prep_modes = ttk.LabelFrame(self.prep_options, text='Przyimki – rodzaj ćwiczeń', padding=8)
        prep_modes.pack(fill='x', pady=(0, 8))
        for label, value in (('Tłumaczenia', 'words'), ('Przyimki w zdaniach', 'prep_sentences')):
            ttk.Radiobutton(prep_modes, text=label, variable=self.prep_mode, value=value,
                            command=self._mode_changed).pack(side='left', padx=(0, 22))
        self.prep_direction_frame = ttk.LabelFrame(self.prep_options, text='Kierunek tłumaczenia', padding=7)
        self.prep_direction_frame.pack(fill='x', pady=(0, 8))
        for label, value in (('Polski → łacina', 'pl_la'), ('Łacina → polski', 'la_pl'),
                             ('Oba kierunki (losowo)', 'mixed')):
            ttk.Radiobutton(self.prep_direction_frame, text=label, variable=self.prep_direction,
                            value=value).pack(side='left', padx=(0, 22))
        self.prep_groups_frame = ttk.LabelFrame(self.prep_options, text='Przyimki według rekcji', padding=8)
        self.prep_groups_frame.pack(fill='x')
        for name, var in self.prep_group_vars.items():
            ttk.Checkbutton(self.prep_groups_frame, text=f'{name} ({len(PREPOSITION_GROUPS[name])})',
                            variable=var).pack(anchor='w', pady=2)
        ttk.Label(self.prep_options, text='Accusativus = biernik; Ablativus = ablatyw. '
                  'W zdaniach wpisz łaciński przyimek pasujący do tłumaczenia.',
                  style='Sub.TLabel').pack(anchor='w', pady=(7, 0))

        bar = ttk.Frame(root)
        self.bar = bar
        bar.pack(fill="x", pady=(10, 10))
        ttk.Checkbutton(bar, text="Powtarzaj błędne odpowiedzi", variable=self.repeat_errors).pack(side="left")
        ttk.Button(bar, text="Rozpocznij / zresetuj", command=self.start_session).pack(side="right")
        ttk.Button(bar, text="Pokaż statystyki", command=self.show_statistics).pack(side="right", padx=(0, 8))
        ttk.Button(bar, text="Nauka – tabele", command=lambda: show_study(self)).pack(side="right", padx=(0, 8))

        ttk.Separator(root).pack(fill="x", pady=(2, 11))
        ttk.Label(root, textvariable=self.question_label, style="Sub.TLabel").pack(anchor="center")
        ttk.Label(root, textvariable=self.prompt, style="Prompt.TLabel",
                  wraplength=790, justify="center").pack(pady=(7, 8))
        ttk.Label(root, textvariable=self.polish_sentence, style="Polish.TLabel",
                  wraplength=790, justify="center").pack(pady=(0, 5))
        ttk.Label(root, textvariable=self.hint, style="Sub.TLabel",
                  wraplength=790, justify="center").pack(pady=(0, 10))

        self.answer_entry = ttk.Entry(root, font=("Arial", 16), justify="center")
        self.answer_entry.pack(fill="x", padx=30, ipady=7)

        self.forms_frame = ttk.Frame(root)
        self.forms_column_header = ttk.Frame(self.forms_frame)
        self.forms_column_header.pack(fill="x")
        self.forms_fields = ttk.Frame(self.forms_frame)
        self.forms_fields.pack(fill="x")
        self.verb_forms_frame = ttk.Frame(root)
        self.verb_fields = ttk.Frame(self.verb_forms_frame)
        self.verb_fields.pack(fill='x')
        buttons = ttk.Frame(root)
        self.buttons_frame = buttons
        buttons.pack(pady=(12, 5))
        self.check_button = ttk.Button(buttons, text="Sprawdź (Enter)",
                                       style="Accent.TButton", command=self.check_answer)
        self.check_button.pack(side="left", padx=5)
        self.next_button = ttk.Button(buttons, text="Następne (Enter)", command=self.next_question)
        self.next_button.pack(side="left", padx=5)
        self.show_button = ttk.Button(buttons, text="Pokaż odpowiedź", command=self.reveal_answer)
        self.show_button.pack(side="left", padx=5)

        self.feedback_label = ttk.Label(root, textvariable=self.feedback,
                                         style="Feedback.TLabel", wraplength=790, justify="center")
        self.feedback_label.pack(pady=(9, 2))
        ttk.Label(root, textvariable=self.explanation, style="Sub.TLabel",
                  wraplength=790, justify="center").pack(pady=(0, 4))
        ttk.Separator(root).pack(fill="x", pady=(9, 8))
        ttk.Label(root, textvariable=self.progress).pack(anchor="center")
        ttk.Label(root, textvariable=self.status, style="Sub.TLabel",
                  wraplength=790, justify="center").pack(pady=(4, 0))
        ttk.Label(root, text="Enter: sprawdź / następne    •    Ctrl+N: następne    •    Esc: wyczyść pole",
                  style="Sub.TLabel").pack(side="bottom", pady=(9, 0))
        self._update_buttons()

    def _category_changed(self):
        for frame in (self.noun_options, self.verb_options, self.prep_options):
            frame.pack_forget()
        category_frames = {'nouns': self.noun_options,
                           'verbs': self.verb_options,
                           'prepositions': self.prep_options}
        category_frames[self.category.get()].pack(fill='x', before=self.bar)
        self.active_mode = None
        self.current = None
        self.checked = True
        self._mode_changed()
        self._update_buttons()

    def _change_forms_scope(self, _event=None):
        self.forms_scope.set(self.forms_scope_by_label[self.forms_scope_select.get()])
        if self.active_mode == "forms":
            # Po zmianie zakresu nie kontynuuj rundy z poprzednią konfiguracją pól.
            self.active_mode = None
            self.current = None
            self.checked = True
            self._update_buttons()
        self.status.set("Zmieniono zakres odmiany. Kliknij «Rozpocznij / zresetuj».")

    def _specs_for_noun(self, noun):
        """Zwraca przypadki z wybranego zakresu; przy losowym zachowuje wybór w powtórkach."""
        specs = [("nom", "sg"), ("gen", "sg")]
        scope = self.forms_scope.get()
        if scope in ("singular", "full"):
            specs.extend((case, "sg") for case in ("dat", "acc", "abl", "voc"))
        if scope in ("plural", "full"):
            specs.extend((case, "pl") for case in CASES)
        if scope == "random":
            specs.append(self.random_forms[noun.latin])
        return specs

    def _build_forms_fields(self):
        """Jedno pole na każdą wybraną formę; dwie kolumny dla liczby sg./pl."""
        for widget in self.forms_fields.winfo_children():
            widget.destroy()
        self.forms_entries = {}
        for column, number in enumerate(("sg", "pl")):
            ttk.Label(self.forms_fields, text=NUMBERS[number], font=("Arial", 10, "bold")).grid(
                row=0, column=column * 2, columnspan=2, sticky="w", pady=(0, 3), padx=(0, 15))
            specs = [case for case in CASES if (case, number) in self.forms_specs]
            for row, case in enumerate(specs, 1):
                ttk.Label(self.forms_fields, text=f"{FORM_CASE_LABELS[case]}:").grid(
                    row=row, column=column * 2, sticky="w", padx=(0, 5), pady=2)
                entry = ttk.Entry(self.forms_fields, width=19, font=("Arial", 11))
                entry.grid(row=row, column=column * 2 + 1, sticky="ew", padx=(0, 18), pady=2)
                self.forms_entries[(case, number)] = entry
        self.forms_fields.columnconfigure(1, weight=1)
        self.forms_fields.columnconfigure(3, weight=1)

    def _mode_changed(self):
        self.active_mode = None
        self.current = None
        self.checked = True
        nouns = self.category.get() == 'nouns'
        is_words = nouns and self.mode.get() == 'words'
        for button in self.direction_buttons:
            button.configure(state='normal' if is_words else 'disabled')
        is_forms = nouns and self.mode.get() == 'forms'
        self.forms_scope_select.configure(state='readonly' if is_forms else 'disabled')
        if is_forms:
            self.forms_options.pack(fill='x', pady=(7, 0))
        else:
            self.forms_options.pack_forget()
        if self.category.get() == 'verbs' and self.verb_mode.get() == 'words':
            self.verb_direction_frame.pack(fill='x', pady=(0, 7), before=self.verb_groups_frame)
        else:
            self.verb_direction_frame.pack_forget()
        if self.category.get() == 'verbs' and self.verb_mode.get() == 'conjugation':
            self.verb_scope_frame.pack(fill='x', pady=(7, 0), before=self.verb_groups_frame)
        else:
            self.verb_scope_frame.pack_forget()
        if self.category.get() == 'prepositions' and self.prep_mode.get() == 'words':
            self.prep_direction_frame.pack(fill='x', pady=(0, 8), before=self.prep_groups_frame)
        else:
            self.prep_direction_frame.pack_forget()
        if is_forms:
            self.answer_entry.pack_forget()
            self.verb_forms_frame.pack_forget()
            self.forms_frame.pack(fill='x', padx=20, pady=(3, 0), before=self.buttons_frame)
        elif self.category.get() == 'verbs' and self.verb_mode.get() == 'conjugation':
            self.answer_entry.pack_forget()
            self.forms_frame.pack_forget()
            self.verb_forms_frame.pack(fill='x', padx=20, pady=(3, 0), before=self.buttons_frame)
        else:
            self.forms_frame.pack_forget()
            self.verb_forms_frame.pack_forget()
            self.answer_entry.pack(fill='x', padx=30, ipady=7, before=self.buttons_frame)
        self.status.set('Po zmianie działu lub trybu kliknij «Rozpocznij / zresetuj».')

    def _specs_for_verb(self, verb):
        if self.session_config and self.session_config.get('category') == 'verbs' and self.active_mode == 'conjugation':
            scope = self.session_config.get('options', {}).get('scope', 'full')
        else:
            scope = self.verb_scope.get()
        return [0, 1, self.verb_random_people[verb.latin]] if scope == 'random' else list(range(6))

    def _build_verb_fields(self):
        for widget in self.verb_fields.winfo_children():
            widget.destroy()
        self.verb_form_entries = {}
        for position, i in enumerate(self.verb_forms_specs):
            name = PERSONS[i]
            column = (position // 3) * 2
            row = position % 3
            ttk.Label(self.verb_fields, text=name).grid(row=row, column=column,
                                                        sticky='w', padx=(0, 8), pady=4)
            field = ttk.Entry(self.verb_fields, width=23, font=('Arial', 11))
            field.grid(row=row, column=column+1, sticky='ew', padx=(0, 24), pady=4)
            self.verb_form_entries[i] = field
        self.verb_fields.columnconfigure(1, weight=1)
        self.verb_fields.columnconfigure(3, weight=1)

    def _update_case_hint(self):
        if self.current is not None and self.active_mode == "sentences":
            q = self.current
            self.hint.set(
                f"Słowo do przetłumaczenia: {q.polish_hint}"
                f"  •  {NUMBERS[q.number]}"
                + (f"  •  {CASES[q.case]}" if self.show_case.get() else "")
            )

    def start_session(self):
        self.active_category = self.category.get()
        groups = {name for name, var in ({'nouns': self.group_vars, 'verbs': self.verb_group_vars,
                                           'prepositions': self.prep_group_vars}[self.active_category]).items() if var.get()}
        if not groups:
            messagebox.showwarning('Brak grup', 'Zaznacz co najmniej jeden zestaw.')
            return
        self.active_mode = {'nouns': self.mode.get(), 'verbs': self.verb_mode.get(),
                            'prepositions': self.prep_mode.get()}[self.active_category]
        if self.active_category == 'verbs':
            selected = [v for v in VERBS.values() if v.group in groups]
            self.verb_random_people = {}
            if self.active_mode == 'words':
                selected = [(v.infinitive, v.polish) for v in selected]
            elif self.active_mode == 'verb_sentences':
                selected = make_verb_sentences(groups)
            else:
                if self.verb_scope.get() == 'random':
                    self.verb_random_people = {v.latin: random.choice(range(2, 6)) for v in selected}
                self.verb_forms_specs = self._specs_for_verb(selected[0]) if selected else []
                self._build_verb_fields()
        elif self.active_category == 'prepositions':
            if self.active_mode == 'words':
                selected = [p for p in PREPOSITIONS.values() if p.group in groups]
            else:
                selected = make_preposition_sentences(groups)
        elif self.active_mode == "words":
            selected = [(latin, polish) for name in WORD_GROUPS if name in groups
                        for latin, polish in WORD_GROUPS[name]]
        elif self.active_mode == "forms":
            selected = [noun for noun in NOUNS.values() if noun.group in groups]
            self.random_forms = {}
            if self.forms_scope.get() == "random":
                for noun in selected:
                    candidates = [(case, number) for number in ("sg", "pl")
                                  for case in CASES if (case, number) not in
                                  {("nom", "sg"), ("gen", "sg")}]
                    available = []
                    for spec in candidates:
                        try:
                            decline(noun, *spec)
                        except ValueError:
                            continue
                        available.append(spec)
                    if not available:
                        messagebox.showerror("Odmiana niedostępna",
                                             f"Brak dodatkowego przypadku dla {noun.latin}.")
                        return
                    self.random_forms[noun.latin] = random.choice(available)
            self.forms_specs = self._specs_for_noun(selected[0]) if selected else []
            try:
                for noun in selected:
                    decline(noun, "nom", "sg")
                    decline(noun, "gen", "sg")
            except ValueError as exc:
                messagebox.showerror("Odmiana niedostępna", str(exc) + "\nZmień zakres lub grupę.")
                return
            self._build_forms_fields()
        else:
            selected = make_questions(groups)
        if len(selected) > 50:
            selected = random.sample(selected, 50)
        if not selected:
            messagebox.showwarning("Brak pytań", "Brak ćwiczeń dla wybranych grup w tym trybie.")
            return
        # Migawka konfiguracji zapobiega mieszaniu historii po zmianie ustawien.
        options = {}
        if self.active_mode == 'words':
            options['direction'] = {'nouns': self.direction.get(), 'verbs': self.verb_direction.get(),
                                    'prepositions': self.prep_direction.get()}[self.active_category]
        elif self.active_mode == 'forms':
            options['scope'] = self.forms_scope.get()
        elif self.active_category == 'verbs' and self.active_mode == 'conjugation':
            options['scope'] = self.verb_scope.get()
        self.session_config = {'mode': self.active_mode, 'groups': sorted(groups), 'options': options}
        if self.active_category != 'nouns':
            self.session_config['category'] = self.active_category
        labels = {'words': 'Tłumaczenia', 'forms': 'Odmiana', 'sentences': 'Zdania',
                  'conjugation': 'Koniugacja – praesens activi',
                  'verb_sentences': 'Zdania z czasownikami',
                  'prep_sentences': 'Zdania z przyimkami'}
        option_label = ({'nouns': self.direction.get(), 'verbs': self.verb_direction.get(),
                         'prepositions': self.prep_direction.get()}[self.active_category] if self.active_mode == 'words' else
                        self.forms_scope.get() if self.active_mode == 'forms' else
                        self.verb_scope.get() if self.active_mode == 'conjugation' else '')
        self.session_label = labels.get(self.active_mode, self.active_mode) + ' | ' + ', '.join(sorted(groups))
        if option_label:
            self.session_label += ' | ' + option_label
        self.session_options = {'repetitions_enabled': self.repeat_errors.get(),
                                'hints_enabled': self.show_case.get() if self.active_mode == 'sentences' else False}
        source_groups = {'nouns': WORD_GROUPS, 'verbs': VERB_GROUPS,
                         'prepositions': PREPOSITION_GROUPS}[self.active_category]
        self.session_material = material_fingerprint(
            [latin for group in groups for latin, *_ in source_groups[group]])
        self.session_questions = len(selected)
        self.first_try_correct = 0
        self.direction_counts = {'pl_la': 0, 'la_pl': 0}
        self.field_errors = {}
        self.reveals = 0
        self.session_saved = False
        self.deck = list(selected)
        random.shuffle(self.deck)
        self.pending_retry = []
        self.question_index = 0
        self.current = None
        self.correct = self.wrong = self.asked = 0
        self.progress.set("Poprawne: 0   |   Błędne: 0   |   Próby: 0")
        mode_name = {"words": "słówka", "sentences": "zdania", "forms": "odmiana",
                     "conjugation": "koniugacja", "verb_sentences": "zdania z czasownikami",
                     "prep_sentences": "zdania z przyimkami"}[self.active_mode]
        self.status.set(f"Tryb: {mode_name}. "
                        f"Pytań w rundzie: {len(selected)}. Losowe szablony i kolejność.")
        self.next_question()

    def _queue_retry(self):
        """Zapamietaj blad; powtorka po co najmniej 3 innych pytaniach, jesli sa."""
        if self.session_options.get('repetitions_enabled', False):
            # Nastepne pytanie ma indeks question_index + 1.
            self.pending_retry.append((self.current, self.question_index + 4))

    def _draw_question(self):
        """Losowo przeplataj powtorki z nowymi pytaniami."""
        if not self.session_options.get('repetitions_enabled', False):
            self.pending_retry.clear()
        eligible = [i for i, (_, due) in enumerate(self.pending_retry)
                    if due <= self.question_index + 1]
        if eligible and (not self.deck or random.random() < 0.30):
            index = random.choice(eligible)
            question, _ = self.pending_retry.pop(index)
            return question, True
        if self.deck:
            return self.deck.pop(), False
        if self.pending_retry:
            # Koniec nowej puli: wyjatkowo przy malej liczbie pytan
            # nie da sie zagwarantowac 3 roznych pytan pomiedzy powtorkami.
            index = random.randrange(len(self.pending_retry))
            question, _ = self.pending_retry.pop(index)
            return question, True
        return None, False

    def next_question(self):
        if self.active_mode is None:
            self.status.set("Najpierw kliknij «Rozpocznij / zresetuj».")
            return
        # Nie pozwalaj ominac pytania przed udzieleniem odpowiedzi.
        if self.current is not None and not self.checked:
            return
        self.current, repeated = self._draw_question()
        self.current_repeated = repeated
        if self.current is None:
            self._save_finished_session()
            self.question_label.set("Koniec rundy")
            self.prompt.set("Dobra robota!")
            self.polish_sentence.set("")
            self.hint.set("")
            self.feedback.set("Kliknij «Rozpocznij / zresetuj», by zacząć następną rundę.")
            self.explanation.set("")
            self.checked = True
            self._update_buttons()
            return
        self.question_index += 1
        if repeated:
            self.status.set("Powtórka wcześniejszego błędu — spróbuj przypomnieć sobie odpowiedź.")
        else:
            self.status.set("Nowe pytanie. Po odpowiedzi naciśnij Enter, aby przejść dalej.")
        self.checked = False
        self.answer_entry.delete(0, tk.END)
        for field in self.verb_form_entries.values():
            field.configure(state='normal', foreground='#27364a')
            field.delete(0, tk.END)
        for field in self.forms_entries.values():
            field.configure(state="normal")
            field.delete(0, tk.END)
            field.configure(foreground="#27364a")
        self.feedback.set("")
        self.explanation.set("")
        self.feedback_label.configure(foreground="#27364a")
        if self.active_mode == 'words' and self.active_category == 'prepositions':
            prep = self.current
            direction = self.session_config['options']['direction']
            self.current_direction = random.choice(('pl_la','la_pl')) if direction == 'mixed' else direction
            self.question_label.set('Przetłumacz przyimek na łacinę' if self.current_direction == 'pl_la'
                                    else 'Przetłumacz przyimek na polski')
            self.prompt.set(prep.polish.replace(';', ' / ') if self.current_direction == 'pl_la' else prep.latin)
            self.polish_sentence.set('Rekcja: ' + ' / '.join(CASES[c] for c in prep.cases))
            self.hint.set('')
        elif self.active_mode == "words":
            latin, polish = self.current
            direction = self.session_config['options']['direction']
            self.current_direction = random.choice(("pl_la", "la_pl")) if direction == "mixed" else direction
            self.question_label.set("Przetłumacz na łacinę" if self.current_direction == "pl_la"
                                    else "Przetłumacz na polski")
            self.prompt.set(polish.replace(";", " /") if self.current_direction == "pl_la" else latin)
            self.polish_sentence.set("")
            self.hint.set("")
        elif self.active_mode == 'conjugation':
            verb = self.current
            new_specs = self._specs_for_verb(verb)
            if new_specs != self.verb_forms_specs:
                self.verb_forms_specs = new_specs
                self._build_verb_fields()
            self.question_label.set('Odmień czasownik – Praesens indicativi activi')
            self.prompt.set(verb.polish.replace(';', ' /'))
            self.polish_sentence.set(verb.group)
            self.hint.set('Wpisz sześć form osobowych.' if len(self.verb_forms_specs) == 6
                          else 'Wpisz 1. i 2. osobę liczby pojedynczej oraz jedną losową formę.')
        elif self.active_mode == 'prep_sentences':
            q = self.current
            self.question_label.set('Wpisz łaciński przyimek w odpowiednim zdaniu')
            self.prompt.set(q.sentence)
            self.polish_sentence.set(q.polish_sentence)
            self.hint.set('Wymagany przypadek: ' + CASES[q.case])
        elif self.active_mode == 'verb_sentences':
            q = self.current
            self.question_label.set('Przetłumacz czasownik i dobierz osobę w czasie teraźniejszym')
            self.prompt.set(q.sentence)
            self.polish_sentence.set(q.polish_sentence)
            self.hint.set(f'Słowo do przetłumaczenia: {q.polish_hint} • {PERSONS[q.person]}')
        elif self.active_mode == "forms":
            noun = self.current
            # W wariancie losowym zestaw pól może być inny dla każdego rzeczownika.
            new_specs = self._specs_for_noun(noun)
            if new_specs != self.forms_specs:
                self.forms_specs = new_specs
                self._build_forms_fields()
            self.question_label.set("Podaj łacińskie formy rzeczownika")
            self.prompt.set(noun.polish.replace(";", " /"))
            self.polish_sentence.set(f"{noun.group}   •   rodzaj: {noun.gender}")
            self.forms_available = []
            for spec, entry in self.forms_entries.items():
                try:
                    decline(noun, *spec)
                except ValueError:
                    entry.configure(state="disabled")
                else:
                    self.forms_available.append(spec)
            unavailable = len(self.forms_available) != len(self.forms_specs)
            self.hint.set("Wpisz formy w polach. Nom. i Gen. lp. są obowiązkowe."
                          + (" Trzecia forma jest losowana osobno dla każdego rzeczownika."
                             if self.forms_scope.get() == "random" else "")
                          + (" Niedostępne formy pominięto (np. deus w lm.)." if unavailable else ""))
        else:
            q = self.current
            self.question_label.set("Przetłumacz polski rzeczownik i wpisz poprawną formę łacińską")
            self.prompt.set(q.sentence)
            self.polish_sentence.set(q.polish_sentence)
            self._update_case_hint()
        self._update_buttons()
        if self.active_mode == 'conjugation':
            self.verb_form_entries[self.verb_forms_specs[0]].focus_set()
        elif self.active_mode == "forms":
            self.forms_entries[self.forms_specs[0]].focus_set()
        else:
            self.answer_entry.focus_set()

    def expected(self):
        if self.current is None:
            return ""
        if self.active_mode in ("sentences", "verb_sentences", "prep_sentences"):
            return self.current.expected
        if self.active_mode == 'conjugation':
            return '; '.join(f'{PERSONS[i]}: {conjugate(self.current,i)}' for i in self.verb_forms_specs)
        if self.active_mode == "forms":
            return "; ".join(f"{FORM_CASE_LABELS[c]} {NUMBERS[n]}: {decline(self.current, c, n)}"
                             for c, n in self.forms_available)
        if self.active_category == 'prepositions':
            return self.current.latin if self.current_direction == 'pl_la' else self.current.polish.replace(';',' / ')
        latin, polish = self.current
        return latin if self.current_direction == "pl_la" else polish.replace(";", " / ")

    def check_answer(self):
        if self.current is None or self.checked:
            return
        if self.active_mode == 'conjugation':
            answers = {i: normalized(self.verb_form_entries[i].get()) for i in self.verb_forms_specs}
            if not any(answers.values()):
                self.feedback.set('Wpisz formy albo wybierz «Pokaż odpowiedź».')
                return
            mistakes = []
            for i, answer in answers.items():
                expected = normalized(conjugate(self.current, i))
                ok = answer == expected
                self.verb_form_entries[i].configure(foreground='#16804d' if ok else '#b34236')
                if not ok:
                    mistakes.append(f'{PERSONS[i]}: {expected}')
                    key = f'person_{i+1}'
                    self.field_errors[key] = self.field_errors.get(key, 0) + 1
            self._finish(correct=not mistakes, revealed=False, detail='; '.join(mistakes))
            return
        if self.active_mode == "forms":
            answers = {spec: normalized(self.forms_entries[spec].get()) for spec in self.forms_available}
            if not any(answers.values()):
                self.feedback.set("Wpisz formy albo wybierz «Pokaż odpowiedź».")
                return
            mistakes = []
            for spec, answer in answers.items():
                expected = normalized(decline(self.current, *spec))
                ok = answer == expected
                self.forms_entries[spec].configure(foreground="#16804d" if ok else "#b34236")
                if not ok:
                    mistakes.append(f"{FORM_CASE_LABELS[spec[0]]} {NUMBERS[spec[1]]}: {expected}")
            for spec, answer in answers.items():
                if answer != normalized(decline(self.current, *spec)):
                    key = f'{spec[0]}_{spec[1]}'
                    self.field_errors[key] = self.field_errors.get(key, 0) + 1
            self._finish(correct=not mistakes, revealed=False, detail="; ".join(mistakes))
            return
        answer = normalized(self.answer_entry.get())
        if not answer:
            self.feedback.set("Wpisz odpowiedź albo wybierz «Pokaż odpowiedź».")
            return
        if self.active_mode in ("sentences", "verb_sentences", "prep_sentences"):
            if self.active_mode == 'prep_sentences':
                prep = PREPOSITIONS[self.current.latin]
                correct = answer in [normalized(x) for x in (prep.latin, *prep.variants)]
            else:
                correct = answer == normalized(self.current.expected)
        elif self.active_category == 'prepositions':
            prep = self.current
            if self.current_direction == 'pl_la':
                # Zbieżne znaczenia polskie są poprawne dla kilku przyimków
                # (np. circa i circum = wokół), więc nie odrzucamy synonimów.
                glosses = set(translations(prep.polish))
                accepted = [normalized(candidate)
                            for other in PREPOSITIONS.values()
                            if glosses.intersection(translations(other.polish))
                            for candidate in (other.latin, *other.variants)]
            else:
                accepted = translations(prep.polish)
            correct = answer in accepted
        else:
            latin, polish = self.current
            accepted = [normalized(latin)] if self.current_direction == "pl_la" else translations(polish)
            correct = answer in accepted
        self._finish(correct=correct, revealed=False)

    def reveal_answer(self):
        if self.current is not None and not self.checked:
            self._finish(correct=False, revealed=True)

    def _finish(self, correct, revealed, detail=None):
        """Pokaz wynik i odblokuj Nastepne po kazdej odpowiedzi."""
        self.checked = True
        self.asked += 1
        if not self.current_repeated and correct:
            self.first_try_correct += 1
        if revealed:
            self.reveals += 1
            if self.active_mode == 'conjugation':
                for i in self.verb_forms_specs:
                    key = f'person_{i+1}'
                    self.field_errors[key] = self.field_errors.get(key, 0) + 1
            if self.active_mode == 'forms':
                for spec in self.forms_available:
                    key = f'{spec[0]}_{spec[1]}'
                    self.field_errors[key] = self.field_errors.get(key, 0) + 1
        if self.active_mode == 'words':
            self.direction_counts[self.current_direction] += 1
        if correct:
            self.correct += 1
            self.feedback.set("✓ Poprawnie!")
            self.feedback_label.configure(foreground="#16804d")
        else:
            self.wrong += 1
            self.feedback.set(("Odpowiedź: " if revealed else "✗ Błąd. Poprawna odpowiedź: ")
                              + (detail if detail is not None else self.expected()))
            self.feedback_label.configure(foreground="#b34236")
            self._queue_retry()
            if self.session_options.get('repetitions_enabled', False):
                self.status.set("Zadanie wróci później w losowym momencie. Naciśnij Enter, by przejść dalej.")
            else:
                self.status.set("Naciśnij Enter, by przejść do następnego zadania.")
        if self.active_mode == "sentences":
            q = self.current
            self.explanation.set(f"{q.latin} → {q.expected}  •  {CASES[q.case]}, {NUMBERS[q.number]}"
                                 f"  •  {q.group}")
        elif self.active_mode == 'prep_sentences':
            q = self.current
            self.explanation.set(f'{q.latin} + {CASES[q.case]} • {q.group}')
        elif self.active_mode == 'verb_sentences':
            q = self.current
            self.explanation.set(f'{q.latin} → {q.expected} • {PERSONS[q.person]} • {q.group}')
        elif self.active_mode == 'conjugation':
            self.explanation.set(f'{self.current.latin}, {self.current.infinitive} • '
                                 f'{self.current.group} • Praesens indicativi activi')
        elif self.active_mode == "forms":
            self.explanation.set(f"Hasło słownikowe: {self.current.latin}, {self.current.genitive} "
                                 f"• {self.current.gender} • {self.current.group}")
        elif self.active_category == 'prepositions':
            self.explanation.set(self.current.note)
        else:
            self.explanation.set("")
        self.progress.set(f"Poprawne: {self.correct}   |   Błędne: {self.wrong}   |   Próby: {self.asked}")
        self._update_buttons()

    def _save_finished_session(self):
        if self.session_saved or not self.session_config:
            return
        result = {
            'questions': self.session_questions,
            'correct': self.correct,
            'wrong': self.wrong,
            'attempts': self.asked,
            'first_try_correct': self.first_try_correct,
            'reveals': self.reveals,
            'material_fingerprint': self.session_material,
            'material_word_count': len(set(
                latin for group in self.session_config['groups']
                for latin, *_ in {'nouns': WORD_GROUPS, 'verbs': VERB_GROUPS,
                                  'prepositions': PREPOSITION_GROUPS}[self.active_category][group])),
            'options_used': dict(self.session_options),
            'direction_attempts': dict(self.direction_counts) if self.active_mode == 'words' else {},
            'field_errors': dict(self.field_errors) if self.active_mode in ('forms', 'conjugation') else {}
        }
        try:
            save_completed(self.session_config, self.session_label, result)
        except (OSError, ValueError) as exc:
            messagebox.showerror('Błąd zapisu statystyk', str(exc))
        else:
            self.session_saved = True

    def show_statistics(self):
        """Lista konfiguracji i wykres postepu, bez dodatkowych bibliotek."""
        try:
            lessons = load_history()['lessons']
        except (OSError, ValueError) as exc:
            messagebox.showerror('Błąd odczytu statystyk', str(exc))
            return
        window = tk.Toplevel(self)
        window.title('Historia nauki łaciny')
        window.geometry('900x750')
        window.minsize(650, 700)
        frame = ttk.Frame(window, padding=14)
        frame.pack(fill='both', expand=True)
        ttk.Label(frame, text='Statystyki ukończonych lekcji', style='Title.TLabel').pack(anchor='w', pady=(0, 10))
        if not lessons:
            ttk.Label(frame, text='Brak ukończonych lekcji. Zakończ rundę, aby zapisać pierwszy wynik.').pack(anchor='w')
            return
        # Starsze sesje rzeczowników nie mają pola 'category'.
        # Domyślnie traktujemy je jako rzeczowniki, nie zmieniając JSON
        # ani starych kluczy historii.
        def category_name(lesson):
            category = lesson.get('config', {}).get('category', 'nouns')
            return {'nouns': 'Rzeczowniki', 'verbs': 'Czasowniki', 'prepositions': 'Przyimki'}.get(
                category, str(category).replace('_', ' ').capitalize())

        def stat_label(key, lesson):
            name = lesson.get('label', key)
            section = category_name(lesson)
            if not name.startswith(section + ' | '):
                name = section + ' | ' + name
            return f"{name} ({len(lesson.get('sessions', []))} lekcji)"

        def sort_entries(history):
            return sorted(history.items(),
                          key=lambda pair: (category_name(pair[1]),
                                            pair[1].get('label', '')))

        entries = sort_entries(lessons)
        labels = [stat_label(key, item) for key, item in entries]
        ttk.Label(frame, text='Wybierz konfigurację:').pack(anchor='w')
        selector = ttk.Combobox(frame, state='readonly', values=labels)
        selector.pack(fill='x', pady=(2, 10))
        info = ttk.Label(frame, text='', font=('Arial', 11))
        info.pack(anchor='w', pady=(0, 8))
        chart = tk.Canvas(frame, height=215, background='white', highlightthickness=1,
                          highlightbackground='#d4dae2')
        chart.pack(fill='x', pady=(0, 12))
        ttk.Label(frame, text='Historia sesji (najnowsze na górze):').pack(anchor='w')
        columns = ('date', 'questions', 'correct', 'wrong', 'attempts', 'accuracy', 'first_try', 'words')
        table_frame = ttk.Frame(frame)
        table_frame.pack(fill='both', expand=True)
        table = ttk.Treeview(table_frame, columns=columns, show='headings', height=11)
        headings = ('Data', 'Pytań', 'Popr.', 'Błędów', 'Prób', 'Skut. %', '1. próba %', 'Słów')
        widths = (175, 65, 65, 65, 65, 85, 95, 65)
        for col, heading, width in zip(columns, headings, widths):
            table.heading(col, text=heading)
            table.column(col, width=width, minwidth=50, anchor='center')
        table.pack(side='left', fill='both', expand=True)
        scrollbar = ttk.Scrollbar(table_frame, command=table.yview)
        scrollbar.pack(side='right', fill='y')
        table.configure(yscrollcommand=scrollbar.set)
        actions = ttk.Frame(frame)
        actions.pack(fill='x', pady=(9, 0))
        details = ttk.Label(frame, text='', wraplength=850)
        details.pack(anchor='w', pady=(8, 0))

        def selected_session(_event=None):
            row = table.selection()
            if not row:
                return
            entry = displayed_sessions[int(table.item(row[0], 'tags')[0])]
            extras = []
            if entry.get('field_errors'):
                extras.append('Błędy form: ' + ', '.join(
                    f'{k}: {v}' for k, v in sorted(entry['field_errors'].items())))
            if entry.get('direction_attempts'):
                extras.append('Kierunki (próby): ' + ', '.join(
                    f'{k}: {v}' for k, v in entry['direction_attempts'].items()))
            extras.append(f"Pokazane odpowiedzi: {entry.get('reveals', 0)}")
            extras.append('Powtórki: ' + ('tak' if entry.get('options_used', {}).get('repetitions_enabled') else 'nie'))
            details.config(text='  |  '.join(extras))

        displayed_sessions = []

        def redraw(_event=None):
            nonlocal displayed_sessions
            if selector.current() < 0 or not entries:
                return
            item = entries[selector.current()][1]
            department = category_name(item)
            sessions = item.get('sessions', [])
            displayed_sessions = list(reversed(sessions))
            for row in table.get_children():
                table.delete(row)
            for i, session in enumerate(displayed_sessions):
                table.insert('', 'end', tags=(str(i),), values=(
                    session['completed_at'][:19].replace('T', ' '), session['questions'],
                    session['correct'], session['wrong'], session['attempts'],
                    f"{session['accuracy']:.1f}", f"{session['first_try_accuracy']:.1f}",
                    session.get('material_word_count', '-')))
            if sessions:
                average = sum(s['accuracy'] for s in sessions) / len(sessions)
                recent = sessions[-1]
                info.config(text=f"Dział: {department}   |   Ukończone lekcje: {len(sessions)}   |   Średnia skuteczność: {average:.1f}%"
                                 f"   |   Ostatni wynik: {recent['accuracy']:.1f}%"
                                 f"   |   Pierwsze próby: {recent['first_try_accuracy']:.1f}%")
            else:
                info.config(text='Brak zapisanych lekcji dla tej konfiguracji.')
            details.config(text='Kliknij wiersz, aby zobaczyć szczegóły lekcji.')
            draw_chart(sessions)

        def draw_chart(sessions):
            chart.delete('all')
            width = max(chart.winfo_width(), 500)
            height = 215
            left, right, top, bottom = 46, width - 18, 18, height - 28
            for percent in (0, 25, 50, 75, 100):
                y = bottom - (bottom - top) * percent / 100
                chart.create_line(left, y, right, y, fill='#e2e7ed')
                chart.create_text(left - 9, y, text=str(percent), anchor='e', fill='#697789')
            if not sessions:
                return
            for key, color in (('accuracy', '#146cba'), ('first_try_accuracy', '#259366')):
                points = []
                for i, session in enumerate(sessions):
                    x = left + (right - left) * (i / max(1, len(sessions) - 1))
                    y = bottom - (bottom - top) * session[key] / 100
                    points.extend((x, y))
                if len(points) >= 4:
                    chart.create_line(*points, fill=color, width=2)
                for x, y in zip(points[::2], points[1::2]):
                    chart.create_oval(x-3, y-3, x+3, y+3, fill=color, outline=color)
            chart.create_text(left, height - 8, text='Niebieski: skuteczność prób', anchor='w', fill='#146cba')
            chart.create_text(right, height - 8, text='Zielony: pierwsza próba', anchor='e', fill='#259366')

        def reload_entries(preferred_key=None):
            nonlocal entries
            try:
                current = load_history()['lessons']
            except (OSError, ValueError) as exc:
                messagebox.showerror('Błąd odczytu statystyk', str(exc), parent=window)
                return
            entries = sort_entries(current)
            selector['values'] = [stat_label(key, item) for key, item in entries]
            if not entries:
                selector.set('')
                info.config(text='Brak zapisanych ukończonych lekcji.')
                details.config(text='')
                for row in table.get_children():
                    table.delete(row)
                draw_chart([])
                return
            index = next((i for i, (key, _) in enumerate(entries) if key == preferred_key), 0)
            selector.current(index)
            redraw()

        def remove_selected_session():
            if selector.current() < 0 or not table.selection():
                messagebox.showinfo('Wybierz rekord', 'Najpierw zaznacz wynik w tabeli.', parent=window)
                return
            key = entries[selector.current()][0]
            selected = table.selection()[0]
            display_index = int(table.item(selected, 'tags')[0])
            source_index = len(entries[selector.current()][1]['sessions']) - 1 - display_index
            if not messagebox.askyesno('Usuń rekord',
                    'Usunąć wybrany wynik lekcji? Tej operacji nie można cofnąć.', parent=window):
                return
            try:
                delete_session(key, source_index)
            except (OSError, ValueError, IndexError, KeyError) as exc:
                messagebox.showerror('Błąd usuwania', str(exc), parent=window)
                return
            reload_entries(key)

        def remove_selected_lesson():
            if selector.current() < 0:
                return
            key, lesson = entries[selector.current()]
            if not messagebox.askyesno('Reset statystyki',
                    f"Usunąć CAŁĄ historię konfiguracji:\n{category_name(lesson)} | {lesson.get('label', key)}?\n"
                    'Tej operacji nie można cofnąć.', parent=window):
                return
            try:
                delete_lesson(key)
            except (OSError, ValueError, KeyError) as exc:
                messagebox.showerror('Błąd resetowania', str(exc), parent=window)
                return
            reload_entries()

        ttk.Button(actions, text='Usuń zaznaczony rekord', command=remove_selected_session).pack(side='left')
        ttk.Button(actions, text='Resetuj historię tej lekcji', command=remove_selected_lesson).pack(side='left', padx=10)
        table.bind('<<TreeviewSelect>>', selected_session)
        selector.bind('<<ComboboxSelected>>', redraw)
        chart.bind('<Configure>', lambda _event: draw_chart(entries[selector.current()][1]['sessions'])
                   if selector.current() >= 0 else None)
        selector.current(0)
        redraw()

    def _update_buttons(self):
        active = self.current is not None
        self.check_button.configure(state="normal" if active and not self.checked else "disabled")
        self.show_button.configure(state="normal" if active and not self.checked else "disabled")
        self.next_button.configure(state="normal" if active and self.checked else "disabled")
        for spec, entry in self.forms_entries.items():
            entry.configure(state="normal" if active and not self.checked and self.active_mode == 'forms'
                            and spec in self.forms_available else "disabled")
        for i, entry in self.verb_form_entries.items():
            entry.configure(state='normal' if active and not self.checked
                            and self.active_mode == 'conjugation' and i in self.verb_forms_specs else 'disabled')

    def _enter(self, _event):
        if self.current is not None:
            self.next_question() if self.checked else self.check_answer()


if __name__ == "__main__":
    LatinTrainer().mainloop()
