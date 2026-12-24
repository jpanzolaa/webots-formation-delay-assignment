#include <math.h>

typedef struct {double x,y;} Pt;
static inline Pt normed(double x,double y){
 double a=sqrt(x*x+y*y); if(a<1e-100)return (Pt){0,0};
 return (Pt){x/a,y/a};
}
__declspec(dllexport) void advance(int n,int batch,int start,int stop,Pt *history,Pt *targets,double *ages,double *gains,double *result,double *horizons,double *target){

 for(int b=0;b<batch;b++){
  Pt *h=history+(long long)b*133*n,*c=targets+b*n;
  double *d=ages+(long long)b*n*n,*g=gains+b*n,*res=result+b*21;
  double *hor=horizons+(long long)b*n*n; int lag[1600];double frac[1600];
  for(int u=0;u<n*n;u++){lag[u]=(int)(2*d[u]);frac[u]=2*d[u]-lag[u];}
  for(int k=start;k<stop;k++){
   int l=k%133;
   Pt *q=h+l*n,*next=h+((l+1)%133)*n;
   double mx=0,my=0,cx=0,cy=0;
   for(int i=0;i<n;i++){
    mx+=q[i].x;my+=q[i].y;
    cx+=q[i].x*c[i].x+q[i].y*c[i].y;
    cy+=q[i].y*c[i].x-q[i].x*c[i].y;
   }
   Pt R=normed(cx,cy); if(R.x==0 && R.y==0)R.x=1; double e=0;
   for(int i=0;i<n;i++){
    double x=q[i].x-mx/n-R.x*c[i].x+R.y*c[i].y;
    double y=q[i].y-my/n-R.y*c[i].x-R.x*c[i].y;
    e+=x*x+y*y;
   }
   if(!k)res[0]=e;
   double v=e/(res[0]>1e-24?res[0]:1.);res[1]=v;
   if(v>=.0001)res[2]=.5*(k+1);
   if(v>=.000025)res[3]=.5*(k+1);
   if(v>=.0004)res[4]=.5*(k+1);
   if(e>=n*.01)res[5]=.5*(k+1);
   if(k==3000||k==6000||k==12000){
     int o=k==3000?6:k==6000?11:16;
     res[o]=sqrt(v);
     for(int j=0;j<4;j++)res[o+1+j]=res[2+j];
   }

   if(k==12000)break;
   for(int i=0;i<n;i++){
    double sx=0,sy=0,rx=0,ry=0;
    for(int j=0;j<n;j++){
     int u=i*n+j,idx=l-lag[u];if(idx<0)idx+=133;
     Pt *a=h+idx*n,*p=h+(idx?idx-1:132)*n;
     double x=a[j].x-a[i].x,y=a[j].y-a[i].y;
     x+=frac[u]*(p[j].x-p[i].x-x);y+=frac[u]*(p[j].y-p[i].y-y);
     if(hor[u]>0){
       int prev=idx<10?idx+123:idx-10;
       Pt *a0=h+prev*n,*p0=h+(prev?prev-1:132)*n;
       double x0=a0[j].x-a0[i].x,y0=a0[j].y-a0[i].y;
       x0+=frac[u]*(p0[j].x-p0[i].x-x0);y0+=frac[u]*(p0[j].y-p0[i].y-y0);
       x+=hor[u]*(x-x0);y+=hor[u]*(y-y0);
     }
     sx+=x;sy+=y;
     rx+=x*c[j].x+y*c[j].y;ry+=y*c[j].x-x*c[j].y;
    }
    Pt r=normed(rx,ry);
    g[i]+=.2*(target[b*n+i]-g[i]);
    double vx=g[i]*(sx+n*(r.x*c[i].x-r.y*c[i].y));
    double vy=g[i]*(sy+n*(r.x*c[i].y+r.y*c[i].x));

    next[i]=(Pt){q[i].x+.5*vx,q[i].y+.5*vy};
   }
  }
 }
}



