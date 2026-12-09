#include "neuronic_stack.h"

/* fCLK = 2.048 MHz, tCLK = 488.28125 ns. tDR = 8192/4096/2048 tCLK at 250/500/1000 SPS;
 * tSETTLE = 32777/16393/8201 tCLK [DS-verified SBAS499C Table 7 p.35, §9.4.1.1 p.34]. */
#define FCLK_HZ 2048000u

static uint32_t tdr_tclk(uint16_t rate_sps)
{
    switch (rate_sps) {
    case 250u:
        return 8192u;
    case 500u:
        return 4096u;
    case 1000u:
        return 2048u;
    default:
        return 0u;
    }
}

static uint32_t tsettle_tclk(uint16_t rate_sps)
{
    switch (rate_sps) {
    case 250u:
        return 32777u;
    case 500u:
        return 16393u;
    case 1000u:
        return 8201u;
    default:
        return 0u;
    }
}

static uint32_t tclk_to_us_ceil(uint32_t tclk)
{
    return (uint32_t)(((uint64_t)tclk * 1000000u + FCLK_HZ - 1u) / FCLK_HZ);
}

uint32_t neuronic_period_us(uint16_t rate_sps)
{
    return tclk_to_us_ceil(tdr_tclk(rate_sps));
}

uint32_t neuronic_settle_us(uint16_t rate_sps)
{
    return tclk_to_us_ceil(tsettle_tclk(rate_sps));
}

uint8_t neuronic_settle_frames(uint16_t rate_sps)
{
    const uint32_t tdr = tdr_tclk(rate_sps);
    if (tdr == 0u) {
        return 0u;
    }
    return (uint8_t)((tsettle_tclk(rate_sps) + tdr - 1u) / tdr);
}

/* Read-time budget per DRDY [calculated model; constants tagged in neuronic_stack.h]:
 *   per device = ceil(8 * bytes / SCLK) + CS overhead (2 + 3 + 2 us) + 25 us software
 *   total      = 100 us ISR-to-task latency + N * per device + 10 us update guard
 * A rate fits when total <= tDR / 2, leaving half the period for checks, the ring push and
 * latency outliers. The 10 us guard is the contract's "finish >= 10 us before the next
 * update"; the runtime LATE flag measures the real margin on every frame. */
bool neuronic_read_budget(uint8_t devices,
                          uint8_t device_bytes,
                          uint32_t sclk_hz,
                          uint16_t rate_sps,
                          neuronic_budget_t *budget)
{
    const uint32_t period = neuronic_period_us(rate_sps);
    if (budget == NULL || devices == 0u || devices > NEURONIC_MAX_SLOTS || device_bytes == 0u ||
        sclk_hz == 0u || period == 0u) {
        return false;
    }
    const uint32_t bits = 8u * device_bytes;
    const uint32_t per_device_transfer =
        (uint32_t)(((uint64_t)bits * 1000000u + sclk_hz - 1u) / sclk_hz);
    budget->period_us = period;
    budget->transfer_us = devices * per_device_transfer;
    budget->total_us = NEURONIC_BUDGET_WAKE_LATENCY_US +
                       devices * (per_device_transfer + NEURONIC_BUDGET_CS_OVERHEAD_US +
                                  NEURONIC_BUDGET_SOFTWARE_PER_DEVICE_US) +
                       NEURONIC_UPDATE_GUARD_US;
    budget->limit_us = period / 2u;
    budget->fits = budget->total_us <= budget->limit_us;
    return true;
}
