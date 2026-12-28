import sys,struct,pathlib,json
R=pathlib.Path.home()/'vs/pc/rood-boi'; sys.path[:0]=[str(R/'pc/tools')]
import fixture_lib as F
disc=F.Disc(str(R/'disks/SLUS-01040.bin')); G={}
for z in disc.zones():
    if z==0 or z>=250: continue
    _,names,_=F.zone_rooms(disc,z)
    for r,n in enumerate(names):
        if not n: continue
        b=disc.read('MAP/'+n); ro,rl=struct.unpack_from('<2I',b)
        if rl<96: continue
        L=struct.unpack_from('<24I',b,ro); o=ro+96; off=[]
        for l in L: off.append(o); o+=l
        cw=struct.unpack_from('<4H',b,off[1]) if L[1]>=8 else None
        w,h=(cw[0],cw[1]) if cw else (0,0)
        doors=[list(b[off[3]+12*k:off[3]+12*k+12]) for k in range(L[3]//12)]
        G[f'{z}/{r}']=dict(name=n,L=L,hdr=cw,w=w,h=h,doors=doors,foes=struct.unpack_from('<I',b,36)[0]//0x28,cells=b[off[2]:off[2]+4*w*h].hex() if w<=32 and h<=32 else '',col=b[off[1]:off[1]+L[1]].hex())
pathlib.Path(sys.argv[1]).write_text(json.dumps(G))
for k in ('9/0','9/16','9/3','9/4','9/5','9/8','32/0','32/6'):
    g=G[k]; print(k,g['w'],g['h'],'foes',g['foes'],'L',g['L']); 
    for d in g['doors']: t=d[2]|d[3]<<8; print('   ->',d[0],d[1],'tile',t&31,t>>5&31,t>>10&7,t>>13,'raw',d)
print(len(G))
