#include <math.h>

typedef struct {double x,y;} Pt;
static inline Pt normed(double x,double y){
 double a=sqrt(x*x+y*y); if(a<1e-100)return (Pt){0,0};
 return (Pt){x/a,y/a};
}
__declspec(dllexport) void advance(int n,int batch,int start,int stop,Pt *history,Pt *targets,double *ages,double *gains,double *result){

 for(int b=0;b<batch;b++){
  Pt *h=history+(long long)b*122*n,*c=targets+b*n;
  double *d=ages+(long long)b*n*n,*g=gains+b*n,*res=result+b*6;
  int lag[1600];double frac[1600];
  for(int u=0;u<n*n;u++){lag[u]=(int)(2*d[u]);frac[u]=2*d[u]-lag[u];}
  for(int k=start;k<stop;k++){
   int l=k%122;
   Pt *q=h+l*n,*next=h+((l+1)%122)*n;
   double mx=0,my=0,cx=0,cy=0;
   for(int i=0;i<n;i++){
    mx+=q[i].x;my+=q[i].y;
    cx+=q[i].x*c[i].x+q[i].y*c[i].y;
    cy+=q[i].y*c[i].x-q[i].x*c[i].y;
   }
   Pt R=normed(cx,cy); double e=0;
   for(int i=0;i<n;i++){
    double x=q[i].x-mx/n-R.x*c[i].x+R.y*c[i].y;
    double y=q[i].y-my/n-R.y*c[i].x-R.x*c[i].y;
    e+=x*x+y*y;
   }
   if(!k)res[0]=e;
   double v=e/res[0];res[1]=v;
   if(v>=.0001)res[2]=.5*(k+1);
   res[3]+=(k==0||k==3000?.25:.5)*v;
   if(v>res[4])res[4]=v;
   if(k==3000)break;
   for(int i=0;i<n;i++){
    double sx=0,sy=0,rx=0,ry=0;
    for(int j=0;j<n;j++){
     int u=i*n+j,idx=l-lag[u];if(idx<0)idx+=122;
     Pt *a=h+idx*n,*p=h+(idx?idx-1:121)*n;
     double x=a[j].x-a[i].x,y=a[j].y-a[i].y;
     x+=frac[u]*(p[j].x-p[i].x-x);y+=frac[u]*(p[j].y-p[i].y-y);
     sx+=x;sy+=y;
     rx+=x*c[j].x+y*c[j].y;ry+=y*c[j].x-x*c[j].y;
    }
    Pt r=normed(rx,ry);
    double vx=g[i]*(sx+n*(r.x*c[i].x-r.y*c[i].y));
    double vy=g[i]*(sy+n*(r.x*c[i].y+r.y*c[i].x));
    res[5]+=.5*(vx*vx+vy*vy)/n;
    next[i]=(Pt){q[i].x+.5*vx,q[i].y+.5*vy};
   }
  }
 }
}

