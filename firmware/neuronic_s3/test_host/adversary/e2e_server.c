/*
 * End-to-end TCP server wrapping the real Neuronic A0.8 firmware core and
 * independent board model (sim_board).
 *
 * Binds 127.0.0.1:0 (OS-assigned ephemeral port), prints "PORT <port>" to stdout,
 * runs faster than real time, optionally cuts the TCP connection mid-recording
 * and injects a transient supply fault to exercise automatic restart, and writes
 * a complete ground-truth log of every produced/sent/dropped sample and packet.
 *
 * For the bench steps it also understands three lines that the real firmware does not have:
 *   FAULT <kind> <ms>   a fault of the board model (0 ms = until FAULT 0 0)
 *   POWER               the host supply goes off and on: new boot, the connection breaks
 * and it does WIFI MODE with the real pattern code, as main/connection.c does.
 *
 * Simulation only. Nothing here has run on real hardware.
 */
#ifdef _WIN32
#ifndef WIN32_LEAN_AND_MEAN
#define WIN32_LEAN_AND_MEAN
#endif
#include <winsock2.h>
#include <ws2tcpip.h>
#include <windows.h>
typedef SOCKET sock_t;
#define INVALID_SOCK INVALID_SOCKET
#define close_sock(s) closesocket(s)
#else
#define _GNU_SOURCE /* the clock and TCP names, with -std=c11 */
#include <arpa/inet.h>
#include <errno.h>
#include <fcntl.h>
#include <netinet/in.h>
#include <netinet/tcp.h>
#include <sys/select.h>
#include <sys/socket.h>
#include <time.h>
#include <unistd.h>
typedef int sock_t;
#define INVALID_SOCK (-1)
#define close_sock(s) close(s)
#endif

#include <inttypes.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "neu_core.h"
#include "neu_link.h"
#include "../sim/sim_board.h"

#define MS_TICKS      UINT64_C(80000)
#define SEC_TICKS     UINT64_C(80000000)
#define STREAM_STORE  2048u

static double wall_seconds(void) {
#ifdef _WIN32
    static LARGE_INTEGER freq;
    static bool init = false;
    if (!init) {
        QueryPerformanceFrequency(&freq);
        init = true;
    }
    LARGE_INTEGER now;
    QueryPerformanceCounter(&now);
    return (double)now.QuadPart / (double)freq.QuadPart;
#else
    struct timespec ts;
    clock_gettime(CLOCK_MONOTONIC, &ts);
    return (double)ts.tv_sec + (double)ts.tv_nsec * 1e-9;
#endif
}

static void sleep_ms(unsigned ms) {
#ifdef _WIN32
    Sleep(ms);
#else
    struct timespec ts = {ms / 1000u, (long)(ms % 1000u) * 1000000L};
    nanosleep(&ts, NULL);
#endif
}

static void set_nonblocking(sock_t s) {
#ifdef _WIN32
    u_long mode = 1u;
    (void)ioctlsocket(s, FIONBIO, &mode);
#else
    int fl = fcntl(s, F_GETFL, 0);
    if (fl >= 0) {
        (void)fcntl(s, F_SETFL, fl | O_NONBLOCK);
    }
#endif
}

static bool send_all(sock_t s, const uint8_t *buf, size_t len) {
    size_t sent = 0u;
    double deadline = wall_seconds() + 2.0;
    while (sent < len) {
        int n = send(s, (const char *)(buf + sent), (int)(len - sent), 0);
        if (n > 0) {
            sent += (size_t)n;
        } else if (n == 0) {
            return false;
        } else {
#ifdef _WIN32
            int err = WSAGetLastError();
            if (err == WSAEWOULDBLOCK) {
                if (wall_seconds() > deadline) {
                    return false;
                }
                sleep_ms(1);
                continue;
            }
#else
            if (errno == EWOULDBLOCK || errno == EAGAIN) {
                if (wall_seconds() > deadline) {
                    return false;
                }
                sleep_ms(1);
                continue;
            }
#endif
            return false;
        }
    }
    return true;
}

static int32_t ramp_base(unsigned chip, unsigned ch) {
    int32_t mag = 4000 * (int32_t)(chip * 6u + ch + 1u);
    return (ch & 1u) ? -mag : mag;
}

static int32_t ramp_step(unsigned chip, unsigned ch) {
    return (int32_t)((chip + 1u) * (ch + 1u) * 7u);
}

typedef struct {
    FILE *truth_fp;
    bool cur_sent;
    uint32_t epoch0_sent_samples;
    bool epoch0_seen;
    uint32_t epoch0_session;
} log_ctx_t;

static void log_packet_cb(void *user, uint8_t type, const neu_common_t *common,
                          const uint8_t *body, size_t length) {
    static neu_sample_t samples[30];
    log_ctx_t *lc = (log_ctx_t *)user;

    if (lc->truth_fp && !lc->cur_sent) {
        fprintf(lc->truth_fp, "PKT_DROP %u %u %u %u\n",
                common->packet_seq, (unsigned)type, common->session, (unsigned)common->epoch);
    }

    if (type == NEU_PKT_BEGIN && common->epoch == 0u && !lc->epoch0_seen) {
        lc->epoch0_seen = true;
        lc->epoch0_session = common->session;
        lc->epoch0_sent_samples = 0u;
    }

    if (type == NEU_PKT_DATA) {
        int n = neu_data_decode(common, body, length, samples, 30);
        if (n > 0) {
            unsigned nb = (samples[0].boards == 3u) ? 2u : 1u;
            for (int i = 0; i < n; ++i) {
                const neu_sample_t *s = &samples[i];
                if (lc->cur_sent && common->epoch == 0u && common->session == lc->epoch0_session) {
                    lc->epoch0_sent_samples++;
                }
                if (lc->truth_fp) {
                    uint32_t st0 = ((uint32_t)s->raw[0][0] << 16) | ((uint32_t)s->raw[0][1] << 8) | s->raw[0][2];
                    uint32_t st1 = nb == 2u
                        ? (((uint32_t)s->raw[1][0] << 16) | ((uint32_t)s->raw[1][1] << 8) | s->raw[1][2])
                        : 0u;
                    fprintf(lc->truth_fp, "SAMPLE %u %u %u %" PRIu64 " %" PRIu64 " %06X %06X %u",
                            common->session, (unsigned)common->epoch, s->index,
                            s->edge[0], nb == 2u ? s->edge[1] : UINT64_C(0),
                            st0, st1, lc->cur_sent ? 1u : 0u);
                    for (unsigned b = 0u; b < nb; ++b) {
                        for (unsigned ch = 0u; ch < 6u; ++ch) {
                            fprintf(lc->truth_fp, " %d", (int)neu_code24(&s->raw[b][3u + 3u * ch]));
                        }
                    }
                    fprintf(lc->truth_fp, "\n");
                }
            }
        }
    } else if (type == NEU_PKT_END) {
        neu_end_t end;
        if (neu_end_decode(body, length, &end) && lc->truth_fp) {
            fprintf(lc->truth_fp, "END %u %u %u %u %u %u %u %u\n",
                    common->session, (unsigned)common->epoch, (unsigned)end.cause,
                    (unsigned)end.flags, end.read, end.good, end.discarded, end.lost);
            fflush(lc->truth_fp);
        }
    }
}

static sim_board_t board;
static neu_hal_t hal;
static neu_stream_t stream;
static neu_core_t core;
static neu_sample_t store[STREAM_STORE];
static neu_line_t line_buf;
static neu_decoder_t log_dec;
static neu_pattern_t pattern;
static bool pattern_news;

typedef enum { SIGNAL_RAMP, SIGNAL_QUIET, SIGNAL_HUM } signal_t;

/* QUIET: 0.5 uV rms at 10 Hz on each channel, with a different phase, and a small offset. HUM: also 50 Hz on
 * channel 1, 18 dB smaller when BIAS runs with 6 pairs. RAMP: exact numbers for the comparison of every sample. */
static void set_signals(unsigned boards, signal_t kind, uint8_t bias)
{
    for (unsigned b = 0u; b < boards; ++b) {
        for (unsigned ch = 0u; ch < 6u; ++ch) {
            sim_signal_cfg_t sig;
            memset(&sig, 0, sizeof(sig));
            if (kind == SIGNAL_RAMP) {
                sig.mode = SIM_SIG_RAMP_CODE;
                sig.base_code = ramp_base(b, ch);
                sig.step_code = ramp_step(b, ch);
            } else {
                const bool hum = kind == SIGNAL_HUM && b == 0u && ch == 0u;
                sig.mode = SIM_SIG_DC_SINE;
                sig.dc_v = 1e-5 * (ch + 1u);
                sig.amp_v = hum ? (bias == 6u ? 300e-6 / 7.94 : 300e-6) : 0.707e-6;
                sig.freq_hz = hum ? 50.0 : 10.3;
                sig.phase_rad = 0.4 + ch + 6.0 * b;
            }
            (void)sim_board_set_signal(&board, (uint8_t)b, (uint8_t)ch, &sig);
        }
    }
}

static bool boot(unsigned boards, uint32_t boot_id, const neu_build_t *build)
{
    sim_config_t cfg;
    sim_config_default(&cfg);
    cfg.has_expansion = (boards == 2u);
    sim_board_init(&board, &cfg);
    sim_board_hal(&board, &hal);
    pattern = (neu_pattern_t){0};
    pattern_news = false;
    return neu_stream_init(&stream, store, STREAM_STORE, boot_id) && neu_core_init(&core, &hal, &stream, build);
}

static void end_pattern(void)
{
    if (pattern.active) {
        neu_pattern_end(&pattern, board.now_ticks);
        pattern_news = true;
    }
}

/* True if the line was one of the two that only this server has. */
static bool test_line(const char *text, size_t length, bool *power)
{
    char copy[64];
    unsigned kind, ms;
    if (length >= sizeof(copy)) {
        return false;
    }
    memcpy(copy, text, length);
    copy[length] = '\0';
    if (strncmp(copy, "POWER", 5) == 0) {
        *power = true;
        return true;
    }
    if (sscanf(copy, "FAULT %u %u", &kind, &ms) != 2) {
        return false;
    }
    if (kind == 0u) {
        sim_board_clear_faults(&board);
    } else {
        sim_fault_t f;
        memset(&f, 0, sizeof(f));
        f.kind = (sim_fault_kind_t)kind;
        f.at_ticks = board.now_ticks + UINT64_C(1000);
        f.duration_ticks = ms * MS_TICKS;
        f.chip_mask = 1u;
        f.param_u32 = 1u;
        (void)sim_board_schedule_fault(&board, &f);
    }
    return true;
}

int main(int argc, char **argv) {
    unsigned boards = 2u;
    double speed = 20.0;
    uint32_t cut_after = 0u;
    uint32_t fault_after = 0u;
    const char *truth_path = NULL;
    const char *fw_ver = "0.1-simulator";
    double max_wall_s = 120.0;
    signal_t signal_kind = SIGNAL_RAMP;

    for (int i = 1; i < argc; ++i) {
        if (strcmp(argv[i], "--boards") == 0 && i + 1 < argc) {
            boards = (unsigned)atoi(argv[++i]);
        } else if (strcmp(argv[i], "--speed") == 0 && i + 1 < argc) {
            speed = atof(argv[++i]);
        } else if (strcmp(argv[i], "--cut-after-samples") == 0 && i + 1 < argc) {
            cut_after = (uint32_t)strtoul(argv[++i], NULL, 0);
        } else if (strcmp(argv[i], "--fault-after-samples") == 0 && i + 1 < argc) {
            fault_after = (uint32_t)strtoul(argv[++i], NULL, 0);
        } else if (strcmp(argv[i], "--truth") == 0 && i + 1 < argc) {
            truth_path = argv[++i];
        } else if (strcmp(argv[i], "--firmware-version") == 0 && i + 1 < argc) {
            fw_ver = argv[++i];
        } else if (strcmp(argv[i], "--signal") == 0 && i + 1 < argc) {
            ++i;
            signal_kind = strcmp(argv[i], "quiet") == 0 ? SIGNAL_QUIET : strcmp(argv[i], "hum") == 0 ? SIGNAL_HUM : SIGNAL_RAMP;
        } else if (strcmp(argv[i], "--max-wall-s") == 0 && i + 1 < argc) {
            max_wall_s = atof(argv[++i]);
        } else {
            fprintf(stderr, "Unknown arg: %s\n", argv[i]);
            return 2;
        }
    }
    if (speed < 1.0) speed = 1.0;

#ifdef _WIN32
    WSADATA wsa;
    if (WSAStartup(MAKEWORD(2, 2), &wsa) != 0) {
        fprintf(stderr, "WSAStartup failed\n");
        return 1;
    }
#endif

    sock_t listen_sock = socket(AF_INET, SOCK_STREAM, IPPROTO_TCP);
    if (listen_sock == INVALID_SOCK) {
        fprintf(stderr, "socket() failed\n");
        return 1;
    }
    int opt = 1;
    (void)setsockopt(listen_sock, SOL_SOCKET, SO_REUSEADDR, (const char *)&opt, sizeof(opt));

    struct sockaddr_in addr;
    memset(&addr, 0, sizeof(addr));
    addr.sin_family = AF_INET;
    addr.sin_addr.s_addr = htonl(INADDR_LOOPBACK);
    addr.sin_port = 0; /* OS-assigned ephemeral port */
    if (bind(listen_sock, (struct sockaddr *)&addr, sizeof(addr)) != 0 ||
        listen(listen_sock, 4) != 0) {
        fprintf(stderr, "bind/listen failed\n");
        close_sock(listen_sock);
        return 1;
    }
    socklen_t alen = (socklen_t)sizeof(addr);
    if (getsockname(listen_sock, (struct sockaddr *)&addr, &alen) != 0) {
        fprintf(stderr, "getsockname failed\n");
        close_sock(listen_sock);
        return 1;
    }
    set_nonblocking(listen_sock);

    neu_build_t build = {fw_ver, "e2etest", "power on", false, false};
    uint32_t boot_id = 0xA080E2E1u;
    if (!boot(boards, boot_id, &build)) {
        fprintf(stderr, "core init failed\n");
        close_sock(listen_sock);
        return 1;
    }
    set_signals(boards, signal_kind, core.bias);
    uint8_t bias_seen = core.bias;
    neu_line_init(&line_buf);
    neu_decoder_init(&log_dec);

    log_ctx_t lctx;
    memset(&lctx, 0, sizeof(lctx));
    if (truth_path) {
        lctx.truth_fp = fopen(truth_path, "w");
        if (!lctx.truth_fp) {
            fprintf(stderr, "cannot open truth file %s\n", truth_path);
            close_sock(listen_sock);
            return 1;
        }
        fprintf(lctx.truth_fp, "BOOT %08X %u\n", 0xA080E2E1u, boards);
        fflush(lctx.truth_fp);
    }

    printf("PORT %u\n", (unsigned)ntohs(addr.sin_port));
    fflush(stdout);

    sock_t client = INVALID_SOCK;
    bool cut_done = false;
    bool reconnected_after_cut = (cut_after == 0u);
    bool fault_done = false;
    double wall_start = wall_seconds();
    double pace_wall = wall_start;
    uint64_t pace_ticks = board.now_ticks;
    uint32_t ever_connected = 0u;
    double disconnected_since = 0.0;
    double last_speed = 0.0;
    uint64_t next_filler = 0u;

    static uint8_t pkt[NEU_PACKET_MAX];
    static uint8_t rxbuf[512];

    while (wall_seconds() - wall_start < max_wall_s) {
        const bool radio_off = pattern.active && pattern.mode == NEU_WIFI_OFF;
        bool power = false;

        /* Accept new client if none connected and the radio is on */
        if (client == INVALID_SOCK && !radio_off) {
            sock_t c = accept(listen_sock, NULL, NULL);
            if (c != INVALID_SOCK) {
                set_nonblocking(c);
                int nd = 1;
                (void)setsockopt(c, IPPROTO_TCP, TCP_NODELAY, (const char *)&nd, sizeof(nd));
                client = c;
                ever_connected++;
                neu_line_init(&line_buf);
                if (cut_done && !reconnected_after_cut) {
                    reconnected_after_cut = true;
                    pace_wall = wall_seconds();
                    pace_ticks = board.now_ticks;
                }
            }
        }

        /* Read incoming command lines from client */
        if (client != INVALID_SOCK) {
            int r = recv(client, (char *)rxbuf, (int)sizeof(rxbuf), 0);
            if (r > 0) {
                for (int i = 0; i < r; ++i) {
                    if (neu_line_feed(&line_buf, rxbuf[i])) {
                        neu_command_t app;
                        if (test_line(line_buf.text, line_buf.length, &power)) {
                            continue;
                        }
                        if (neu_core_line(&core, line_buf.text, line_buf.length, false, &app)) {
                            const char *ok = "OK APP";
                            if (app.kind == NEU_CMD_WIFI_STATUS) {
                                /* Like connection.c, emit APP before the named reply. There is no
                                 * ESP heap or task stack here. Leave those counters unavailable. */
                                static const char status[] =
                                    "{\"wifi\":{\"mode\":\"normal\"},\"health\":{\"flash_writes_refused\":0}}";
                                size_t bytes = neu_stream_app_packet(&stream, NEU_PKT_APP, status,
                                                                    sizeof(status) - 1u, pkt, sizeof(pkt));
                                if (bytes > 0u && !send_all(client, pkt, bytes)) {
                                    neu_stream_not_sent(&stream, pkt, bytes);
                                }
                                ok = "OK WIFI STATUS";
                            } else if (app.kind == NEU_CMD_WIFI_MODE) {
                                ok = "OK WIFI MODE";
                                end_pattern();
                                neu_pattern_begin(&pattern, app.wifi, app.number, board.now_ticks);
                                pattern_news = true;
                            }
                            size_t n = neu_stream_app_packet(&stream, NEU_PKT_REPLY, ok, strlen(ok), pkt, sizeof(pkt));
                            if (n > 0u) {
                                bool sent = send_all(client, pkt, n);
                                if (!sent) {
                                    neu_stream_not_sent(&stream, pkt, n);
                                }
                            }
                        }
                    }
                }
            } else if (r == 0) {
                close_sock(client);
                client = INVALID_SOCK;
                disconnected_since = wall_seconds();
                /* If client disconnected cleanly while OFF (after SLEEP), exit! */
                if (ever_connected > 0u && core.state == NEU_STATE_OFF && cut_done == (cut_after > 0u)) {
                    break;
                }
            } else {
#ifdef _WIN32
                int err = WSAGetLastError();
                if (err != WSAEWOULDBLOCK) {
                    close_sock(client);
                    client = INVALID_SOCK;
                    disconnected_since = wall_seconds();
                }
#else
                if (errno != EWOULDBLOCK && errno != EAGAIN) {
                    close_sock(client);
                    client = INVALID_SOCK;
                    disconnected_since = wall_seconds();
                }
#endif
            }
        }

        if (power) {
            end_pattern();
            if (!boot(boards, ++boot_id, &build)) {
                return 1;
            }
            set_signals(boards, signal_kind, core.bias);
        }
        if (client != INVALID_SOCK && (power || (pattern.active && pattern.mode == NEU_WIFI_OFF))) {
            sleep_ms(20); /* the answer to WIFI MODE arrives first */
            close_sock(client);
            client = INVALID_SOCK;
            disconnected_since = wall_seconds();
        }
        if (neu_pattern_over(&pattern, board.now_ticks) ||
            (client == INVALID_SOCK && pattern.active && pattern.mode != NEU_WIFI_OFF)) {
            end_pattern(); /* no client, no traffic */
            disconnected_since = wall_seconds();
        }
        if (core.bias != bias_seen) {
            bias_seen = core.bias;
            set_signals(boards, signal_kind, bias_seen);
        }
        if (pattern_news && client != INVALID_SOCK) {
            char text[160];
            size_t size = neu_pattern_json(&pattern, text, sizeof(text));
            size = neu_stream_app_packet(&stream, NEU_PKT_APP, text, size, pkt, sizeof(pkt));
            pattern_news = !send_all(client, pkt, size);
        }

        /* Step firmware core */
        if (ever_connected > 0u) {
            uint64_t before = board.now_ticks;
            neu_core_step(&core);
            if (board.now_ticks == before) {
                sim_board_advance_to(&board, before + UINT64_C(1000) * UINT64_C(80));
            }
        }

        /* Trigger fault after reconnect & sample threshold */
        if (fault_after > 0u && !fault_done && reconnected_after_cut &&
            lctx.epoch0_sent_samples >= fault_after && core.state == NEU_STATE_RUNNING) {
            sim_fault_t f;
            memset(&f, 0, sizeof(f));
            f.kind = SIM_FAULT_SUPPLY_FAIL_BASE;
            f.at_ticks = board.now_ticks + UINT64_C(500) * UINT64_C(80);
            f.duration_ticks = UINT64_C(80) * MS_TICKS;
            (void)sim_board_schedule_fault(&board, &f);
            fault_done = true;
            if (lctx.truth_fp) {
                fprintf(lctx.truth_fp, "INJECT_FAULT %" PRIu64 "\n", f.at_ticks);
                fflush(lctx.truth_fp);
            }
        }

        /* Drain packets from neu_stream and send or drop */
        size_t n;
        const neu_send_t turn = neu_pattern_turn(&pattern, board.now_ticks);
        if (turn == NEU_SEND_FILL && client != INVALID_SOCK && board.now_ticks >= next_filler) {
            static const char filler[] = "{\"filler\":\"xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx\"}";
            next_filler = board.now_ticks + 20u * MS_TICKS; /* the module sends far more, too much for this speed */
            n = neu_stream_app_packet(&stream, NEU_PKT_APP, filler, strlen(filler), pkt, sizeof(pkt));
            (void)send_all(client, pkt, n);
        }
        /* As in connection.c everything stays in the queue while nobody is connected, with the radio off, and in the
         * pauses of a pattern. Only the test that cuts the connection wants losses. */
        const bool wait = (client == INVALID_SOCK && cut_after == 0u) || turn == NEU_SEND_NOTHING;
        while (!wait &&
               (n = neu_stream_read(&stream, pkt, sizeof(pkt), 10u)) != 0u) { /* 10 as in connection.c */
            bool sent = false;
            if (client != INVALID_SOCK) {
                sent = send_all(client, pkt, n);
                if (!sent) {
                    close_sock(client);
                    client = INVALID_SOCK;
                    disconnected_since = wall_seconds();
                }
            }
            if (!sent) {
                neu_stream_not_sent(&stream, pkt, n);
            }
            lctx.cur_sent = sent;
            neu_decoder_feed(&log_dec, pkt, n, log_packet_cb, &lctx);

            /* Trigger simulated TCP cut right after sending sample cut_after */
            if (cut_after > 0u && !cut_done && client != INVALID_SOCK &&
                lctx.epoch0_sent_samples >= cut_after) {
                cut_done = true;
                if (lctx.truth_fp) {
                    fprintf(lctx.truth_fp, "CUT_TCP %u\n", lctx.epoch0_sent_samples);
                    fflush(lctx.truth_fp);
                }
#ifdef _WIN32
                shutdown(client, SD_BOTH);
#else
                shutdown(client, SHUT_RDWR);
#endif
                close_sock(client);
                client = INVALID_SOCK;
                disconnected_since = wall_seconds();
                pace_wall = wall_seconds();
                pace_ticks = board.now_ticks;
                break;
            }
        }

        /* Pace simulated time vs wall time:
         * - While disconnected during a cut, run at 1.0x so reconnect happens with a realistic gap
         * - While connected, run at --speed (e.g., 20x) */
        if (ever_connected > 0u) {
            double active_speed = (client == INVALID_SOCK && !pattern.active) ? 1.0 : speed;
            if (active_speed != last_speed) {
                last_speed = active_speed;
                pace_wall = wall_seconds();
                pace_ticks = board.now_ticks;
            }
            double sim_dt = (double)(board.now_ticks - pace_ticks) / (double)SEC_TICKS;
            double wall_dt = wall_seconds() - pace_wall;
            double target_wall = sim_dt / active_speed;
            if (target_wall > wall_dt + 0.002) {
                unsigned ms = (unsigned)((target_wall - wall_dt) * 1000.0);
                if (ms > 10u) ms = 10u;
                sleep_ms(ms);
            }
            /* If client stayed disconnected for > 8 s after finishing, exit cleanly */
            if (client == INVALID_SOCK && !pattern.active && (wall_seconds() - disconnected_since) > 8.0 &&
                core.state == NEU_STATE_OFF) {
                break;
            }
        } else {
            sleep_ms(5);
        }
    }

    if (lctx.truth_fp) {
        fprintf(lctx.truth_fp, "VIOLATIONS %zu\n", sim_board_violation_total(&board));
        fclose(lctx.truth_fp);
    }
    if (client != INVALID_SOCK) close_sock(client);
    close_sock(listen_sock);
#ifdef _WIN32
    WSACleanup();
#endif
    return 0;
}
