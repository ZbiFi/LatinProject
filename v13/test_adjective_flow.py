"""Logika GUI na atrapach pól, bez wyświetlacza i zapisu prawdziwych statystyk.
Opcjonalny rzeczywisty test okna: python test_adjective_flow.py --gui
"""
import sys
import unittest
from types import SimpleNamespace, MethodType
from unittest.mock import patch
from latin_vocab_trainer import LatinTrainer
from latin_adjectives import *
from latin_adjective_sentences import *
from latin_data import WORD_GROUPS
from latin_verbs import VERB_GROUPS
from latin_prepositions import PREPOSITION_GROUPS

class Field:
    def __init__(self,value=''): self.value=value; self.options={}
    def get(self): return self.value
    def set(self,value): self.value=value
    def delete(self,*_): self.value=''
    def insert(self,_,value): self.value=value
    def configure(self,**kwargs): self.options.update(kwargs)
    def focus_set(self): pass

def mock_trainer(mode,scope='basic',direction='mixed'):
    obj=SimpleNamespace(
        category=Field('adjectives'), adj_group_vars={name:Field(i==0) for i,name in enumerate(ADJECTIVE_GROUPS)},
        group_vars={name:Field(False) for name in WORD_GROUPS},
        verb_group_vars={name:Field(False) for name in VERB_GROUPS},
        prep_group_vars={name:Field(False) for name in PREPOSITION_GROUPS},
        adj_mode=Field(mode), adj_scope=Field(scope), adj_direction=Field(direction),
        mode=Field('words'), verb_mode=Field('words'),prep_mode=Field('words'),
        direction=Field('mixed'),verb_direction=Field('mixed'),prep_direction=Field('mixed'),
        forms_scope=Field('basic'),verb_scope=Field('full'),
        adj_hint=Field(False),show_case=Field(False),repeat_errors=Field(True),
        adj_random={},adj_word_directions={},adj_entries={},adj_specs=[],
        forms_entries={},forms_available=[],forms_specs=[],
        verb_form_entries={},verb_forms_specs=[],checked=True,current=None,
    )
    for name in ('status','prompt','question_label','polish_sentence','hint','progress','feedback','explanation',
                 'feedback_label','answer_entry','check_button','show_button','next_button'):
        setattr(obj,name,Field())
    for name in ('start_session','next_question','_draw_question','_queue_retry','check_answer','_finish',
                 'expected','_update_buttons','_specs_for_adjective','_update_adj_hint','reveal_answer',
                 '_save_finished_session'):
        setattr(obj,name,MethodType(getattr(LatinTrainer,name),obj))
    obj._build_adj_fields=lambda: setattr(obj,'adj_entries',{k:Field() for k in obj.adj_specs})
    return obj

class FlowTests(unittest.TestCase):
    def test_words_both_directions(self):
        for direction in ('pl_la','la_pl','mixed'):
            obj=mock_trainer('words',direction=direction)
            with patch('latin_vocab_trainer.save_completed') as save:
                obj.start_session()
                self.assertEqual(obj.session_questions,20)
                while obj.current:
                    if obj.current_direction=='pl_la':
                        obj.answer_entry.set(obj.current.latin)
                    else:
                        obj.answer_entry.set(obj.current.polish.split(';')[0])
                    obj.check_answer()
                    obj.next_question()
                self.assertEqual(obj.correct,20)
                self.assertEqual(obj.wrong,0)
                self.assertEqual(obj.session_config['category'],'adjectives')
                self.assertEqual(save.call_args.args[2]['material_word_count'],20)
                self.assertEqual(sum(save.call_args.args[2]['direction_attempts'].values()),20)
    def test_error_repeat_and_reveal(self):
        obj=mock_trainer('adj_forms','random')
        obj.start_session()
        q=obj.current; specs=tuple(obj.adj_specs)
        obj.deck=[] # ostatnie pytanie w uproszczonej rundzie
        obj.adj_entries[specs[0]].set('xxx')
        obj.check_answer()
        self.assertEqual(obj.wrong,1)
        self.assertEqual(obj.next_button.options['state'],'normal')
        self.assertEqual(obj.adj_entries[specs[0]].get(),decline_adjective(q,*specs[0]))
        obj.next_question()
        self.assertEqual(obj.current,q)
        self.assertEqual(tuple(obj.adj_specs),specs)
        self.assertTrue(all(not e.get() for e in obj.adj_entries.values()))
        obj.reveal_answer()
        self.assertEqual(obj.reveals,1)
        self.assertTrue(all(e.get() for e in obj.adj_entries.values()))
    def test_all_scopes_and_stats(self):
        for _,scope in ADJ_SCOPES:
            obj=mock_trainer('adj_forms',scope)
            with patch('latin_vocab_trainer.save_completed') as save:
                obj.start_session()
                while obj.current:
                    for k,e in obj.adj_entries.items():
                        e.set(decline_adjective(obj.current,*k))
                    obj.check_answer()
                    self.assertIn('Poprawnie',obj.feedback.get())
                    obj.next_question()
                self.assertEqual(obj.correct,20)
                self.assertEqual(save.call_args.args[0]['options']['scope'],scope)
                self.assertEqual(save.call_args.args[2]['field_errors'],{})
    def test_sentences(self):
        obj=mock_trainer('adj_sentences')
        with patch('latin_vocab_trainer.save_completed') as save:
            obj.start_session()
            self.assertEqual(obj.session_questions,40)
            self.assertNotIn('masculinum',obj.hint.get())
            obj.adj_hint.set(True); obj._update_adj_hint()
            self.assertIn(GENDER_LABELS[obj.current.gender],obj.hint.get())
            while obj.current:
                obj.answer_entry.set(obj.current.expected)
                obj.check_answer()
                self.assertIn('Poprawnie',obj.feedback.get())
                obj.next_question()
            self.assertEqual(obj.correct,40)
            self.assertEqual(save.call_args.args[2]['questions'],40)

def gui_test():
    from latin_study import show_study
    from tkinter import ttk
    app=LatinTrainer();app.withdraw()
    try:
        app.category.set('adjectives'); app._category_changed()
        next(iter(app.adj_group_vars.values())).set(True)
        for mode in ('words','adj_sentences','adj_forms'):
            app.adj_mode.set(mode);app._mode_changed()
            if mode=='adj_forms': app.adj_scope.set('full')
            app.start_session()
            if mode=='adj_forms':
                assert len(app.adj_entries)==36
                for k,entry in app.adj_entries.items(): entry.insert(0,decline_adjective(app.current,*k))
            elif mode=='adj_sentences': app.answer_entry.insert(0,app.current.expected)
            else: app.answer_entry.insert(0,app.expected().split(' / ')[0])
            app.check_answer()
            assert app.checked and app.correct==1,(mode,app.feedback.get())
        window=show_study(app);window.update_idletasks()
        def find_notebook(w):
            if isinstance(w,ttk.Notebook):return w
            for child in w.winfo_children():
                found=find_notebook(child)
                if found:return found
        notebook=find_notebook(window)
        assert any(notebook.tab(t,'text')=='Przymiotniki' for t in notebook.tabs())
        window.destroy()
    finally: app.destroy()
    print('OK: rzeczywiste okno Tkinter, trzy tryby i karta Nauka.')
if __name__=='__main__':
    if '--gui' in sys.argv: gui_test()
    else: unittest.main()
