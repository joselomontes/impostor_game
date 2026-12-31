from juego import play
def call(a,s={},**kw):
    return play({**s,'action':a,**kw})
names=['Ana','Luis','Fer']
h=call('create',names=names,local=True)
h=call('start',h,category='')
roles=[]
for i in range(3):
    roles.append(h['secret'])
    h=call('next',h)
assert roles.count(None)==1 and 'secret' not in h
assert roles[call('end',h)['spy']] is None
h=call('create',names=names[:1])
group=[h]+[call('join',code=h['code'],names=[name]) for name in names[1:]]
call('start',h,category='Comida')
group=[call('state',p) for p in group]
assert all('spy' not in p and 'word' not in p for p in group)
assert sum(p['secret'] is None for p in group)==1
for i,p in enumerate(group):
    result=call('vote',p,target=(i+1)%3)
assert result['scores']==[1,1,1] and group[result['spy']]['secret'] is None
print('OK')
