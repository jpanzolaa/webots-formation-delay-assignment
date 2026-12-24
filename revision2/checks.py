from pathlib import Path
import ctypes as ct,numpy as np
p=Path('controllers/gains/core.dll').resolve()
run=ct.CDLL(str(p)).advance
run.argtypes=[ct.c_int]*4+[ct.c_void_p]*7
run.restype=None
a=np.array([1.,-1.],complex)
h=np.tile(2*a,(133,1));D=np.zeros((2,2));g=np.ones(2)*.015
res=np.zeros(6);target=g.copy()/2
for k,factor in enumerate([.9,.82]):
 before=h[k].copy()
 run(2,1,k,k+1,*[x.ctypes.data for x in (h,a,D,g,res,D,target)])
 assert np.allclose(g,.015*factor)
 assert np.allclose(h[k+1],before+.015*factor*(a-before))
 print('gain',g,'factor',factor)
for n in (5,10,20,40):
 X=np.load(f'datos/long{n}.npz')
 old=np.load(f'../revision/datos/static{n}.npz')
 assert all(np.array_equal(X[k],old[k]) for k in X.files)
 print(n,'same matrices, starts and targets')
