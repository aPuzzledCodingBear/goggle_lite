"""Check the exported STL buffers for closed oriented two-manifold edges."""
from pathlib import Path
from collections import defaultdict
import struct
files=sorted((Path(__file__).resolve().parents[1]/'parts').glob('*.stl'))
for f in files:
    b=f.read_bytes()
    if b[:5]==b'solid' and b.startswith(b'solid ') and b'vertex ' in b:
        v=[tuple(round(float(x),5) for x in l.split()[1:]) for l in b.splitlines() if l.strip().startswith(b'vertex ')]
        faces=[tuple(v[k:k+3]) for k in range(0,len(v),3)]
    else:
        n=struct.unpack_from('<I',b,80)[0]
        assert len(b)==84+50*n,(f,len(b),n)
        faces=[]
        for i in range(n):
            t=struct.unpack_from('<12fH',b,84+i*50)
            faces.append(tuple(tuple(round(x,5) for x in t[j:j+3]) for j in (3,6,9)))
    ed=defaultdict(list)
    for p,q,r in faces:
        assert len({p,q,r})==3,(f,p,q,r)
        for a,b in ((p,q),(q,r),(r,p)):
            ed[tuple(sorted((a,b)))].append(a<b)
    defects=[k for k,v in ed.items() if sorted(v)!=[False,True]]
    assert not defects,(f,len(defects),defects[:3])
    print(f'{f.name}: {len(faces)} triangles; oriented watertight')
