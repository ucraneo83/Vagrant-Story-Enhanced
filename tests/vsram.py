"""Decode Vagrant Story state from a 2 MB RAM dump. usage: vsram.py ram.bin"""
import struct, sys
A=0x800F1928; RD=0x800F1BF8; ZC=0x800F1880
NZ=0x464
CLS=['?0','?1','?2','?3','?4','?5','?6','?7']; TYPES=['none','blunt','edged','piercing']; AFF=['phys','air','fire','earth','water','light','dark']
class Ram:
    def __init__(s,p): s.b=open(p,'rb').read()
    def r(s,f,a): return struct.unpack_from('<'+f,s.b,a&0x1FFFFF)
    def u32(s,a): return s.r('I',a)[0]
def name(b):   # game text code: 0-9 A-Z a-z
    o=''
    for c in b:
        if c==0xE7: break
        o+= '0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz'[c] if c<62 else ' ' if c in (0x8F,0xFA) else '' if c==0 else '.'
    return o
def stats(m,p):
    d={'name':name(m.b[p&0x1FFFFF:(p&0x1FFFFF)+24])}
    d['hp'],d['maxhp'],d['mp'],d['maxmp'],d['risk'],d['str'],d['tstr'],d['int'],d['tint'],d['agi'],d['tagi']=m.r('hhhhHHHHHHH',p+24)
    d['cls']=m.b[(p+0x37)&0x1FFFFF]&7
    w=p+60; d['w']=dict(blade=m.r('H',w+24)[0],cat=m.b[(w+28)&0x1FFFFF],typev=m.r('b',w+0x109)[0],type=m.b[(w+0x10E)&0x1FFFFF],pp=m.r('HH',w+0x110),dp=m.r('HH',w+0x114),str=m.r('h',w+0x118)[0],cls=m.r('8h',w+0x128),aff=m.r('8h',w+0x148))
    s=p+468; d['s']=dict(id=m.r('H',s+24)[0],pp=m.r('HH',s+0xDC),dp=m.r('HH',s+0xE0),str=m.r('h',s+0xE4)[0],types=m.r('4b',s+0xF0),cls=m.r('8h',s+0xF4),aff=m.r('8h',s+0x114))
    a=p+824; d['a']=dict(str=m.r('h',a+0x30)[0],types=m.r('4h',a+0x38),cls=m.r('8h',a+0x40),aff=m.r('8h',a+0x50))
    d['l']=[]
    for i in range(6):
        l=p+920+220*i; q=l+0x20
        d['l'].append(dict(hp=m.r('hh',l),agib=m.r('b',l+4)[0],types=m.r('4h',l+8),aff=m.r('8h',l+16),id=m.r('H',q)[0],dp=m.r('HH',q+0x30),str=m.r('h',q+0x34)[0],atypes=m.r('4h',q+0x40),acls=m.r('8h',q+0x48),aaff=m.r('8h',q+0x68)))
    d['status'],=m.r('I',p+2376); d['x957']=m.b[(p+2391)&0x1FFFFF]; return d
def actors(m):
    out=[]; p=m.u32(A); n=0
    base=p
    while p and n<16:
        nx,slot=m.r('II',p); st=m.u32(p+60); e=m.u32(p+68)
        x,su,z,ex=m.r('4B',p+44)
        out.append(dict(ptr=p,slot=slot,role=m.r('H',p+28)[0],drawn=m.u32(p+32),dead=m.b[(p+40)&0x1FFFFF],tile=(x,z,su),st=stats(m,st) if st else None,ent=e))
        p=nx; n+=1
    return out
def doors(m):
    n=m.u32(RD+16)//12; p=m.u32(RD+112); o=[]
    for i in range(n if p else 0):
        z,mp,t,a,b,d=m.r('BBHHHB',p+12*i); o.append(dict(znd=z,mpd=mp,x=t&31,z=t>>5&31,s=t>>10&7,flag=b&1023,need=a&255,id=d,at=(a>>8&31,b>>10&31)))
    return o
if __name__=='__main__':
    m=Ram(sys.argv[1]); print('zone',m.u32(ZC),'map',m.u32(ZC+52),'enemies in zone',m.u32(ZC+8),'in room',m.u32(ZC+96))
    print('vs_battle_actors table:',[hex(x) for x in m.r('8I',m.u32(A))] )
    for d in doors(m): print('door',d)
    c=m.u32(RD+104); w,h,_,_=m.r('4h',c); t=m.u32(RD+108); print('room',w,h)
    for z in range(h): print(' '.join('%08x'%m.u32(t+4*(z*w+x)) for x in range(w)))
    for a in actors(m):
        s=a['st']; print('actor',{k:v for k,v in a.items() if k!='st'}, s and {k:s[k] for k in('name','hp','maxhp','risk','str','tstr','agi','cls','w')})
        if a['ent']: print('   pos',m.r('4h',a['ent']+0x1C),'facing',m.r('h',a['ent']+0x26))
    q=m.u32(ZC+100)
    for i in range(m.u32(ZC+96)): print('spawn',m.r('24B',q+i*0x28))
    e=m.u32(ZC+12)
    for i in range(min(16,m.u32(ZC+8))): print('zone enemy',i,name(m.b[(e+i*NZ+4)&0x1FFFFF:][:24]),'hp,mp',m.r('hh',e+i*NZ+28),'str,int,agi',m.r('3B',e+i*NZ+32))
