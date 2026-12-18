import struct,sys
def font(p):
    b=open(p,'rb').read();n=struct.unpack('>H',b[4:6])[0];t={}
    for i in range(n):
        tag,_,off,ln=struct.unpack('>4sIII',b[12+16*i:28+16*i]);t[tag.decode()]=off
    upm=struct.unpack('>H',b[t['head']+18:t['head']+20])[0]
    nh=struct.unpack('>H',b[t['hhea']+34:t['hhea']+36])[0]
    adv=[struct.unpack('>H',b[t['hmtx']+4*i:t['hmtx']+4*i+2])[0] for i in range(nh)]
    c=t['cmap'];nt=struct.unpack('>H',b[c+2:c+4])[0];cm={}
    for i in range(nt):
        pid,eid,off=struct.unpack('>HHI',b[c+4+8*i:c+12+8*i]);o=c+off
        if struct.unpack('>H',b[o:o+2])[0]==4 and pid in(0,3):
            sc=struct.unpack('>H',b[o+6:o+8])[0]//2
            ends=struct.unpack('>%dH'%sc,b[o+14:o+14+2*sc]);s0=o+16+2*sc
            st=struct.unpack('>%dH'%sc,b[s0:s0+2*sc]);d0=s0+2*sc
            de=struct.unpack('>%dh'%sc,b[d0:d0+2*sc]);r0=d0+2*sc
            ro=struct.unpack('>%dH'%sc,b[r0:r0+2*sc])
            for k in range(sc):
                for ch in range(st[k],ends[k]+1):
                    if ch==0xffff: continue
                    if ro[k]==0: g=(ch+de[k])&0xffff
                    else:
                        a=r0+2*k+ro[k]+2*(ch-st[k]);g=struct.unpack('>H',b[a:a+2])[0]
                        if g: g=(g+de[k])&0xffff
                    cm[ch]=g
            break
    return upm,adv,cm
def larg(f,s): upm,adv,cm=f; return sum(adv[min(cm.get(ord(ch),0),len(adv)-1)] for ch in s)/upm
if __name__=='__main__':
    A=font(sys.argv[1]);I=font(sys.argv[2])
    for s in ['SUA','IMAGEM','INEGOCIÁVEL','FALTA UMA','IDENTIDADE','NORTE','S','SU']: print(s,round(larg(A,s),4))
    for s in ['parece com as outras,','conheça','é']: print(s,round(larg(I,s),4))
