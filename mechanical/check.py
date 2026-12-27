"""Check the binary STLs after export, including exact vertex welding."""
import collections, struct
from pathlib import Path
files=sorted(Path(__file__).with_name('print').glob('*.stl'))
assert len(files)==6
for path in files:
    data=path.read_bytes()
    edges=collections.Counter()
    count=struct.unpack_from('<I',data,80)[0]
    assert len(data)==84+50*count
    adj=collections.defaultdict(set)
    for row in struct.iter_unpack('<12fH',data[84:]):
        a,b,c=row[3:6],row[6:9],row[9:12]
        for i,j in [(a,b),(b,c),(c,a)]:
            edges[i,j]+=1
            adj[i].add(j)
    bad=sum(i==j or n!=1 or edges[j,i]!=1 for (i,j),n in edges.items())
    visited=set()
    stack=[next(iter(adj))]
    while stack:
        v=stack.pop()
        if v not in visited:
            visited.add(v)
            stack.extend(adj[v]-visited)
    print(path.name,count,'triangles',bad,'bad directed edges',len(adj)-len(visited),'disconnected vertices')
    assert not bad and len(visited)==len(adj)
