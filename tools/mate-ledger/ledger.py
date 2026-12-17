"""Local append-only operation ledger. JSON record in, SQLite history out."""
import argparse,datetime,hashlib,json,os,sqlite3,sys
from pathlib import Path

def encode(x):
    return json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False)
def sha(b):
    return hashlib.sha256(b).hexdigest()
def connect(path):
    path=Path(path)
    if not path.exists():
        fd=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
        os.close(fd)
    db=sqlite3.connect(path,timeout=8)
    db.execute('PRAGMA foreign_keys=ON')
    db.executescript("""
    CREATE TABLE IF NOT EXISTS events(
      id INTEGER PRIMARY KEY, stamp TEXT NOT NULL, body TEXT NOT NULL,
      original BLOB, digest TEXT, checksum TEXT NOT NULL);
    CREATE TRIGGER IF NOT EXISTS immutable BEFORE UPDATE ON events
      BEGIN SELECT RAISE(ABORT,'append only'); END;
    CREATE TRIGGER IF NOT EXISTS no_delete BEFORE DELETE ON events
      BEGIN SELECT RAISE(ABORT,'append only'); END;
    """)
    return db
def validate(x):
    if not isinstance(x,dict):raise ValueError('JSON object required')
    for k in ('actor','source','operation','reason'):
        if not isinstance(x.get(k),str) or not x[k].strip():raise ValueError(k)
    if x.get('operation')=='命題監査 v0.2':
        from inference import make
        if encode(x)!=encode(make(x)):raise ValueError('命題監査記録の不一致')
    if 'output' not in x:raise ValueError('output')
    seen=set()
    for k in ('kept','ignored','lost','unknown'):
        v=x.get(k)
        if not isinstance(v,list) or any(not isinstance(i,str) or not i.strip() for i in v):raise ValueError(k)
        if seen.intersection(v) or len(set(v))!=len(v):raise ValueError('duplicate field '+k)
        seen.update(v)
    reasons=x.get('unrecoverable',{})
    if not isinstance(reasons,dict):raise ValueError('unrecoverable')
    for k,v in reasons.items():
        if k not in x['lost'] or not isinstance(v,str) or not v.strip():raise ValueError('unrecoverable requires lost field and evidence')
    if not seen:raise ValueError('no input fields')
    if not isinstance(x.get('conditions'),dict):raise ValueError('conditions')
def checksum(i,t,b,h):
    return sha(encode([i,t,b,h]).encode())
def append(db,x,original=None):
    validate(x)
    if original is not None and not isinstance(original,bytes):raise TypeError('bytes expected')
    body=encode(x)
    h=None if original is None else sha(original)
    stamp=datetime.datetime.now(datetime.timezone.utc).isoformat()
    with db:
        db.execute('BEGIN IMMEDIATE')
        i=db.execute('SELECT coalesce(max(id),0)+1 FROM events').fetchone()[0]
        if 'parent' in x:
            p=x['parent']
            if type(p)!=int or p>=i or read(db,p)[0]['actor']!=x['actor']:raise ValueError('parent')
            if x.get('operation')=='命題監査 v0.2':
                prior=read(db,p)[0].get('assessment',{})
                if any(prior.get(k)!=x['assessment'][k] for k in ['対象ID','命題','範囲']):raise ValueError('親の対象・命題・範囲が違います')
        db.execute('INSERT INTO events VALUES(?,?,?,?,?,?)',(i,stamp,body,original,h,checksum(i,stamp,body,h)))
    return i
def read(db,i):
    row=db.execute('SELECT stamp,body,original,digest,checksum FROM events WHERE id=?',(i,)).fetchone()
    if row is None:raise ValueError('missing id '+str(i))
    t,b,raw,h,c=row
    if checksum(i,t,b,h)!=c or (None if raw is None else sha(raw))!=h:raise ValueError('checksum '+str(i))
    x=json.loads(b)
    validate(x)
    return x,raw,dict(id=i,utc=t,sha256=h,recovery='台帳内の原本を照合済み' if raw is not None else '台帳に原本なし・外部未確認')
def restore(db,i,dest):
    _,raw,_=read(db,i)
    if raw is None:raise ValueError('台帳に原本なし')
    with os.fdopen(os.open(dest,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600),'wb') as f:f.write(raw)
    if sha(Path(dest).read_bytes())!=sha(raw):raise ValueError('restore mismatch')
def main():
    os.umask(0o077)
    p=argparse.ArgumentParser()
    p.add_argument('database')
    sub=p.add_subparsers(dest='cmd',required=True)
    a=sub.add_parser('add')
    a.add_argument('record')
    a.add_argument('--snapshot')
    sub.add_parser('assess').add_argument('record')
    sub.add_parser('verify')
    sub.add_parser('list')
    sub.add_parser('show').add_argument('id',type=int)
    r=sub.add_parser('restore')
    r.add_argument('id',type=int)
    r.add_argument('new_file')
    args=p.parse_args()
    if args.cmd not in ('add','assess') and not Path(args.database).is_file():p.error('missing database')
    db=connect(args.database)
    if args.cmd=='add':
        print(append(db,json.loads(Path(args.record).read_text(encoding='utf8')),Path(args.snapshot).read_bytes() if args.snapshot else None))
    elif args.cmd=='assess':
        from inference import make
        raw=Path(args.record).read_bytes()
        x=make(json.loads(raw))
        print(encode({'id':append(db,x,raw),**x['output']}))
    elif args.cmd=='restore':restore(db,args.id,args.new_file)
    elif args.cmd=='show':
        x,_,meta=read(db,args.id)
        print(json.dumps(dict(meta=meta,record=x),ensure_ascii=False,indent=2))
    else:
        if db.execute('pragma integrity_check').fetchone()!=('ok',):raise ValueError('SQLite')
        ids=[i for i, in db.execute('SELECT id FROM events ORDER BY id')]
        for i in ids:
            x,_,meta=read(db,i)
            if args.cmd=='list':print(i,x['actor'],x['operation'],x['source'],meta['recovery'])
        if args.cmd=='verify':print('OK',len(ids))
if __name__=='__main__':
    try:main()
    except (ValueError,sqlite3.Error,OSError) as e:sys.exit(str(e))
