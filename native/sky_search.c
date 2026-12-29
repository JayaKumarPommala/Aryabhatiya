/* Relative angles only. No Julian date, eclipse or candidate origin is supplied.
   Run through sky_audit.py to keep the diagnostic record. */
#include "arya.h"
#include "canon.h"
#include <math.h>
#include <stdio.h>
#include <stdlib.h>

static double wanted[7];
static const int order[] = {AR_SATURN,AR_JUPITER,AR_MOON,AR_MARS,AR_VENUS,AR_MERCURY};
static const double limits[] = {.01,1,3,5,10,15};
static const double rates[] = {0,16,256,256,256,4,4};
static const double pad = .001;
static double tolerance;
static long pruned[7], possible, cells, hits[6], days;
static double best[3] = {181,181,181};
static long indices[3];

static double error(int b, double t, double sun) {
    return fabs(remainder(arya_longitude(b,t)-sun-wanted[b],360.0));
}

/* If any centre error exceeds the tolerance plus the most an angle
   can move over a half interval, no point in that interval can match.
   An unresolved cell is retained, never counted as an exclusion. */
static void check_interval(double mid, double half) {
    cells++;
    double maxerr=0;
    double sun=arya_longitude(AR_SUN,mid);
    for (int i=0;i<6;i++) {
        int b=order[i];
        double err=error(b,mid,sun);
        maxerr=fmax(maxerr,err);
        if (err > tolerance+rates[b]*half+pad) {
            pruned[b]++;
            return;
        }
    }
    if (maxerr<=tolerance || half<1e-7) { possible++; return; }
    check_interval(mid-half/2,half/2);
    check_interval(mid+half/2,half/2);
}

static void rank_day(long day, double fraction) {
    days++;
    double t=day+fraction, score=0;
    /* The Sun and Saturn equations together are smaller than 20 degrees. */
    double mean=fabs(remainder(arya_track_angle(AR_SATURN_MEAN,t)-
                               arya_track_angle(AR_SUN_MEAN,t)-wanted[AR_SATURN],360));
    if (mean>20+fmax(best[2],limits[5])) return;
    double sun=arya_longitude(AR_SUN,t);
    for (int i=0;i<6;i++) {
        score=fmax(score,error(order[i],t,sun));
        if (score>limits[5] && score>=best[2]) return;
    }
    for (int i=0;i<6;i++) if (score<=limits[i]) hits[i]++;
    for (int i=0;i<3;i++) if (score<best[i]) {
        for (int j=2;j>i;j--) { best[j]=best[j-1]; indices[j]=indices[j-1]; }
        best[i]=score; indices[i]=day;
        break;
    }
}

int main(void) {
    int residue;
    double fraction;
    if (scanf("%d%lf",&residue,&fraction)!=2 || residue<0 || residue>=7 ||
        !(fraction>=0 && fraction<1)) return 2;
    for (int b=1;b<=6;b++)
        if (scanf("%lf",&wanted[b])!=1 || !(wanted[b]>=0 && wanted[b]<360)) return 2;
    const long quarter=PERIOD/4;
    const double cycle=(double)PERIOD/(rev[1]-rev[0]);
    printf("{\"quarter\":%ld,\"continuous\":[",quarter);
    for (int j=0;j<2;j++) {
        long windows=0;
        cells=possible=0;
        tolerance=limits[j];
        for (int i=1;i<=6;i++) pruned[i]=0;
        /* The two manda terms plus tolerance are less than a day's
           mean elongation. Include windows crossing either endpoint. */
        for (long i=-1;i<=(rev[1]-rev[0])/4;i++) {
            double centre=(i+wanted[1]/360)*cycle;
            double a=fmax(0,centre-1), b=fmin(quarter,centre+1);
            if (a<=b) { check_interval((a+b)*.5,(b-a)*.5); windows++; }
        }
        printf("%s{\"tolerance\":%g,\"windows\":%ld,\"cells\":%ld,\"possible\":%ld,\"pruned\":[",
               j?",":"",tolerance,windows,cells,possible);
        for (int i=1;i<=6;i++) printf("%s%ld",i>1?",":"",pruned[i]);
        printf("]}");
    }
    for (long k=residue;k<quarter;k+=7) rank_day(k,fraction);
    printf("],\"days\":%ld,\"best\":[",days);
    for (int i=0;i<3;i++) printf("%s[%ld,%.10f]",i?",":"",indices[i],best[i]);
    printf("],\"thresholds\":[");
    for (int i=0;i<6;i++) printf("%s[%g,%ld]",i?",":"",limits[i],hits[i]);
    puts("]}");
    return 0;
}
