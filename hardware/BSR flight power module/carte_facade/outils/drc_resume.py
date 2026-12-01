import json,collections,re,sys
d=json.load(open(sys.argv[1],encoding='utf-8'))
print(collections.Counter(v['type'] for v in d['violations']))
print('non connectes',len(d['unconnected_items']))
for v in d['unconnected_items']:
  print(' | '.join(i['description'][:50]+' @%.1f,%.1f'%(i['pos']['x'],i['pos']['y']) for i in v['items']))
for v in d['violations']:
  if not v['type'].startswith('silk') and v['type'] not in ('text_height',): print(v['type'],v['description'][-28:],' | '.join(i['description'][:50]+' @%.1f,%.1f'%(i['pos']['x'],i['pos']['y']) for i in v['items']))
