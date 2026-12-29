#include <stddef.h>
#include "arya.h"
#include "canon.h"
#include <math.h>

static double circle(double x) {
    x = fmod(x, 360.0);
    if (x < 0) x += 360;
    return (x == 0 || x >= 360) ? 0 : x;
}

double arya_epoch_jd_ut(void) { return EPOCH; }

double arya_jya(double degrees) {
    if (!isfinite(degrees)) return NAN;
    double x = circle(degrees);
    double sign = x > 180 ? -1 : 1;
    if (x > 180) x -= 180;
    if (x > 90) x = 180-x;
    double z = x / STEP;
    if (z >= 24) return sign * RADIUS;
    int i = (int)z;
    return sign * (table[i] + (z-i)*(table[i+1]-table[i]));
}

double arya_arc(double jya) {
    double x = fabs(jya);
    if (!(x <= RADIUS)) return NAN;
    int lo = 0, hi = 24;
    while (hi-lo > 1) {
        int mid = (hi+lo)/2;
        if (table[mid] < x) lo = mid;
        else hi = mid;
    }
    return copysign(STEP*(lo+(x-table[lo])/(table[hi]-table[lo])), jya);
}

double arya_track_angle(int track, double days) {
    if (track < 0 || track >= 9 || !isfinite(days)) return NAN;
    /* Reduce whole days before multiplication. Even the lunar product
       fits in int64_t. Keep the fractional part separate for BCE inputs. */
    double whole;
    double part = modf(days, &whole);
    int64_t d = (int64_t)fmod(whole, PERIOD);
    int64_t n = rev[track];
    int64_t residue = ((d + QUARTERS*(PERIOD/4))*n) % PERIOD;
    if (residue < 0) residue += PERIOD;
    return circle((residue+n*part)*(360.0/PERIOD));
}

/* III.17–24. Reverse the anomaly for śīghra and normalize by its karṇa. */
static double equation(double k, const double pair[2], int fast) {
    double s = arya_jya(k);
    double c = (pair[0] + (pair[1]-pair[0])*fabs(s)/RADIUS)/360.0;
    double b = c*s;
    if (!fast) return -arya_arc(b);
    double side = RADIUS+c*arya_jya(90-k);
    return arya_arc(b*RADIUS/sqrt(b*b+side*side));
}

static double position(int body, double days, double *slow, double *fast) {
    if (body < 0 || body >= AR_COUNT || !isfinite(days)) return NAN;
    if (body >= AR_RAHU)
        return circle(arya_track_angle(AR_MOON_NODE,days)+(body==AR_KETU ? 180 : 0));
    double a = arya_track_angle(body,days);
    double u = body == AR_MOON ? arya_track_angle(AR_MOON_APSIS,days) : apsides[body];
    if (body < AR_MERCURY) return circle(a+equation(a-u,manda[body],0));
    double solar = arya_track_angle(AR_SUN_MEAN,days);
    double m, s, p;
    if (body <= AR_VENUS) {
        m = solar;
        s = a;
        u -= 0.5 * equation(s-m,sighra[body],1);
        p = m;
    } else {
        m = a;
        s = solar;
        p = m + 0.5 * equation(m-u,manda[body],0);
        p += 0.5 * equation(s-p,sighra[body],1);
    }
    double t = m + equation(p-u,manda[body],0);
    if (slow) *slow = p-u;
    if (fast) *fast = s-t;
    return circle(t+equation(s-t,sighra[body],1));
}

double arya_speed(int body, double days) {
    double lo=days-0.05, hi=days+0.05;
    if (!(hi > lo)) return NAN;
    double dx=arya_longitude(body,hi)-arya_longitude(body,lo);
    return (circle(dx+180)-180)/(hi-lo);
}

double arya_phase(double days) {
    return circle(arya_longitude(AR_MOON,days)-arya_longitude(AR_SUN,days));
}

int arya_snapshot(double days, double *longitude, uint8_t *q) {
    if (!isfinite(days)) return -1;
    double x[AR_COUNT];
    for (int i=0; i<AR_COUNT; ++i) {
        x[i]=arya_longitude(i,days);
        if (!isfinite(x[i])) return -1;
    }
    for (int i=0; i<AR_COUNT; ++i) {
        if (longitude) longitude[i]=x[i];
        if (q) q[i]=(uint8_t)(x[i]*3/10);
    }
    return 1+(int)(circle(x[AR_MOON]-x[AR_SUN])/12);
}

double arya_longitude(int body, double days) {
    return position(body,days,NULL,NULL);
}

static double distance_factor(double k, const double pair[2], int fast) {
    double b = arya_jya(k), a = arya_jya(90-k);
    double scale = (pair[0]+(pair[1]-pair[0])*fabs(b)/RADIUS)/360;
    if (fast) return hypot(b*scale,RADIUS+a*scale);
    double r = RADIUS;
    for (int i=0; i<48; i++) {
        double next = hypot(b,a+scale*r);
        if (fabs(next-r) < 1e-9) return next;
        r=next;
    }
    return NAN;
}

double arya_latitude(int body, double days, int moving) {
    if (body<0 || body>=AR_COUNT || !isfinite(days)) return NAN;
    if (body==AR_SUN || body>=AR_RAHU) return 0;
    double slow=0, fast=0;
    double lon = position(body,days,&slow,&fast);
    if (body==AR_MOON)
        return arya_arc(arya_jya(incl[body])*arya_jya(lon-arya_track_angle(AR_MOON_NODE,days))/RADIUS);
    double node = node_deg[body-2];
    if (moving)
        node = circle(360*node_rev[body-2]*(KALI_YEARS+days*rev[0]/PERIOD)/NODE_PERIOD);
    double arg = body <= AR_VENUS ? arya_track_angle(body,days) : lon;
    double r = distance_factor(slow,manda[body],0)*distance_factor(fast,sighra[body],1)/RADIUS;
    return incl[body]*arya_jya(arg-node)/r;
}
