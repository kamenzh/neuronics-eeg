#pragma once
#include <stdio.h>

extern unsigned checks, failures;

/* Both print the first 40 failures and go on. */
#define CHECK(x) do { ++checks; if (!(x)) { ++failures; \
    if (failures <= 40u) printf("FAILED %s:%d  %s\n", __FILE__, __LINE__, #x); } } while (0)
#define EQUAL(a, b) do { const long long a_ = (long long)(a), b_ = (long long)(b); ++checks; if (a_ != b_) { ++failures; \
    if (failures <= 40u) printf("FAILED %s:%d  %s = %lld, expected %s = %lld\n", __FILE__, __LINE__, #a, a_, #b, b_); } } while (0)

/* test_small.c */
void test_regs(void);
void test_protocol(void);
void test_command(void);
void test_stream(void);
/* test_core.c */
void test_start(void);
void test_identity(void);
void test_no_board(void);
void test_one_board(void);
void test_recording(void);
void test_disturbances(void);
void test_slow_task(void);
void test_run_ok_everywhere(void);
void test_restarts(void);
void test_bias(void);
void test_bench(void);
void test_sim(void);
void test_commands(void);
void test_limits(void);
/* test_app.c */
void test_edges(void);
void test_time(void);
void test_lines(void);
void test_client(void);
void test_pattern(void);
void test_net(void);
void test_texts(void);
