"""Przegląd tabel odmiany – osobne okno, gotowe na przyszłe działy."""
import tkinter as tk
from tkinter import ttk
from latin_data import WORD_GROUPS
from latin_practice import NOUNS, CASES, decline
from latin_verbs import VERBS, VERB_GROUPS, PERSONS, conjugate


def show_study(parent):
    window = tk.Toplevel(parent)
    window.title('Nauka – tabele łacińskie')
    window.geometry('900x760')
    window.minsize(690, 570)
    outer = ttk.Frame(window, padding=14)
    outer.pack(fill='both', expand=True)
    ttk.Label(outer, text='Nauka – tabele i wzorce odmiany', style='Title.TLabel').pack(anchor='w', pady=(0, 8))
    tabs = ttk.Notebook(outer)
    tabs.pack(fill='both', expand=True)
    noun_tab = ttk.Frame(tabs, padding=10)
    verb_tab = ttk.Frame(tabs, padding=10)
    tabs.add(noun_tab, text='Rzeczowniki')
    tabs.add(verb_tab, text='Czasowniki')

    def table(parent_frame, columns, labels, widths):
        holder = ttk.Frame(parent_frame)
        holder.pack(fill='both', expand=True, pady=(6, 4))
        tree = ttk.Treeview(holder, columns=columns, show='headings', selectmode='browse')
        for col, label, width in zip(columns, labels, widths):
            tree.heading(col, text=label)
            tree.column(col, width=width, minwidth=65, anchor='center')
        tree.pack(side='left', fill='both', expand=True)
        sb = ttk.Scrollbar(holder, orient='vertical', command=tree.yview)
        sb.pack(side='right', fill='y')
        tree.configure(yscrollcommand=sb.set)
        return tree

    def select_area(tab, group_names, items):
        top = ttk.Frame(tab)
        top.pack(fill='x')
        ttk.Label(top, text='Zestaw:').pack(side='left', padx=(0, 6))
        group = ttk.Combobox(top, state='readonly', values=list(group_names), width=29)
        group.pack(side='left', padx=(0, 12))
        ttk.Label(top, text='Hasło:').pack(side='left', padx=(0, 6))
        word = ttk.Combobox(top, state='readonly', width=32)
        word.pack(side='left', fill='x', expand=True)
        return group, word

    ng, nw = select_area(noun_tab, WORD_GROUPS, NOUNS)
    noun_info = ttk.Label(noun_tab, text='', font=('Arial', 11))
    noun_info.pack(anchor='w', pady=(12, 0))
    nt = table(noun_tab, ('case','sg','pl'), ('Przypadek','Liczba pojedyncza','Liczba mnoga'), (205, 240, 240))
    ttk.Label(noun_tab, text='Wyjątki i warianty (np. deus w liczbie mnogiej) mogą być pominięte.').pack(anchor='w')

    def noun_selected(_=None):
        for row in nt.get_children(): nt.delete(row)
        name = nw.get().split(' — ', 1)[0]
        noun = NOUNS.get(name)
        if noun is None: return
        noun_info.configure(text=f'{noun.latin}, {noun.genitive}  •  rodzaj {noun.gender}  •  {noun.polish}')
        for case, label in CASES.items():
            forms = []
            for number in ('sg','pl'):
                try: forms.append(decline(noun,case,number))
                except ValueError: forms.append('—')
            nt.insert('', 'end', values=(label,*forms))

    def noun_group(_=None):
        words = [f'{latin} — {polish}' for latin, polish in WORD_GROUPS.get(ng.get(), [])]
        nw['values'] = words
        if words: nw.current(0)
        noun_selected()

    ng.bind('<<ComboboxSelected>>',noun_group)
    nw.bind('<<ComboboxSelected>>',noun_selected)
    if WORD_GROUPS: ng.current(0); noun_group()

    vg, vw = select_area(verb_tab, VERB_GROUPS, VERBS)
    verb_info = ttk.Label(verb_tab, text='', font=('Arial', 11))
    verb_info.pack(anchor='w', pady=(12, 0))
    vt = table(verb_tab, ('person','form'), ('Osoba','Praesens indicativi activi'), (250, 350))
    ttk.Label(verb_tab, text='Formy bez oznaczania długości samogłosek; na razie tylko czas teraźniejszy, strona czynna.').pack(anchor='w')

    def verb_selected(_=None):
        for row in vt.get_children(): vt.delete(row)
        index = vw.current()
        entries = VERB_GROUPS.get(vg.get(), [])
        verb = VERBS.get(entries[index][0]) if 0 <= index < len(entries) else None
        if verb is None: return
        verb_info.configure(text=f'{verb.latin}, {verb.infinitive}  •  {verb.polish}  •  {verb.group}')
        for i, label in enumerate(PERSONS):
            vt.insert('', 'end', values=(label, conjugate(verb,i)))

    def verb_group(_=None):
        words = [f'{infinitive} — {polish}' for latin, infinitive, polish, _stem in VERB_GROUPS.get(vg.get(), [])]
        vw['values'] = words
        if words: vw.current(0)
        verb_selected()

    vg.bind('<<ComboboxSelected>>',verb_group)
    vw.bind('<<ComboboxSelected>>',verb_selected)
    if VERB_GROUPS: vg.current(0); verb_group()
    return window
