import unittest,json,tempfile
from pathlib import Path
from inference import assess,make
import ledger
root=Path(__file__).resolve().parent
def record(name='pending'):return json.loads((root/(name+'.json')).read_bytes())
def run(**kw):return assess(dict(record()['assessment'],**kw))
class Checks(unittest.TestCase):
    def test_unknown(self):
        for c in [None,'低','中','高']:self.assertEqual(run(推論確度=c)['事実判定'],'UNKNOWN')
    def test_threshold(self):
        self.assertTrue(run(推論確度='中',調査開始下限='中')['調査開始条件成立'])
        self.assertEqual(run(推論確度='中')['候補'],['追加情報を取得'])
        self.assertEqual(run(推論確度='低')['推奨'],['保留'])
    def test_no_action(self):
        r=run(実行可能な処理=[])
        self.assertTrue(r['調査開始条件成立'])
        self.assertFalse(r['候補'] or r['実行済み'])
    def test_limits(self):
        r=run(確認状態='確認不能',確認不能理由='現物を確認できない')
        self.assertIn('代替経路を検討',r['推奨'])
        self.assertEqual(r['事実判定'],'UNKNOWN')
    def test_evidence(self):
        for k in ['否定済み','確認済み','確認不能']:self.assertRaises(ValueError,run,確認状態=k)
        self.assertRaises(ValueError,run,推論根拠=[])
    def test_negative(self):
        d=dict(確認状態='否定済み',確認資料=['棚A点検票'])
        self.assertRaises(ValueError,run,**d)
        r=run(**d,否定範囲='棚Aのみ')
        self.assertEqual((r['事実判定'],r['適用範囲']),('FALSE','棚Aのみ'))
    def test_conflict(self):
        r=run(確認状態='確認済み',確認資料=['点検票'],反証情報=['別の台帳と不一致'])
        self.assertEqual(r['候補'],['反証を再検討'])
    def test_percent(self):
        for c in [90,{'百分率':90},True]:self.assertRaises(ValueError,run,推論確度=c)
        spec=dict(確率モデル='テスト専用',算出根拠='境界値の単体試験',中下限=40,高下限=80)
        for c in [True,-1,101,float('nan')]:self.assertRaises(ValueError,run,推論確度=dict(spec,百分率=c))
        for c,l in [(0,'低'),(40,'中'),(80,'高'),(100,'高')]:
            self.assertEqual(run(推論確度=dict(spec,百分率=c))['推論区分'],l)
    def test_history(self):
        with tempfile.TemporaryDirectory() as t:
            db=ledger.connect(Path(t)/'a.db')
            ledger.append(db,make(record()))
            ledger.append(db,make(record('confirmed')))
            self.assertEqual([ledger.read(db,i)[0]['output']['事実判定'] for i in (1,2)],['UNKNOWN','TRUE'])
            x=record('confirmed')
            x['assessment']['対象ID']='別端末'
            self.assertRaises(ValueError,ledger.append,db,make(x))
            db.close()
    def test_forged(self):
        x=make(record())
        x['output']['事実判定']='TRUE'
        self.assertRaises(ValueError,ledger.validate,x)
