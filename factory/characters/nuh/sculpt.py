# نحت السفينة (الفُلك). الوحدة تقريبية، x قدّام، y فوق، z للجنب. مفيش أي شخص.
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from sdf import *
def rbox(c,h,r=.02):
    X,Y,Z=ax();q=[np.abs(X-c[0])-h[0]+r,np.abs(Y-c[1])-h[1]+r,np.abs(Z-c[2])-h[2]+r]
    o=np.sqrt(sum(np.maximum(a,0)**2 for a in q));return o+np.minimum(np.maximum(q[0],np.maximum(q[1],q[2])),0)-r
def full():
    X,Y,Z=ax()
    # البدن: بيضاوي مقطوع من فوق، وأطرافه طالعة لفوق
    B=ell((0,.64,0),(1.55,.62,.46));B=np.maximum(B,Y-.80-.10*(X/1.5)**2)
    B=sm(B,path(crv([((1.20,.45,0),.20),((1.46,.70,0),.12),((1.60,1.00,0),.055)]),.55,.02),.10)
    B=sm(B,path(crv([((-1.20,.45,0),.20),((-1.44,.70,0),.12),((-1.56,.96,0),.055)]),.55,.02),.10)
    B=sm(B,ell((0,.80,0),(1.40,.035,.44)),.03)          # حافة السطح
    # البيت اللي فوق
    Cb=rbox((-.05,1.06,0),(.92,.27,.33),.03)
    Rf=np.maximum(np.abs(X+.05)-1.04,np.maximum(1.30-Y,(Y-1.56)*.85+np.abs(Z)*.62))
    Cb=sm(Cb,Rf,.02)
    Cb=sub(Cb,rbox((.32,1.00,.34),(.13,.20,.06),.02),.01)    # الباب
    for x in(-.62,-.28,.70):Cb=sub(Cb,rbox((x,1.14,.34),(.07,.06,.05),.015),.008)  # شبابيك
    B=sm(B,Cb,.03)
    # منحدر قدّام الباب
    Rp=rbox((.32,.66,.62),(.12,.012,.30),.01);a=np.radians(-34);y2=(Y-.66)*np.cos(a)-(Z-.62)*np.sin(a);z2=(Y-.66)*np.sin(a)+(Z-.62)*np.cos(a)
    Rp=np.sqrt(np.maximum(np.abs(X-.32)-.12,0)**2+np.maximum(np.abs(y2)-.012,0)**2+np.maximum(np.abs(z2)-.30,0)**2)-.006
    return B,Rp
what=sys.argv[1:] or ['c','r']
if 'c' in what:
    grid((-1.75,-.04,-.52),(1.75,1.62,.52),.0115);B,_=full();save('c',*tomesh(B),(0,0,0),.034)
if 'r' in what:
    grid((.12,.30,.20),(.52,.86,.98),.008);_,R=full();save('r',*tomesh(R),(.32,.82,.40),.03,.002)
