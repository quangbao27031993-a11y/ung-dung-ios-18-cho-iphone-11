import os;os.makedirs("mid",exist_ok=True)
import mido,random
N=dict(zip("C C# D Eb E F F# G Ab A Bb B".split(),range(12)))
def n(s):return N[s[:-1]]+12*(int(s[-1])+1)
class Song:
    def __init__(s,name,bpm,progs):
        s.name=name;s.bpm=bpm;s.ev=[]
        for c,(p,vol,pan) in progs.items():
            if c!=9:s.ev.append((0,0,mido.Message('program_change',channel=c,program=p)))
            for cc,v in((7,vol),(10,pan),(91,60)):s.ev.append((0,0,mido.Message('control_change',channel=c,control=cc,value=v)))
    def p(s,c,t,note,d,v=80):
        t+=random.uniform(0,.012);v=max(1,min(127,int(v+random.randint(-5,5))))
        s.ev+=[(t,2,mido.Message('note_on',channel=c,note=note,velocity=v)),(t+d*.97,1,mido.Message('note_off',channel=c,note=note))]
    def bend(s,c,t,semi):s.ev.append((t,1,mido.Message('pitchwheel',channel=c,pitch=int(max(-8192,min(8191,semi*4096))))))
    def save(s):
        f=mido.MidiFile(ticks_per_beat=480);tr=mido.MidiTrack();f.tracks.append(tr);tr.append(mido.MetaMessage('set_tempo',tempo=mido.bpm2tempo(s.bpm)));last=0
        for t,_,m in sorted(s.ev,key=lambda e:(e[0],e[1])):
            k=int(t*480);m.time=max(0,k-last);last=max(k,last);tr.append(m)
        f.save('mid/'+s.name+'.mid')
def motif(rhy,scale,start,lo,hi,rng):
    i=start;o=[]
    for d in rhy:
        o.append((i,d));i+=rng.choice([-2,-1,-1,1,1,2]);i=max(lo,min(hi,i))
    return o
def folk(name,bpm,seed,root,lead,slow):
    random.seed(seed);r=random.Random(seed);pent=[0,2,5,7,9]
    sc=lambda i:root+12*(i//5)+pent[i%5]
    s=Song(name,bpm,{0:(107,95,45),1:(lead,88,75),2:(48,45,64),3:(32,70,64)})
    R=[[1.5,.5,1,1],[1,.5,.5,2],[.5,.5,1,2],[1,1,2]];ph=[]
    for k in range(4):ph.append(motif(r.choice(R)+r.choice(R),sc,r.choice([5,6,7,8]),3,11,r))
    form=[0,1,0,2,3,1,0,2,0,1,3,2];B=8;chords=[[0,2,4],[2,3,5],[-1,1,3],[0,2,4]]
    t=0
    for bar in range(2):
        for j in range(16):s.p(0,t+j*.5,sc([0,2,3,5,7,8,7,5][j%8]),1.5,58+j%4*3)
        t+=8;break
    for q,f in enumerate(form):
        for b in range(2):
            ch=chords[(q*2+b)%4] if q<len(form)-1 else [0,2,4]
            arp=[ch[0],ch[1],ch[2],ch[1]+5,ch[2],ch[1]]
            for j in range(8):s.p(0,t+b*4+j*.5,sc(arp[j%6]),1.2,56+(10 if j%4==0 else 0))
            s.p(3,t+b*4,sc(ch[0])-12,3.8,62)
            for x in ch:s.p(2,t+b*4,sc(x),4,44)
        u=t
        for k,(i,d) in enumerate(ph[f]):
            if k==len(ph[f])-1:i={0:5,1:8,2:5,3:7}[f]
            c=1 if q%4!=3 else 0
            if c==1 and d>=1 and k%2==0:
                s.bend(1,u,-1);s.bend(1,u+.12,-.5);s.bend(1,u+.22,0)
            s.p(c,u,sc(i),d,84 if c==1 else 92)
            if c==0 and d>=1:s.p(0,u+d*.5,sc(i+1),.25,62);s.p(0,u+d*.75,sc(i),.4,62)
            u+=d
        t+=8
    for j,i in enumerate([0,2,3,5,7,8,10]):s.p(0,t+j*.18,sc(i),4,70)
    s.save()
folk('chieu-que',76,11,n('D4'),73,0)
folk('song-duong',58,29,n('C4'),75,1)
def chord(root,q):return [root+i for i in {'m':(0,3,7),'M':(0,4,7),'7':(0,4,7,10),'m7':(0,3,7,10),'M7':(0,4,7,11)}[q]]
def melody(s,c,chs,seed,rh,base,vel,t0,beats,rep=4,leaps=(-2,-1,1,2)):
    r=random.Random(seed);sc=s.scale;pats=[r.choice(rh) for _ in range(3)];moves=[[r.choice(leaps) for _ in range(9)] for _ in range(3)]
    for b,(rt,q) in enumerate(chs):
        tones=sorted(x+12*o for x in chord(rt%12,q) for o in range(4,8) if base-5<=x+12*o<=base+12);k=[0,1,0,2][b%4]
        cur=min(tones,key=lambda x:abs(x-base-[3,5,2,0][b%4]));u=0
        for j,d in enumerate(pats[k]):
            if j and u%2==0:cur=min(tones,key=lambda x:abs(x-cur))
            if d>0:s.p(c,t0+b*beats+u,cur,d,vel+(8 if u==0 else 0));
            u+=abs(d);al=[x for x in range(base-5,base+14) if x%12 in sc];i=min(range(len(al)),key=lambda i:abs(al[i]-cur));cur=al[max(0,min(len(al)-1,i+moves[k][j]))]
# bolero
random.seed(3);s=Song('dem-bolero',92,{0:(24,92,45),1:(24,100,80),2:(32,88,64),3:(48,42,64),9:(0,62,64)});s.scale=[9,11,0,2,4,5,7,8]
A,D,E,C,G,F=[n(x) for x in('A3','D3','E3','C3','G3','F3')]
v=[(A,'m'),(D,'m'),(G,'7'),(C,'M'),(F,'M'),(D,'m'),(E,'7'),(A,'m')];ch=[(A,'m'),(E,'7')]+v+v+[(D,'m'),(G,'7'),(C,'M'),(A,'m'),(D,'m'),(A,'m'),(E,'7'),(E,'7')]+v+[(A,'m'),(A,'m')]
for b,(rt,q) in enumerate(ch):
    t=b*4;c=chord(rt,q);c=[x if x>=52 else x+12 for x in c];end=b==len(ch)-1
    for u,x in((0,-12),(1.5,-5 if q!='M' else -5),(2,-12),(3,-5)):
        if not end or u==0:s.p(2,t+u,rt+x if rt+x>=28 else rt+x+12,.9,78)
    for u in([0,.5,.75,1,1.5,2,2.5,3,3.5] if not end else [0]):
        for x in(c if u in(0,1.5,3) else [c[int(u*4)%len(c)]]):s.p(0,t+u,x,.45 if not end else 4,60)
    for x in c:s.p(3,t,x+12,4,40)
    if not end:
        for u,x in((0,75),(1,75),(1.5,75),(2.5,75),(3,75)):s.p(9,t+u,x,.2,45)
        for u in range(8):s.p(9,t+u*.5,70,.1,42)
        s.p(9,t+3,64,.2,55);s.p(9,t+3.5,64,.2,55)
melody(s,1,ch[2:-1],8,[[1.5,.5,1,1],[-.5,.5,.5,.5,2],[1,.5,.5,1,1],[3,.5,.5]],69,90,8,4)
s.save()
# hành khúc
random.seed(5);s=Song('hanh-khuc',112,{0:(56,92,60),1:(61,62,64),2:(58,85,64),3:(60,60,80),9:(0,92,64)});s.scale=[7,9,11,0,2,4,6]
G,D,C,E,A=[n(x) for x in('G3','D3','C3','E3','A3')]
v=[(G,'M'),(G,'M'),(D,'M'),(G,'M'),(C,'M'),(G,'M'),(D,'7'),(G,'M')];w=[(E,'m'),(E,'m'),(C,'M'),(G,'M'),(A,'m'),(E,'m'),(D,'M'),(D,'7')]
ch=v+v+w+v+w+v
for u in range(8):s.p(9,u,38,.1,80);s.p(9,u+.5,38,.1,55);(s.p(9,u+.75,38,.1,50) if u%2 else None)
for b,(rt,q) in enumerate(ch):
    t=8+b*4;c=chord(rt,q);c=[x if x>=55 else x+12 for x in c]
    for u in range(4):
        s.p(2,t+u,(rt-12 if u%2==0 else rt-5),.7,85);s.p(9,t+u,36 if u%2==0 else 38,.1,88)
        for x in c:s.p(1,t+u+.5,x,.3,62)
        s.p(9,t+u+.5,38,.1,45);s.p(9,t+u+.75,38,.1,45)
    if b%8==0:s.p(9,t,49,2,80)
melody(s,0,ch,21,[[1.5,.5,1,1],[1,1,2],[1.5,.5,1.5,.5],[1,.5,.5,1,1]],72,90,8,4);melody(s,3,ch,21,[[1.5,.5,1,1],[1,1,2],[1.5,.5,1.5,.5],[1,.5,.5,1,1]],60,66,8,4)
for x in chord(G,'M'):s.p(1,8+len(ch)*4,x+12,2,90)
s.save()
# tập trung
random.seed(7);s=Song('tap-trung',74,{0:(4,88,55),1:(11,70,85),2:(33,84,64),3:(89,42,64),9:(0,62,64)});s.scale=[0,2,4,7,9]
v=[(n('D3'),'m7'),(n('G3'),'7'),(n('C3'),'M7'),(n('A3'),'m7'),(n('F3'),'M7'),(n('G3'),'7'),(n('E3'),'m7'),(n('A3'),'m7')];ch=v*4+[(n('C3'),'M7')]
for b,(rt,q) in enumerate(ch):
    t=b*4;c=[x if x>=53 else x+12 for x in chord(rt,q)];end=b==32
    for u,d in((0,1.4),(1.66,2.2)):
        for x in c:s.p(0,t+u,x,d if not end else 4,54)
        if end:break
    s.p(2,t,rt-12 if rt>=52 else rt,1.5,70);end or s.p(2,t+2.66,rt-12 if rt>=52 else rt,1,62)
    for x in c:s.p(3,t,x,4,42)
    if b>=4 and not end:
        for u,x,g in((0,36,72),(1,37,50),(2.66,36,58),(3,37,52)):s.p(9,t+u,x,.1,g)
        for u in range(4):s.p(9,t+u,42,.1,38);s.p(9,t+u+.66,42,.1,26)
melody(s,1,ch[8:32],14,[[-1,1,.66,1.34],[-2,.66,1.34],[1.66,.34,2],[-4]],72,58,32,4);s.save()
# sôi động
random.seed(9);s=Song('soi-dong',126,{0:(81,72,70),1:(90,56,64),2:(38,96,64),3:(0,70,45),9:(0,105,64)});s.scale=[9,11,0,2,4,7]
v=[(n('A3'),'m'),(n('F3'),'M'),(n('C4'),'M'),(n('G3'),'M')];ch=v*14
for b,(rt,q) in enumerate(ch):
    t=b*4;c=chord(rt,q);br=24<=b<32
    for x in c:s.p(1,t,x,3.9,60)
    for u in(0,.75,1.5,2.5,3.25):[s.p(3,t+u,x+12,.4,72) for x in c]
    if b>=4 and not br:
        for u in range(4):s.p(9,t+u,36,.1,112);s.p(9,t+u+.5,46,.1,66);s.p(2,t+u+.5,rt-24,.4,96);s.p(2,t+u+.75,rt-24,.2,80)
        for u in(1,3):s.p(9,t+u,39,.1,88)
        for u in range(16):s.p(9,t+u*.25,42,.05,38)
    if b in(4,16,32,44):s.p(9,t,49,2,95)
    if b==31:[s.p(9,t+u*.25,38,.1,45+u*4) for u in range(16)]
R=[[.75,.75,.5,1,1],[.5,.5,.5,.5,1,1],[1.5,.5,1,1],[.75,.75,1.5,1]]
melody(s,0,ch[8:52],33,R,76,82,32,4);s.save()
# thiếu nhi (dân gian Pháp, thế kỷ 18)
random.seed(1);s=Song('ngoi-sao-nho',88,{0:(10,95,60),1:(46,62,64),2:(73,68,75),3:(48,36,64)})
a="C C G G A A G. F F E E D D C.";m="G G F F E E D. G G F F E E D.";ha=[('C','C'),('F','C'),('F','C'),('G','C')];hm=[('C','F'),('C','G')]*2
t=4
for x,i in enumerate([0,4,7,12]):s.p(1,x,60+i,2,60)
for r in range(3):
    for tx,hh in((a,ha),(m,hm),(a,ha)):
        u=t
        for w in tx.split():
            d=2 if w[-1]=='.' else 1;p=60+12+N[w[0]]
            s.p(0,u,p,d,78)
            if r==1:s.p(2,u,p-0,d,62)
            if r==2 and d==1:s.p(0,u+.5,p+12,.5,45)
            u+=d
        for i,h in enumerate(hh):
            for k,g in enumerate(h):
                c=[48+N[g]+z for z in(0,7,12,16)] if g=='C' else [48+N[g]-12+z for z in(0,7,12,16)]
                for j in range(4):s.p(1,t+i*4+k*2+j*.5,c[j],1,54)
                s.p(3,t+i*4+k*2,c[2],2,40);s.p(3,t+i*4+k*2,c[3],2,40)
        t+=16
s.save()
# Bach BWV 846
random.seed(2);s=Song('bach-prelude',66,{0:(0,105,64)})
B="""C4 E4 G4 C5 E5|C4 D4 A4 D5 F5|B3 D4 G4 D5 F5|C4 E4 G4 C5 E5|C4 E4 A4 E5 A5|C4 D4 F#4 A4 D5|B3 D4 G4 D5 G5|B3 C4 E4 G4 C5|A3 C4 E4 G4 C5|D3 A3 D4 F#4 C5|G3 B3 D4 G4 B4|G3 Bb3 E4 G4 C#5|F3 A3 D4 A4 D5|F3 Ab3 D4 F4 B4|E3 G3 C4 G4 C5|E3 F3 A3 C4 F4|D3 F3 A3 C4 F4|G2 D3 G3 B3 F4|C3 E3 G3 C4 E4|C3 G3 Bb3 C4 E4|F2 F3 A3 C4 E4|F#2 C3 A3 C4 Eb4|Ab2 F3 B3 C4 D4|G2 F3 G3 B3 D4|G2 E3 G3 C4 E4|G2 D3 G3 C4 F4|G2 D3 G3 B3 F4|G2 Eb3 A3 C4 F#4|G2 E3 G3 C4 G4|G2 D3 G3 C4 F4|G2 D3 G3 B3 F4|C2 C3 G3 Bb3 E4"""
t=0
for l in B.split("|"):
    x=[n(i) for i in l.split()]
    for h in(0,2):
        s.p(0,t+h,x[0],2,66);s.p(0,t+h+.25,x[1],1.75,58)
        for j,k in enumerate([2,3,4,2,3,4]):s.p(0,t+h+.5+j*.25,x[k],.5,60)
    t+=4
for ba,f in(("C2 C3","F3 A3 C4 F4 C4 A3 C4 A3 F3 A3 F3 D3 F3 D3"),("C2 B2","G4 B4 D5 F5 D5 B4 D5 B4 G4 B4 D4 F4 E4 D4")):
    x=[n(i) for i in ba.split()];s.p(0,t,x[0],4,64);s.p(0,t+.25,x[1],3.75,58)
    for j,k in enumerate(f.split()):s.p(0,t+.5+j*.25,n(k),.5,60)
    t+=4
for k in"C2 C3 E4 G4 C5".split():s.p(0,t,n(k),5,60)
s.save()
# Pachelbel
random.seed(4);s=Song('canon-re',62,{0:(48,82,45),1:(48,72,85),2:(42,85,64),3:(46,76,64)})
ba="D3 A2 B2 F#2 G2 D2 G2 A2".split();tr=["D M","A M","B m","F# m","G M","D M","G M","A M"]
v1="F#5 E5 D5 C#5 B4 A4 B4 C#5".split();v2="D5 C#5 B4 A4 G4 F#4 G4 E4".split()
v3="D4 F#4 A4 G4 F#4 D4 F#4 E4 D4 B3 D4 A4 G4 B4 A4 G4".split();v4="F#4 D4 E4 C#5 D5 F#5 A5 A4 B4 G4 A4 F#4 D4 D5 D5 C#5".split()
t=0;V=[None,(v1,1),(v2,1),(v3,.5),(v4,.5),(v1,1),(v2,1),(v3,.5),(v1,1)]
for r in range(9):
    for i in range(8):
        s.p(2,t+i,n(ba[i]),1,76);g,q=tr[i].split();c=chord(N[g]+(48 if N[g]>=7 else 60),q)
        for j,k in enumerate([0,1,2,1]):s.p(3,t+i+j*.25,c[k]+(12 if r%2 else 0),.6,58)
    if V[r]:
        for i,k in enumerate(V[r][0]):s.p(0,t+i*V[r][1],n(k),V[r][1],72)
    if r>1:
        for i,k in enumerate(V[r-1][0]):s.p(1,t+i*V[r-1][1],n(k),V[r-1][1],58)
    t+=8
for k in"D2 D3 A3 F#4 D5".split():s.p(0,t,n(k),4,66)
s.save()
