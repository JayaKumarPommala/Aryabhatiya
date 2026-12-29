#include "arya.h"
#include <stdio.h>
#include <math.h>
#include <time.h>
#include <inttypes.h>

int main(void) {
    const int count = 1000000;
    double x[AR_COUNT];
    uint8_t q[AR_COUNT];
    uint64_t checksum = 0;
    clock_t begin = clock();
    for (int k=0; k<count; ++k) {
        int t = arya_snapshot(k-500000.25, x, q);
        if (t < 1 || t > 30 || q[AR_KETU] != (q[AR_RAHU]+54)%108) return 1;
        checksum += t;
        for (int i=0; i<AR_COUNT; ++i) {
            if (!(x[i]>=0 && x[i]<360 && q[i]<108)) return 1;
            checksum += (i+1)*q[i];
        }
    }
    double seconds = (double)(clock()-begin)/CLOCKS_PER_SEC;
    printf("snapshots=%d cpu_seconds=%.6f ns_per_snapshot=%.1f checksum=%" PRIu64 "\n",
           count, seconds, 1e9*seconds/count, checksum);
    return 0;
}
