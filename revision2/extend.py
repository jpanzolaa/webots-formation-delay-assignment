from spectral import *
with open(d/'extended.csv','w',newline='') as f:
    w=csv.writer(f);w.writerow('N shape seed D layout rho fd residual dense'.split())
    for n in [5,10]:
        X=np.load(d/f'long{n}.npz')
        for si,shape in enumerate(['circle','grid']):
            for j in range(20):
                for D in (48,50,52,55):
                    for l,label in enumerate(['random','group','sorted','shuffle']):
                        ans=run(X['targets'][si+1],D*X['base'][j,l],False)
                        w.writerow([n,shape,X['seeds'][j],D,label,*ans])
                f.flush()
