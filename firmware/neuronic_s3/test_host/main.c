/* Runs the tests named on the command line, or all of them. */
#include "check.h"

#include <string.h>
#include <time.h>

unsigned checks, failures;

int main(int argc, char **argv)
{
    static const struct { const char *name; void (*run)(void); } tests[] = {
        {"regs", test_regs}, {"protocol", test_protocol}, {"command", test_command}, {"stream", test_stream},
        {"start", test_start}, {"identity", test_identity}, {"no_board", test_no_board},
        {"one_board", test_one_board},
        {"recording", test_recording}, {"disturbances", test_disturbances}, {"slow_task", test_slow_task},
        {"run_ok_everywhere", test_run_ok_everywhere}, {"restarts", test_restarts}, {"bias", test_bias},
        {"bench", test_bench}, {"sim", test_sim}, {"commands", test_commands}, {"limits", test_limits},
        {"edges", test_edges}, {"time", test_time}, {"lines", test_lines}, {"client", test_client},
        {"pattern", test_pattern}, {"net", test_net}, {"texts", test_texts},
    };
    const unsigned count = sizeof(tests) / sizeof(tests[0]);
    int found = 0;
    for (unsigned i = 0; i < count; ++i) {
        int wanted = argc < 2;
        for (int k = 1; k < argc; ++k) {
            wanted = wanted || strcmp(argv[k], tests[i].name) == 0;
        }
        if (!wanted) {
            continue;
        }
        ++found;
        const unsigned checks_before = checks, failures_before = failures;
        const clock_t begin = clock();
        tests[i].run();
        printf("%-6s %-18s %8u checks  %5.1f s  %s\n", failures == failures_before ? "ok" : "FAILED", tests[i].name,
               checks - checks_before, (double)(clock() - begin) / CLOCKS_PER_SEC, argv[0]);
        fflush(stdout);
    }
    if (argc >= 2 && found != argc - 1) {
        printf("FAILED: unknown test name\n");
        return 1;
    }
    return failures != 0u;
}
