import ledger as l
from pathlib import Path
import json,sqlite3,tempfile,unittest
x=json.loads(Path(__file__).with_name('sample.json').read_bytes())
class Test(unittest.TestCase):
    def setUp(self):
        t=tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.p=Path(t.name)
        self.db=l.connect(self.p/'audit.db')
        self.addCleanup(self.db.close)
    def test_missing(self):
        i=l.append(self.db,x)
        self.assertIn('未確認',l.read(self.db,i)[2]['recovery'])
        self.assertRaises(ValueError,l.restore,self.db,i,self.p/'r')
    def test_bytes(self):
        for i,b in enumerate((b'',b'\0\xff\r\n')):
            dest=self.p/str(i)
            k=l.append(self.db,x,b)
            l.restore(self.db,k,dest)
            self.assertEqual(dest.read_bytes(),b)
            self.assertRaises(FileExistsError,l.restore,self.db,k,dest)
    def test_revisions(self):
        i=l.append(self.db,x)
        j=l.append(self.db,dict(x,parent=i,output='訂正'))
        self.assertEqual(l.read(self.db,j)[0]['parent'],i)
        self.assertEqual(l.read(self.db,i)[0],x)
        self.assertRaises(ValueError,l.append,self.db,dict(x,parent=i,actor='別主体'))
    def test_conflict(self):
        self.assertRaises(ValueError,l.append,self.db,dict(x,unknown=x['kept']))
    def test_evidence(self):
        self.assertRaises(ValueError,l.append,self.db,dict(x,unrecoverable={'小数部分':''}))
    def test_no_mutation(self):
        l.append(self.db,x)
        for sql in ["UPDATE events SET body='x'","DELETE FROM events"]:
            self.assertRaises(sqlite3.IntegrityError,self.db.execute,sql)
    def test_damage(self):
        i=l.append(self.db,x,b'abc')
        self.db.execute('DROP TRIGGER immutable')
        self.db.execute("UPDATE events SET original=x'01'")
        self.assertRaises(ValueError,l.restore,self.db,i,self.p/'r')
        self.assertFalse((self.p/'r').exists())
if __name__=='__main__':unittest.main()
