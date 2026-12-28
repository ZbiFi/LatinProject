"""Przegląd tabel odmiany – osobne okno, gotowe na przyszłe działy."""
import tkinter as tk
from tkinter import ttk
from latin_data import WORD_GROUPS
from latin_practice import NOUNS, CASES, decline
from latin_verbs import VERBS, VERB_GROUPS, PERSONS, conjugate
from latin_prepositions import PREPOSITION_GROUPS, PREPOSITIONS, DUAL_CASE_NOTES
from latin_adjectives import ADJECTIVE_GROUPS, ADJECTIVES, GENDERS, decline_adjective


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
    prep_tab = ttk.Frame(tabs, padding=10)
    tabs.add(noun_tab, text='Rzeczowniki')
    tabs.add(verb_tab, text='Czasowniki')
    tabs.add(prep_tab, text='Przyimki')
    adj_tab = ttk.Frame(tabs, padding=10)
    tabs.add(adj_tab, text='Przymiotniki')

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
    ttk.Label(prep_tab, text='Przyimki są nieodmienne, lecz wymagają określonego przypadku rzeczownika.',
              wraplength=800).pack(anchor='w', pady=(0, 7))
    ttk.Label(prep_tab, text='Accusativus = biernik; Ablativus = ablatyw (np. z kim? gdzie?).',
              wraplength=800).pack(anchor='w', pady=(0, 8))
    pg, pw = select_area(prep_tab, PREPOSITION_GROUPS, PREPOSITIONS)
    prep_details = ttk.Label(prep_tab, text='', wraplength=800, justify='left', font=('Arial', 11))
    prep_details.pack(anchor='w', pady=(12, 8))
    pt = table(prep_tab, ('latin','polish','cases'),
               ('Łaciński przyimek','Polskie znaczenia','Wymagany przypadek'), (155,350,240))
    ttk.Label(prep_tab, text='Uwaga: in i sub + Acc. zwykle oznacza ruch (dokąd?), a + Abl. miejsce (gdzie?). '
              'Super i subter też łączą się z oboma przypadkami; ich znaczenia są mniej symetryczne.',
              wraplength=780, justify='left').pack(anchor='w', pady=(5, 0))

    def prep_group(_=None):
        for row in pt.get_children(): pt.delete(row)
        for latin, polish, case, note, aliases in PREPOSITION_GROUPS.get(pg.get(), []):
            prep = PREPOSITIONS[latin]
            cases = ' + '.join('Accusativus' if x == 'acc' else 'Ablativus' for x in prep.cases)
            pt.insert('', 'end', values=(latin + (f' ({"/".join(aliases)})' if aliases else ''),
                                         polish.replace(';',' / '), cases))
        choices = [item[0] for item in PREPOSITION_GROUPS.get(pg.get(), [])]
        pw['values'] = choices
        if choices: pw.current(0)
        prep_selected()

    def prep_selected(_=None):
        prep = PREPOSITIONS.get(pw.get())
        if prep is None: return
        detail = f'{prep.latin} — {prep.polish.replace(";", " / ")}\n'
        if prep.latin in DUAL_CASE_NOTES:
            detail += '\n'.join(DUAL_CASE_NOTES[prep.latin])
        else:
            detail += ('Accusativus' if prep.cases == ('acc',) else 'Ablativus') + ': ' + prep.note
        prep_details.config(text=detail)
        for row in pt.get_children():
            if pt.set(row, 'latin').split(' ')[0] == prep.latin:
                if pt.selection() != (row,):
                    pt.selection_set(row)
                pt.see(row)
                break

    def prep_table_click(_=None):
        selected = pt.selection()
        if selected:
            word = pt.set(selected[0], 'latin').split(' ')[0]
            options = list(pw['values'])
            if word in options:
                pw.current(options.index(word))
                prep_selected()

    pg.bind('<<ComboboxSelected>>', prep_group)
    pw.bind('<<ComboboxSelected>>', prep_selected)
    pt.bind('<<TreeviewSelect>>', prep_table_click)
    if PREPOSITION_GROUPS: pg.current(0); prep_group()
    ttk.Label(adj_tab,text='Przymiotnik zgadza się z rzeczownikiem w rodzaju, liczbie i przypadku. '
              'Nie musi mieć tej samej końcówki: np. bonus poeta (męski), bonum corpus (nijaki).',
              wraplength=800,justify='left').pack(anchor='w',pady=(0,8))
    ag,aw = select_area(adj_tab,ADJECTIVE_GROUPS,ADJECTIVES)
    adj_info=ttk.Label(adj_tab,text='',wraplength=800,justify='left',font=('Arial',11))
    adj_info.pack(anchor='w',pady=(10,5))
    adj_table=table(adj_tab,('case','sg_m','sg_f','sg_n','pl_m','pl_f','pl_n'),
        ('Przypadek','lp. m','lp. f','lp. n','lm. m','lm. f','lm. n'),
        (155,94,94,94,94,94,94))

    def adj_selected(_=None):
        for row in adj_table.get_children(): adj_table.delete(row)
        entries=ADJECTIVE_GROUPS.get(ag.get(),[])
        idx=aw.current()
        if not (0<=idx<len(entries)): return
        adj=ADJECTIVES[entries[idx][0]]
        adj_info.configure(text=f'{adj.dictionary} • {adj.polish}\n{adj.note}')
        for case,label in CASES.items():
            adj_table.insert('','end',values=(label,*(decline_adjective(adj,case,n,g)
                            for n in ('sg','pl') for g in GENDERS)))

    def adj_group(_=None):
        aw['values']=[f'{ADJECTIVES[e[0]].dictionary} — {e[5]}' for e in ADJECTIVE_GROUPS.get(ag.get(),[])]
        if aw['values']: aw.current(0)
        adj_selected()

    ag.bind('<<ComboboxSelected>>',adj_group)
    aw.bind('<<ComboboxSelected>>',adj_selected)
    if ADJECTIVE_GROUPS: ag.current(0); adj_group()
    ttk.Label(adj_tab,text='m = masculinum, f = femininum, n = neutrum. Formy stopnia równego. '
              'Dla i-tematów III deklinacji w Acc. lm. m/f dopuszczane jest także -is zamiast -es.',
              wraplength=800,justify='left').pack(anchor='w',pady=(6,0))
    return window
