#include "neuronic_stack.h"

#include <string.h>

neuronic_status_t neuronic_status_decode(const uint8_t status[3])
{
    neuronic_status_t decoded = {
        .prefix_ok = (status[0] & 0xF0u) == 0xC0u,
        .slot_code = (uint8_t)((status[2] >> 2) & 0x03u),
        .pg = ((status[2] >> 1) & 0x01u) != 0u,
        .mark = (status[2] & 0x01u) != 0u
    };
    return decoded;
}

/* GPIO register: GPIOD[4:1] in bits 7:4, GPIOC[4:1] in bits 3:0 [DS-verified SBAS499C
 * §9.6.1.14 p.58]. Slot code = GPIO4:GPIO3 (R84:R83 straps), PG = GPIO2, MARK = GPIO1
 * [repo-verified hardware-a0.7/interface-a07.json slots]. */
uint8_t neuronic_gpio_slot_code(uint8_t gpio_register)
{
    return (uint8_t)((gpio_register >> 6) & 0x03u);
}

bool neuronic_gpio_pg(uint8_t gpio_register)
{
    return ((gpio_register >> 5) & 0x01u) != 0u;
}

bool neuronic_code_saturated(const uint8_t sample[3])
{
    return (sample[0] == 0x7Fu && sample[1] == 0xFFu && sample[2] == 0xFFu) ||
           (sample[0] == 0x80u && sample[1] == 0x00u && sample[2] == 0x00u);
}

static bool id_answers(uint8_t id)
{
    return id != 0x00u && id != 0xFFu && (id & 0x10u) != 0u;
}

neuronic_base_class_t neuronic_classify_base(uint8_t id, uint8_t gpio_register)
{
    if (!id_answers(id)) {
        return NEURONIC_BASE_NO_CLOCK;
    }
    const uint8_t device = (uint8_t)(id & 0x1Fu);
    if (device == NEURONIC_ID_ADS1299_8) {
        return NEURONIC_BASE_A05;
    }
    if (device != NEURONIC_ID_ADS1299_6) {
        return NEURONIC_BASE_UNSUPPORTED;
    }
    switch (neuronic_gpio_slot_code(gpio_register)) {
    case 0x01u:
        return NEURONIC_BASE_A07;
    case 0x00u:
        return NEURONIC_BASE_AMBIGUOUS;
    default:
        return NEURONIC_BASE_WRONG_SLOT;
    }
}

neuronic_exp_class_t neuronic_classify_expansion(uint8_t slot, uint8_t id, uint8_t gpio_register)
{
    if (id == 0x00u && gpio_register == 0x00u) {
        return NEURONIC_EXP_ABSENT;
    }
    if (id_answers(id) && (id & 0x1Fu) == NEURONIC_ID_ADS1299_6 &&
        neuronic_gpio_slot_code(gpio_register) == slot) {
        return NEURONIC_EXP_PRESENT;
    }
    return NEURONIC_EXP_WRONG;
}

bool neuronic_mark_flag(neuronic_mark_class_t prev,
                        neuronic_mark_class_t cur,
                        neuronic_mark_class_t next)
{
    if (cur != NEURONIC_MARK_DISAGREE) {
        return false;
    }
    if (next != NEURONIC_MARK_LOW && next != NEURONIC_MARK_HIGH) {
        return true; /* disagreement continues, or nothing follows to confirm an edge */
    }
    if (prev == NEURONIC_MARK_NONE) {
        return false; /* first frame of an epoch, next frame agrees */
    }
    if (prev == NEURONIC_MARK_DISAGREE) {
        return true;
    }
    return prev == next; /* a split without a level change is not an edge */
}

void neuronic_check_reset(neuronic_check_state_t *state)
{
    memset(state, 0, sizeof(*state));
}

void neuronic_check_frame(neuronic_check_state_t *state,
                          neuronic_variant_t variant,
                          uint8_t slot_bitmap,
                          const uint8_t *raw,
                          neuronic_frame_verdict_t *verdict)
{
    memset(verdict, 0, sizeof(*verdict));
    verdict->mark = NEURONIC_MARK_NONE;

    if (variant == NEURONIC_VARIANT_A05) {
        /* A0.5 milestone-1 check only: status prefix 1100. */
        if (!neuronic_status_decode(raw).prefix_ok) {
            verdict->flags |= NEURONIC_FLAG_STATUS_BAD;
            verdict->slot_flags[0] |= NEURONIC_FLAG_STATUS_BAD;
        }
        return;
    }

    bool all_saturated = true;
    bool any_present = false;
    bool mark_seen = false;
    bool mark_level = false;
    bool mark_disagree = false;
    size_t offset = 0;
    for (uint8_t index = 0; index < NEURONIC_MAX_SLOTS; ++index) {
        if ((slot_bitmap & (1u << index)) == 0u) {
            continue;
        }
        any_present = true;
        const uint8_t slot = (uint8_t)(index + 1u);
        const uint8_t *device = raw + offset;
        const uint8_t *data = device + 3;
        offset += NEURONIC_ADS1299_6_FRAME_BYTES;
        uint8_t flags = 0;

        const neuronic_status_t status = neuronic_status_decode(device);
        if (!status.prefix_ok) {
            flags |= NEURONIC_FLAG_STATUS_BAD;
        } else {
            if (status.slot_code != slot) {
                flags |= NEURONIC_FLAG_SLOT_MISMATCH;
            }
            if (!status.pg) {
                flags |= NEURONIC_FLAG_GPIO2_LOW;
            }
            if (!mark_seen) {
                mark_seen = true;
                mark_level = status.mark;
            } else if (status.mark != mark_level) {
                mark_disagree = true;
            }
        }

        bool module_unsaturated = false;
        for (unsigned channel = 0; channel < 6u; ++channel) {
            if (!neuronic_code_saturated(data + 3u * channel)) {
                module_unsaturated = true;
            }
        }
        if (module_unsaturated) {
            all_saturated = false;
        }
        /* Stalled expansion: unsaturated, byte-exact repeat of all 18 data bytes. The base
         * cannot stall without stopping DRDY, which the timeout catches. */
        if (slot != 1u && state->have_prev[index] && module_unsaturated &&
            memcmp(state->prev[index], data, 18u) == 0) {
            flags |= NEURONIC_FLAG_STALLED;
        }
        memcpy(state->prev[index], data, 18u);
        state->have_prev[index] = true;

        verdict->slot_flags[index] = flags;
        verdict->flags |= flags;
    }

    if (any_present && all_saturated) {
        verdict->flags |= NEURONIC_FLAG_REF_FAULT;
    }
    if (mark_seen) {
        verdict->mark = mark_disagree ? NEURONIC_MARK_DISAGREE
                                      : (mark_level ? NEURONIC_MARK_HIGH : NEURONIC_MARK_LOW);
    }
}
