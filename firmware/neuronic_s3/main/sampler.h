/*
 * The sampling task: the only task on core 1, and the only owner of the core and of the HAL.
 * It never waits for the connection task. Between the two are three things without locks: the
 * stream (samples and packets), the queue of command lines, and one request.
 */
#pragma once

#include "freertos/FreeRTOS.h"
#include "freertos/task.h"

#include "hal.h"
#include "neu_core.h"
#include "neu_queue.h"

/* 10.08 s, 202 KB. A radio-off time of 10 s (Test G3) fits. */
#define SAMPLE_QUEUE 2520u

extern neu_stream_t sampler_stream; /* the connection task is the reader */
extern neu_lines_t sampler_lines;   /* the connection task is the writer */
extern TaskHandle_t sampler_task;

/* Safe pins, then the hardware. False: the module does not work, see neu_hal_problem. */
bool sampler_start(void);
/* The core begins. Before that the flash gate closes. */
void sampler_go(uint32_t boot_id, const char *reset_reason);

/* A command for the ESP32 part. The core has checked it. Until sampler_request_done() the sampling
 * task takes no other line, so a state OFF or LOCKED stays. */
typedef struct {
    neu_command_t command;
    bool from_usb;
    hal_self_test_t test; /* SELFTEST: the part that only the sampling task can do */
} sampler_request_t;

sampler_request_t *sampler_request(void); /* NULL = none */
void sampler_request_done(void);          /* also closes the flash gate and wipes the password */
