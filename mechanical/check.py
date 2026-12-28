"""Check the binary STLs after export, including exact vertex welding."""
import collections, struct, math
from pathlib import Path
files=sorted(Path(__file__).with_name('print').glob('*.stl'))
assert len(files)==9
quick=Path(__file__).with_name('quick')
parts=sorted(quick.glob('*.stl'))
assert len(parts)==8
for rail in ['North.stl','South.stl','Dovetail.stl','Latch button.stl']:
    assert (quick/rail).read_bytes()==(quick.parent/'print'/rail).read_bytes()
files.extend(parts)
gauges=quick.parent/'gauges'
templates=sorted(gauges.glob('*.stl'))
assert len(templates)==7
files.extend(templates)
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

    if path.parent==gauges:
        assert abs(min(z for _,_,z in adj))<.001
        target={'Grip':16.85,'Carrier':7.15,'Shoulder':2.4,'Guide':16.55,'Capture':5.3,'Latch':12,'Receiver':9.84}[path.stem.split()[0]]
        assert abs(max(z for _,_,z in adj)-target)<.001
    if path.parent==quick and path.name.startswith(('Left ','Right ')):
        assert abs(min(z for x,y,z in adj))<.001
        left=path.name.startswith('Left')
        shaft=-118 if left else 104
        if 'controls' in path.name:
            cap=[(x,y) for x,y,z in adj if z>7.37]
            assert cap and abs(max(z for x,y,z in adj)-7.38)<.001
            for axis,target in enumerate((shaft,14 if left else -24)):
                values=[v[axis] for v in cap]
                assert abs((min(values)+max(values))/2-target)<.001
        else:
            assert abs(max(z for x,y,z in adj)-38)<.001
            assert abs(min(y for x,y,z in adj)+49)<.001
    if 'tub' in path.name:
        # The A3 inner rail land has concentric rear radii of 9.5 and 6.5.
        # Test a real triangle slice at y=0 to catch gaps even on a closed mesh.
        center=-118 if 'Left' in path.name else 104
        inward=1 if center<0 else -1
        section=[]
        for a,b in edges:
            if a[1]<=0<b[1]:
                ratio=-a[1]/(b[1]-a[1])
                section.append((a[0]+ratio*(b[0]-a[0]),a[2]+ratio*(b[2]-a[2])))
        for index in range(1,16):
            angle=index*math.pi/32
            for radius in (6.5,9.5):
                target=(center+inward*(18.5+radius*math.sin(angle)),-21.5-radius*math.cos(angle))
                assert any(math.dist(q,target)<.003 for q in section), (path,target)
        assert abs(min(z for x,y,z in adj)+39)<.01
        assert abs(min(y for x,y,z in adj)+73)<.01
        assert abs(max(-inward*(x-center) for x,y,z in adj)-34)<.01
