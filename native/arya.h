#ifndef ARYA_H
#define ARYA_H
#include <stdint.h>
#ifdef __cplusplus
extern "C" {
#endif

enum arya_body { AR_SUN, AR_MOON, AR_MERCURY, AR_VENUS, AR_MARS,
                 AR_JUPITER, AR_SATURN, AR_RAHU, AR_KETU, AR_COUNT };
enum arya_track { AR_SUN_MEAN, AR_MOON_MEAN, AR_MERCURY_FAST, AR_VENUS_FAST,
                  AR_MARS_MEAN, AR_JUPITER_MEAN, AR_SATURN_MEAN,
                  AR_MOON_APSIS, AR_MOON_NODE };
/* All times except the epoch are fractional days since the Kali epoch.
   Scalar errors return NAN. Output arrays have exactly AR_COUNT elements.
   Angular units are degrees, except jyā which has radius 3438. */
double arya_epoch_jd_ut(void);
double arya_jya(double degrees);
double arya_arc(double jya);
double arya_track_angle(int track, double days);
double arya_longitude(int body, double days);
double arya_latitude(int body, double days, int moving_nodes);
double arya_speed(int body, double days);
double arya_phase(double days);
/* Returns tithi 1..30 or -1 on invalid input. Either output may be NULL.
   q is zero-based from Aśvinī, one byte per body. */
int arya_snapshot(double days, double *longitude, uint8_t *q);
#ifdef __cplusplus
}
#endif
#endif
