import sys,os,json
sys.path.insert(0,os.getcwd())
from inventory import B
from stream_io import load,key
F=['bin','imp','relo','references','type_hash']
_,dep=load(B/'compile-112-066/release-root/data/mod.manifest')
_,ctl=load(B/'compile-112-067-control/mod_crawler.manifest')
D={a['name']:a for a in dep if a['bin']}; C={a['name']:a for a in ctl if a['bin']}
same=[n for n in C if n in D and all(C[n][f]==D[n][f] for f in F)]
diff=[n for n in C if n in D and n not in same]
only_c=[n for n in C if n not in D]; only_d=[n for n in D if n not in C]
print('deployed',len(D),'control',len(C),'same',len(same),'diff',len(diff),'only_ctl',len(only_c),'only_dep',len(only_d))
json.dump({'same':same,'diff':diff,'only_ctl':only_c,'only_dep':only_d},open(sys.argv[1],'w'))
import collections
print(collections.Counter(n.split(':')[0] for n in diff).most_common(20))
print(collections.Counter(n.split(':')[0] for n in only_d).most_common(20))
