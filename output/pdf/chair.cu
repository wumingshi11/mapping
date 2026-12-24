// One thread solves one reference ray. Each projected sample has
// a fixed Gaussian footprint g and colour c. A logit is shared per wall ray.
#include <cuda_runtime.h>
#include <cstdio>
#include <cmath>

__global__ void fit(const double *in, double *out, int n, int m, int steps,
                    int mode, double lambda) {
    int j=blockIdx.x*blockDim.x+threadIdx.x;
    if(j>=n)return;
    double h=log(4.), b=.5;
    for(int step=0;step<=steps;step++){
        double gb=0, gh=0, s=1/(1+exp(-h));
        for(int i=0;i<5;i++){
            if(i==4 && step<steps)continue;
            const double *v=in+(j*5+i)*(2*m+1);
            // Recursion from the opaque surface to the nearest Gaussian.
            double color=b, dh=0, T=1;
            for(int k=m-1;k>=0;k--){
                double a=s*v[2*k], c=v[2*k+1];
                dh=(1-a)*dh+a*(1-s)*(c-color);
                color+=a*(c-color);
                T*=1-a;
            }
            if(step==steps){
                out[12*j+i]=color;
                out[12*j+5+i]=T;
            } else {
                double y=v[2*m], e=color-y;
                double mask=1/(1+exp(-10*(T-.5)));
                gb+=e*T+lambda*mask*(b-y);
                gh+=e*dh;
            }
        }
        if(step==steps){out[12*j+10]=b;out[12*j+11]=h;break;}
        if(mode!=2)b=fmin(1.,fmax(0.,b-.2*gb));
        if(mode!=1)h-=5.*gh;
    }
}
#define CK(op) do{cudaError_t e=(op);if(e!=cudaSuccess){fprintf(stderr,"%s\n",cudaGetErrorString(e));return 1;}}while(0)
extern "C" int train(const double *in,double *out,int n,int m,int steps,int mode,double lam){
    double *x,*y;size_t l=sizeof(double)*n*5*(2*m+1),r=sizeof(double)*n*12;
    CK(cudaMalloc(&x,l)); CK(cudaMalloc(&y,r));
    CK(cudaMemcpy(x,in,l,cudaMemcpyHostToDevice));
    fit<<<(n+63)/64,64>>>(x,y,n,m,steps,mode,lam);
    CK(cudaGetLastError());
    CK(cudaMemcpy(out,y,r,cudaMemcpyDeviceToHost));
    CK(cudaFree(x));CK(cudaFree(y));return 0;
}
