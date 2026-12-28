"""Grip deflection screen. Units N, mm. Run with numpy/scipy after build.py."""
import csv,json
from pathlib import Path
import numpy as np
from scipy.optimize import minimize
import scipy.sparse as sp
from scipy.sparse.linalg import splu

root=Path(__file__).resolve().parents[1]
seats=json.loads((root/'mechanical/seats.json').read_text())
# Local coordinates, stick toward +Y. Model each switch separately.
loads=[('SW1',5,-2,2),('SW2',16,-13,2),('SW3',5,-24,2),
       ('SW4',-6,-13,2),('SW5',-14,-21,2),('Click',0,19,5),
       ('Click overload',0,19,10),('Tilt +X',0,19,0),('Tilt -X',0,19,0),
       ('Tilt +Y',0,19,0),('Tilt -Y',0,19,0)]
front=[(x,y) for x in (-17,17) for y in (-33,9,33)]

def plate(step,E,t,nu=.15):
    # Free-edge Kirchhoff plate. Integrate curvature energy by finite differences.
    nx,ny=round(42/step)+1,round(74/step)+1
    def diff(n,order):
        weights=[-1,1] if order==1 else [1,-2,1]
        return sp.diags(weights,range(order+1),shape=(n-order,n),dtype=float)/step**order
    def weight(n):
        return sp.diags([.5]+[1]*(n-2)+[.5])
    X=sp.kron(sp.eye(ny),diff(nx,2),format='csr')
    Y=sp.kron(diff(ny,2),sp.eye(nx),format='csr')
    XY=sp.kron(diff(ny,1),diff(nx,1))
    inner=np.arange(nx*(ny-2)).reshape(ny-2,nx)[:,1:-1].ravel()
    cross=X[nx-2:-(nx-2)].T@Y[inner]
    K=X.T@sp.kron(weight(ny),sp.eye(nx-2))@X+Y.T@sp.kron(sp.eye(ny-2),weight(nx))@Y
    K+=nu*(cross+cross.T)+2*(1-nu)*(XY.T@XY)
    K*=E*t**3/(12*(1-nu**2))*step**2
    def point(x,y):
        return round((y+37)/step)*nx+round((x+21)/step)
    return K.tocsc(),point,nx

def benchmark():
    # Navier series for a simply supported rectangular plate, center point
    # load of 1 N. Only odd sine modes contribute at the center.
    K,point,nx=plate(.5,17000,1.2)
    inside=np.arange(K.shape[0]).reshape(-1,nx)[1:-1,1:-1].ravel()
    force=(inside==point(0,0)).astype(float)
    measured=force@splu(K[inside,:][:,inside]).solve(force)
    D=17000*1.2**3/(12*(1-.15**2))
    odd=np.arange(1,402,2)
    terms=((odd[:,None]/42)**2+(odd/74)**2)**-2
    reference=4*terms.sum()/(42*74*np.pi**4*D)
    print('Center compliance benchmark, numerical / series:',measured,reference)
    assert abs(measured/reference-1)<.005

def evaluate(hand,K,point,nx,gap,plot):
    sign=1 if hand=='Left' else -1
    # Each shelf bears near the outside edge. Use cantilever compliance,
    # including shear, and a series spring for the return web.
    rear=[]
    for side,y,w,h,start in seats[hand]:
        r=20 if start>19 else 19 if start>16 else 16.5
        L=21.9-r
        compliance=(4*L**3/h**3+2.7*1.2*L/h)/(1400*w)+1/180
        rear.append((side*sign*r,(y+5)*sign,1/compliance))
    if plot:plot[1][hand]=rear
    contacts=rear+[(x,y,-200.) for x,y in front]
    ids=np.array([point(x,y) for x,y,_ in contacts])
    stiffness=np.array([k for _,_,k in contacts])
    N=K.shape[0]
    # Condense the plate to the contact points. Temporary springs remove
    # rigid-body modes and are subtracted in the active-set solve below.
    B=np.zeros((N,len(ids)))
    B[ids,:]=np.eye(len(ids))
    F=np.zeros((N,len(loads)))
    for i,(label,x,y,force) in enumerate(loads):
        F[point(x,y),i]=force
        if label.startswith('Tilt'):
            # 2 N lateral input 12 mm above the board, represented by
            # a 24 N mm couple. In-plane pin loads are outside this model.
            dx,dy=(6,0) if label.endswith('X') else (0,6)
            a=2 if '+' in label else -2
            F[point(x+dx,y+dy),i]=a
            F[point(x-dx,y-dy),i]=-a
    lu=splu(K+sp.csc_matrix((abs(stiffness),(ids,ids)),shape=K.shape))
    G=lu.solve(B)
    free=lu.solve(F)
    inverse=np.linalg.inv(G[ids,:])
    condensed=inverse-np.diag(abs(stiffness))
    rows=[]
    for i,(label,x,y,force) in enumerate(loads):
        def reaction(u):
            return abs(stiffness)*np.where(stiffness>0,np.maximum(0,u-gap),np.minimum(0,u))
        rhs=inverse@free[ids,i]
        def energy(u):
            r=reaction(u)
            return .5*(u@condensed@u+r@(r/abs(stiffness)))-rhs@u,condensed@u+r-rhs
        u=minimize(energy,free[ids,i]+gap/2,jac=True,method='BFGS',options={'gtol':1e-9}).x
        # Polish with the contact set selected by the convex energy solve.
        active=((u>gap)&(stiffness>0))|((u<0)&(stiffness<0))
        u=np.linalg.solve(condensed+np.diag(abs(stiffness)*active),
                          rhs+gap*active*np.maximum(stiffness,0))
        assert max(abs(energy(u)[1]))<1e-7,(hand,label)
        d=free[:,i]+G@(abs(stiffness)*u-reaction(u))
        imbalance=F[:,i]-B@reaction(u)
        assert abs(imbalance.sum())<1e-5
        grid=imbalance.reshape(-1,nx)
        for axis in (0,1):
            line=grid.sum(axis=axis)
            assert abs(line@np.arange(len(line)))<1e-4
        if plot and label in ('SW4','Click'):
            plot[0][hand,label]=(d.reshape(-1,nx),x,y)
        rows.append([hand,label,force,d[point(x,y)],max(abs(d))])
    return rows

def run(step,E,t,gap=0,plot=None):
    K,p,nx=plate(step,E,t)
    return [row for hand in seats for row in evaluate(hand,K,p,nx,gap,plot)]

if __name__=='__main__':
    benchmark()
    coarse=run(1,17000,1.2)
    plot=({}, {})
    fine=run(.5,17000,1.2,plot=plot)
    soft=run(.5,14000,1.1)
    loose=run(.5,14000,1.1,.1)
    (root/'build').mkdir(exist_ok=True)
    from flex_view import draw
    draw(root/'build/flex.svg',*plot)
    with (root/'build/flex.csv').open('w',newline='') as f:
        writer=csv.writer(f)
        writer.writerow(['Grip','Load','Axial N','At control mm','Peak absolute mm','Coarse peak mm','Soft thin peak mm','Thin with 0.1 gap mm'])
        for row,c,w,g in zip(fine,coarse,soft,loose):
            result=row[:3]+[round(v,5) for v in row[3:]+[c[4],w[4],g[4]]]
            writer.writerow(result)
            print(*result)
            assert abs(row[4]-c[4])<.005
            if row[2]<=5:assert max(row[4],w[4])<.10,result
