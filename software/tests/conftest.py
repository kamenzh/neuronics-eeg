"""--part 2/6 runs the second of six parts. run_tests.py uses it to run all parts at the same time."""

# About how many seconds the slow tests take, so that the parts take equally long. Every other test: 0.2 s.
# A wrong number or name only makes the sharing worse. No test is lost.
SECONDS = {
    "test_a_million_samples": 33,
    "test_a_good_board_passes[E4-stack]": 22,
    "test_noise_steps_that_need_g1[stack]": 24,
    "test_a_good_board_passes[E7-stack]": 11,
    "test_a_good_board_passes[C4-base]": 11,
    "test_a_repeated_frame_is_not_a_pass[E7-stack]": 11,
    "test_a_repeated_frame_is_not_a_pass[C4-base]": 11,
    "test_noise_steps_that_need_g1[base]": 16,
    "test_missing_samples_with_wifi_sending_fail": 11,
    "test_a_lost_connection_is_no_fault_of_the_board": 11,
    "test_e4_begins_only_with_the_right_voltage": 10,
    "test_missing_samples_are_never_silent[C4-base-INVALID]": 6,
    "test_whoever_joins_the_wifi_late_loses_nothing": 4,
    "test_faults_of_the_line_never_change_a_value[crc]": 6,
    "test_faults_of_the_line_never_change_a_value[drop]": 6,
    "test_a_dead_peer_never_blocks": 5,
    "test_silence_ends_with_a_message": 5,
    "test_queue_too_short_for_g3": 5,
}


def pytest_addoption(parser):
    parser.addoption("--part", help="for example 2/6")


def pytest_collection_modifyitems(config, items):
    if not (part := config.getoption("--part")):
        return
    number, count = map(int, part.split("/"))
    parts, seconds = [[] for _ in range(count)], [0.0] * count
    for item in sorted(items, key=lambda item: -SECONDS.get(item.name, 0.2)):
        emptiest = seconds.index(min(seconds))
        parts[emptiest].append(item)
        seconds[emptiest] += SECONDS.get(item.name, 0.2)
    items[:] = parts[number - 1]
