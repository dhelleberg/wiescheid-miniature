import numpy as np,pickle
C,D,trees,*_=pickle.load(open('../Nord/data/model.bin','rb'))
a=-.576;c,s=np.cos(a),np.sin(a)
def xy(u,v):return -395+u*c-v*s,784+u*s+v*c
for y in (22,20,17,14,8,2,-6,-10,-15,-20,-22):
 print(y,[round(float(D[1600-round(Y),1080+round(X)]),1) for X,Y in [xy(x,y) for x in (-40,-33,-29,-24,-20,-15,-8,0,10,15,20,25,30)]])
for x,y in [(-390,792),(-392,781),(-402,793),(-399,798),(-396,802),(-374,784),(-393,773),(-398,775.8),(-387,769)]:
 print(x,y,round((x+395)*c+(y-784)*s,1),round(-(x+395)*s+(y-784)*c,1))
