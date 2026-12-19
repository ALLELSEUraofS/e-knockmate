import json,sys,os
p='jp-test.json'
with open(p,'x',encoding='utf8') as f:
    json.dump({'name':'カタルニッド','text':'おはよう。'},f,ensure_ascii=False)
    f.flush()
    os.fsync(f.fileno())
with open(p,encoding='utf8') as f:
    if json.load(f)['name']!='カタルニッド':sys.exit(1)
print('UTF8 PASS')
