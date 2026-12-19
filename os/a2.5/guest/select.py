import os,sys,time
loan=sys.argv[1:]==["loan"]
def check(path,uid):
    real=os.path.realpath('/sys/class/block/'+path)
    if not any(x.startswith('usb') and x[3:].isdigit() for x in real.split('/')):return False
    if loan:
        if os.path.exists(real+'/partition') or not path.startswith('sd'):return False
    elif not os.path.isfile(real+'/partition') or open(real+'/partition').read().strip()!='2':return False
    with open('/dev/'+path,'rb',buffering=0) as f:
        f.seek(1024)
        b=f.read(136)
    return b[56:58]==b'\x53\xef' and b[104:120].hex()==uid and b[120:136].rstrip(b'\0')==(b'MATEWORK' if loan else b'MATEHOME')
def scan(uid):
    matches=[]
    for name in os.listdir('/sys/class/block'):
        try:
            if check(name,uid):matches.append(name)
        except OSError:pass
    return matches
uid=open('/etc/home-id').read().strip()
if loan:uid="%032x"%(int(uid,16)^1)
for i in range(15):
    if scan(uid):break
    time.sleep(1)
time.sleep(2)
found=scan(uid)
if len(found)!=1:sys.exit('home matches: '+str(len(found)))
print('/dev/'+found[0])
