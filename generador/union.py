import json,sys,re
c=sys.argv[1]; q=json.load(open(c+'/recipes.json',encoding='utf-8')); A=set(q['items'])
for f in('qrefs','brefs'):
    for x in json.load(open(f'{c}/{f}.json')):
        if re.fullmatch(r'[a-z0-9_.-]+:[a-z0-9_/.-]+',x) and not x.endswith('.png') and x not in('minecraft:air','ftbquests:custom_icon'): A.add(x)
ex=re.compile(r'^(minecraft:(air|cave_air|void_air))$'); A={a for a in A if not ex.match(a)}
json.dump({'items':sorted(A),'made':q['made']},open(c+'/allitems.json','w',encoding='utf-8')); print('objetos',len(q['items']),'->',len(A))
