"""Testy przymiotników: python test_adjectives.py (bez GUI)."""
import unittest
from latin_adjectives import *
from latin_adjective_sentences import *
from latin_practice import NOUNS, decline
from latin_statistics import lesson_key

class AdjectiveTests(unittest.TestCase):
    def test_dictionary(self):
        self.assertEqual(len(ADJECTIVES),60)
        self.assertEqual([len(x) for x in ADJECTIVE_GROUPS.values()],[20,20,20])
        for adj in ADJECTIVES.values():
            self.assertIn(adj, vocabulary_candidates(adj))
            self.assertEqual(check_vocabulary(adj,'pl_la',adj.dictionary),adj)
            self.assertEqual(check_vocabulary(adj,'pl_la',adj.latin),adj)
            for gloss in glosses(adj):
                self.assertEqual(check_vocabulary(adj,'la_pl',gloss),adj)
            self.assertIsNone(check_vocabulary(adj,'pl_la','xyz'))
            self.assertIsNone(check_vocabulary(adj,'la_pl','xyz'))
            self.assertTrue(all(n in NOUNS for n in adj.nouns))
    def test_paradigms(self):
        # Kolejność: Nom. Gen. Dat. Acc. Abl. Voc.
        expected = {
            'bonus': [
                ('bonus','boni','bono','bonum','bono','bone'),
                ('bona','bonae','bonae','bonam','bona','bona'),
                ('bonum','boni','bono','bonum','bono','bonum'),
                ('boni','bonorum','bonis','bonos','bonis','boni'),
                ('bonae','bonarum','bonis','bonas','bonis','bonae'),
                ('bona','bonorum','bonis','bona','bonis','bona')],
            'pulcher': [
                ('pulcher','pulchri','pulchro','pulchrum','pulchro','pulcher'),
                ('pulchra','pulchrae','pulchrae','pulchram','pulchra','pulchra'),
                ('pulchrum','pulchri','pulchro','pulchrum','pulchro','pulchrum'),
                ('pulchri','pulchrorum','pulchris','pulchros','pulchris','pulchri'),
                ('pulchrae','pulchrarum','pulchris','pulchras','pulchris','pulchrae'),
                ('pulchra','pulchrorum','pulchris','pulchra','pulchris','pulchra')],
            'fortis': [
                ('fortis','fortis','forti','fortem','forti','fortis'),
                ('fortis','fortis','forti','fortem','forti','fortis'),
                ('forte','fortis','forti','forte','forti','forte'),
                ('fortes','fortium','fortibus','fortes','fortibus','fortes'),
                ('fortes','fortium','fortibus','fortes','fortibus','fortes'),
                ('fortia','fortium','fortibus','fortia','fortibus','fortia')],
            'vetus': [
                ('vetus','veteris','veteri','veterem','vetere','vetus'),
                ('vetus','veteris','veteri','veterem','vetere','vetus'),
                ('vetus','veteris','veteri','vetus','vetere','vetus'),
                ('veteres','veterum','veteribus','veteres','veteribus','veteres'),
                ('veteres','veterum','veteribus','veteres','veteribus','veteres'),
                ('vetera','veterum','veteribus','vetera','veteribus','vetera')],
        }
        for word,rows in expected.items():
            a=ADJECTIVES[word]
            self.assertEqual([tuple(decline_adjective(a,c,n,g) for c in CASE_ORDER)
                              for n in NUMBER_ORDER for g in GENDERS],rows)
        a=ADJECTIVES['acer']
        self.assertEqual([decline_adjective(a,'nom','sg',g) for g in GENDERS],['acer','acris','acre'])
        self.assertEqual(decline_adjective(a,'gen','pl','f'),'acrium')
        self.assertEqual(decline_adjective(ADJECTIVES['felix'],'nom','pl','n'),'felicia')
        self.assertEqual(decline_adjective(ADJECTIVES['miser'],'gen','sg','m'),'miseri')
        self.assertEqual(decline_adjective(ADJECTIVES['liber'],'gen','sg','m'),'liberi')
        self.assertIn('fortis',adjective_forms(ADJECTIVES['fortis'],'acc','pl','f'))
        self.assertNotIn('fortis',adjective_forms(ADJECTIVES['fortis'],'acc','sg','f'))
        for a in ADJECTIVES.values():
            all_forms={spec:decline_adjective(a,*spec) for spec in adjective_specs('full')}
            self.assertEqual(len(all_forms),36)
            self.assertEqual(match_paradigm(a,all_forms),a)
    def test_polish(self):
        a=ADJECTIVES['magnus']
        for w,c,n,expected in [
            ('puer','nom','pl','wielcy'),('silva','acc','sg','wielki'),
            ('liber','acc','sg','wielką'),('flumen','gen','sg','wielkiej'),
            ('animal','nom','pl','wielkie'),('equus','acc','sg','wielkiego'),
            ('puer','acc','pl','wielkich'),('poeta','dat','sg','wielkiemu'),
            ('villa','abl','sg','wielkiej')]:
            self.assertEqual(polish_adjective(a,NOUNS[w],c,n),expected)
        self.assertEqual(polish_adjective(ADJECTIVES['bonus'],NOUNS['poeta'],'nom','pl'),'dobrzy')
    def test_sentences(self):
        total=0
        all_cases=set()
        for adj in ADJECTIVES.values():
            qs=candidate_adjective_questions(adj.latin)
            self.assertGreater(len(qs),10)
            for q in qs:
                total+=1
                self.assertEqual(q.gender,NOUNS[q.noun].gender)
                self.assertEqual(q.expected,decline_adjective(adj,q.case,q.number,q.gender))
                self.assertIn(decline(NOUNS[q.noun],q.case,q.number).lower(),q.sentence.lower())
                self.assertEqual(q.sentence.count('____'),1)
                self.assertIn(q.expected,sentence_answers(q))
                self.assertTrue(q.polish_hint)
                all_cases.add(q.case)
        self.assertEqual(all_cases,set(CASE_ORDER))
        print(f'Przetestowano {total} kandydatów zdań i 2160 pól form.')
        for group in ADJECTIVE_GROUPS:
            q=make_adjective_questions({group})
            self.assertEqual(len(q),40)
            self.assertEqual(len({x.latin for x in q}),20)
            for lemma in {x.latin for x in q}:
                self.assertEqual(len({x.case for x in q if x.latin==lemma}),2)
    def test_scope_and_synonyms(self):
        for scope,count in [('basic',3),('gen',6),('random',9),('singular',18),('plural',18),('full',36)]:
            keys=adjective_specs(scope,('abl','pl'))
            self.assertEqual(len(set(keys)),count)
        sacer,sanctus=ADJECTIVES['sacer'],ADJECTIVES['sanctus']
        self.assertEqual(check_vocabulary(sacer,'pl_la','sanctus'),sanctus)
        vals={k:decline_adjective(sanctus,*k) for k in adjective_specs('gen')}
        self.assertEqual(match_paradigm(sacer,vals),sanctus)
        vals[('gen','sg','m')]='sacri'
        self.assertIsNone(match_paradigm(sacer,vals))
        q=next(q for q in candidate_adjective_questions('sacer') if q.noun=='templum' and q.number=='sg' and q.case=='acc')
        self.assertIn('sanctum',sentence_answers(q))
        self.assertNotIn('sanctus',sentence_answers(q))
        q=next(q for q in candidate_adjective_questions('sacer') if q.noun=='hortus')
        self.assertNotIn(sanctus,sentence_answers(q).values())
        self.assertNotEqual(lesson_key({'mode':'words','groups':['I/II deklinacja – zestaw 1'],'options':{'direction':'mixed'},'category':'adjectives'}),
                            lesson_key({'mode':'words','groups':['I/II deklinacja – zestaw 1'],'options':{'direction':'mixed'}}))
if __name__=='__main__': unittest.main()
