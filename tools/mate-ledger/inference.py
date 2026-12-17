"""Explicit epistemic annotations. Pure recommendation; never executes actions."""
LEVELS=('低','中','高')
STATES=('未確認','確認済み','否定済み','確認不能')
def need(test,label):
    if not test:raise ValueError(label)
def text(v):return isinstance(v,str) and bool(v.strip())
def number(x):return type(x) in (float,int) and 0<=x<=100
def assess(a):
    need(isinstance(a,dict),'assessment')
    for k in ['対象ID','命題','範囲','推論限界']:
        need(text(a.get(k)),k)
    for k in ('推論根拠','反証情報','確認資料'):
        v=a.get(k)
        need(isinstance(v,list) and all(text(i) for i in v),k)
    s=a.get('確認状態')
    need(s in STATES,'確認状態')
    need('推論確度' in a,'推論確度')
    c=a['推論確度']
    level=c
    if isinstance(c,dict):
        need(number(c.get('百分率')) and text(c.get('確率モデル')) and text(c.get('算出根拠')),'確率の根拠')
        mid,high=c.get('中下限'),c.get('高下限')
        need(number(mid) and number(high) and 0<mid<high,'判定境界')
        level='高' if c['百分率']>=high else '中' if c['百分率']>=mid else '低'
    need(level is None or level in LEVELS,'推論確度')
    if level is not None:need(a['推論根拠'],'推論根拠')
    if s in STATES[1:3]:need(a['確認資料'],'確認資料')
    if s=='確認不能':need(text(a.get('確認不能理由')),'確認不能理由')
    if s=='否定済み':need(text(a.get('否定範囲')),'否定範囲')
    threshold=a.get('調査開始下限','高')
    need(threshold in LEVELS,'調査開始下限')
    allowed=a.get('実行可能な処理')
    need(isinstance(allowed,list) and all(text(v) for v in allowed),'実行可能な処理')
    ready=s=='未確認' and level is not None and LEVELS.index(level)>=LEVELS.index(threshold)
    if s=='確認済み':options=['確認範囲内で処理']
    elif s=='否定済み':options=['否定範囲を記録']
    elif s=='確認不能':options=['推論限界を記録','代替経路を検討']
    elif ready:options=['調査を依頼','予防措置を検討']
    elif level=='中':options=['追加情報を取得']
    else:options=['保留']
    if a['反証情報'] and s in ('未確認','確認済み'):
        options=['反証を再検討']+[v for v in options if v!='確認範囲内で処理']
    return {'確認状態':s,'推論区分':level,'調査開始条件成立':ready,
            '事実判定':{'確認済み':'TRUE','否定済み':'FALSE'}.get(s,'UNKNOWN'),
            '適用範囲':a['否定範囲'] if s=='否定済み' else a['範囲'],
            '追加観測の必要性':s in ('未確認','確認不能') or bool(a['反証情報']),
            '推奨':options,'候補':[v for v in options if v in allowed],'実行済み':False}
def make(x):
    need(isinstance(x,dict),'record')
    a=x.get('assessment')
    decision=assess(a)
    r={'actor':x.get('actor'),'source':x.get('source'),'operation':'命題監査 v0.2',
       'reason':x.get('reason'),'conditions':{'対象ID':a['対象ID'],'範囲':a['範囲']},
       'kept':['命題','根拠','判断時の条件'],'lost':[],'ignored':[],
       'unknown':['命題の真偽'] if decision['事実判定']=='UNKNOWN' else [],
       'assessment':a,'output':decision}
    if 'parent' in x:r['parent']=x['parent']
    return r
