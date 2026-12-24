/*
 * Everything between the queues and the computer. One task, one loop, no call that waits longer
 * than some milliseconds. Not run on hardware yet.
 *
 * One client: the first computer that connects over TCP, or sends a line over USB, has the device
 * until it is gone. Another one gets "ERR ? BUSY". While nobody is connected, nothing is taken out
 * of the queues: the oldest samples stay, and the first client gets them.
 */
#include "connection.h"

#include <errno.h>
#include <fcntl.h>
#include <stdio.h>
#include <string.h>

#include "esp_heap_caps.h"
#include "esp_system.h"
#include "esp_task_wdt.h"
#include "esp_timer.h"
#include "lwip/sockets.h"

#include "emergency.h"
#include "neu_link.h"
#include "neu_net.h"
#include "sampler.h"
#include "self_test.h"
#include "store.h"
#include "usb.h"
#include "wifi.h"

#define STACK 7168
#define PRIORITY 5
#define PACKETS_PER_TURN 24u /* then the other tasks of core 0 get a turn */
#define FILL_PER_TURN 2u     /* one turn per ms at most: enough to keep the radio busy */
/* Before the radio goes off. Meanwhile the samples already fill their queue, so this must be short. */
#define DRAIN_LIMIT_MS 1500u /* until the network code has taken the reply */
#define CLOSE_LIMIT_MS 250u  /* then until the computer closes its side, too. Most do that at once */
#define TEXTS 4u

/* ---- State, all owned by the connection task ---- */

typedef struct {
    neu_line_t line;
    uint8_t bytes[256]; /* received, not looked at yet */
    size_t length, at;
} input_t;

static neu_client_t s_client;
static input_t s_usb, s_tcp;
static int s_listen = -1, s_socket = -1, s_refused = -1;
static uint32_t s_refused_until;

static uint8_t s_packet[NEU_PACKET_MAX]; /* the packet on its way */
static size_t s_packet_length, s_packet_sent;
static bool s_packet_secret;

/* Packets of this task: replies, APP, LOG. */
static struct {
    uint8_t type;
    bool secret; /* only over USB, never over TCP */
    size_t length;
    char text[NEU_BODY_MAX + 1u];
} s_texts[TEXTS];
static uint32_t s_text_in, s_text_out;

static neu_pattern_t s_pattern;
static bool s_pattern_news;     /* the pattern began or ended and nobody was told yet */
static enum { RADIO_NORMAL, RADIO_DRAINING, RADIO_OFF } s_radio;
static uint32_t s_drain_until, s_off_seconds;
static bool s_closing;
static uint64_t s_last_sent;    /* time of the last byte that went to the client */
static uint32_t s_run_ok_seen;
static bool s_reboot;

static uint32_t now_ms(void) { return (uint32_t)(esp_timer_get_time() / 1000); }

/* ---- Texts ---- */

static bool room(void) { return s_text_in - s_text_out < TEXTS; }

static void say(uint8_t type, const char *text, bool secret)
{
    if (!room()) {
        return; /* callers check room() before anything that matters */
    }
    const uint32_t i = s_text_in++ % TEXTS;
    s_texts[i].type = type;
    s_texts[i].secret = secret;
    s_texts[i].length = strnlen(text, NEU_BODY_MAX);
    memcpy(s_texts[i].text, text, s_texts[i].length);
}

static const char *const pattern_names[] = {"off", "idle", "continuous", "burst"};

static void say_status(void)
{
    char text[NEU_BODY_MAX + 1u], wifi[480];
    const bool usb = s_client.owner == NEU_LINK_USB;
    if (wifi_status(s_pattern.active ? pattern_names[s_pattern.mode] : "normal", usb, wifi, sizeof(wifi)) == 0u) {
        strcpy(wifi, "{}");
    }
    const hal_report_t r = neu_hal_report();
    (void)snprintf(text, sizeof(text),
                   "{\"wifi\":%s,\"health\":{\"heap\":%u,\"heap_lowest\":%u,\"heap_block\":%u,"
                   "\"stack_sampling\":%u,\"stack_connection\":%u,\"edge_late_ticks\":%lu,"
                   "\"run_ok_off_ns\":%lu,\"run_ok_off_longest_ns\":%lu,\"flash_writes_refused\":%lu,\"switched_off_by\":\"%s\"}}",
                   wifi, (unsigned)heap_caps_get_free_size(MALLOC_CAP_INTERNAL | MALLOC_CAP_8BIT),
                   (unsigned)heap_caps_get_minimum_free_size(MALLOC_CAP_INTERNAL | MALLOC_CAP_8BIT),
                   (unsigned)heap_caps_get_largest_free_block(MALLOC_CAP_INTERNAL | MALLOC_CAP_8BIT),
                   (unsigned)uxTaskGetStackHighWaterMark(sampler_task), (unsigned)uxTaskGetStackHighWaterMark(NULL),
                   (unsigned long)r.edge_late_ticks, (unsigned long)r.run_ok_off_ns,
                   (unsigned long)r.run_ok_late_ns, (unsigned long)store_refused(), emergency_last());
    say(NEU_PKT_APP, text, usb); /* with the name of the network it must not go to TCP */
}

/* ---- The packet on its way ---- */

static void forget_packet(void)
{
    if (s_packet_secret) {
        neu_wipe(s_packet, sizeof(s_packet));
    }
    s_packet_length = s_packet_sent = 0;
    s_packet_secret = false;
}

static size_t busy_packet(uint8_t *out, size_t size)
{
    static const char text[] = "ERR ? BUSY";
    const neu_common_t common = {.boot_id = sampler_stream.boot_id};
    return neu_packet_build(NEU_PKT_REPLY, &common, (const uint8_t *)text, sizeof(text) - 1u, out, size);
}

/* ---- Connections ---- */

static void make_unblocking(int fd) { (void)fcntl(fd, F_SETFL, fcntl(fd, F_GETFL, 0) | O_NONBLOCK); }

static void set_option(int fd, int level, int name, int value)
{
    (void)setsockopt(fd, level, name, &value, sizeof(value));
}

static void listen_start(void)
{
    const struct sockaddr_in address = {.sin_family = AF_INET, .sin_port = htons(WIFI_TCP_PORT),
                                        .sin_addr.s_addr = htonl(INADDR_ANY)};
    s_listen = socket(AF_INET, SOCK_STREAM, IPPROTO_TCP);
    if (s_listen < 0) {
        return;
    }
    set_option(s_listen, SOL_SOCKET, SO_REUSEADDR, 1);
    make_unblocking(s_listen);
    if (bind(s_listen, (const struct sockaddr *)&address, sizeof(address)) != 0 || listen(s_listen, 2) != 0) {
        close(s_listen);
        s_listen = -1;
    }
}

/* A new client gets the report of the last pattern again. Its end may have been lost with the
 * connection before, and Test G3 is worth nothing without it. */
static bool claim(neu_link_t link, uint32_t now)
{
    const bool is_new = s_client.owner == NEU_LINK_NONE;
    if (!neu_client_claim(&s_client, link, now)) {
        return false;
    }
    s_pattern_news = s_pattern_news || (is_new && s_pattern.from != 0u);
    return true;
}

/* The client is gone. */
static void client_gone(neu_link_t link)
{
    if (link == NEU_LINK_TCP && s_socket >= 0) {
        close(s_socket);
        s_socket = -1;
    }
    s_client.owner = NEU_LINK_NONE;
    if (s_packet_sent != 0u) { /* its first part is lost with the connection */
        neu_stream_not_sent(&sampler_stream, s_packet, s_packet_length);
        forget_packet();
    } else if (s_packet_secret) {
        forget_packet(); /* the next client may be on TCP */
    } /* else: the next client gets it */
    for (; s_text_out != s_text_in; ++s_text_out) { /* replies to somebody who is gone */
        neu_wipe(s_texts[s_text_out % TEXTS].text, sizeof(s_texts[0].text));
    }
    if (s_pattern.active && s_pattern.mode != NEU_WIFI_OFF) {
        neu_pattern_end(&s_pattern, s_last_sent); /* no client, no traffic */
        s_pattern_news = true;
    }
}

static void accept_client(uint32_t now)
{
    if (s_refused >= 0) {
        uint8_t waste[64];
        const int n = recv(s_refused, waste, sizeof(waste), MSG_DONTWAIT);
        if (n == 0 || (n < 0 && errno != EWOULDBLOCK) || (int32_t)(now - s_refused_until) >= 0) {
            close(s_refused);
            s_refused = -1;
        }
    }
    const int fd = s_listen >= 0 && s_radio == RADIO_NORMAL ? accept(s_listen, NULL, NULL) : -1;
    if (fd < 0) {
        return;
    }
    make_unblocking(fd);
    if (s_client.owner == NEU_LINK_NONE && claim(NEU_LINK_TCP, now)) {
        set_option(fd, IPPROTO_TCP, TCP_NODELAY, 1);
        set_option(fd, SOL_SOCKET, SO_KEEPALIVE, 1);
        set_option(fd, IPPROTO_TCP, TCP_KEEPIDLE, NEU_TCP_KEEP_IDLE_S);
        set_option(fd, IPPROTO_TCP, TCP_KEEPINTVL, NEU_TCP_KEEP_INTERVAL_S);
        set_option(fd, IPPROTO_TCP, TCP_KEEPCNT, NEU_TCP_KEEP_COUNT);
        s_socket = fd;
        memset(&s_tcp, 0, sizeof(s_tcp));
        return;
    }
    uint8_t packet[64];
    (void)send(fd, packet, busy_packet(packet, sizeof(packet)), MSG_DONTWAIT);
    if (s_refused >= 0) {
        close(fd);
        return;
    }
    /* Closing at once would throw the answer away if the other side has already sent something. */
    (void)shutdown(fd, SHUT_WR);
    s_refused = fd;
    s_refused_until = now + 500u;
}

/* Lines from one connection to the queue. Stops reading while the queue is full. */
static void take_input(input_t *in, neu_link_t link, uint32_t now)
{
    while (!neu_lines_full(&sampler_lines)) {
        if (in->at == in->length) {
            in->at = in->length = 0;
            if (link == NEU_LINK_USB) {
                in->length = neu_usb_read(in->bytes, sizeof(in->bytes));
            } else if (s_socket >= 0) {
                const int n = recv(s_socket, in->bytes, sizeof(in->bytes), MSG_DONTWAIT);
                if (n == 0 || (n < 0 && errno != EWOULDBLOCK)) {
                    client_gone(NEU_LINK_TCP);
                }
                in->length = n > 0 ? (size_t)n : 0u;
            }
            if (in->length == 0u) {
                return;
            }
        }
        const uint8_t byte = in->bytes[in->at];
        in->bytes[in->at++] = 0; /* it may belong to a password */
        if (!neu_line_feed(&in->line, byte)) {
            continue;
        }
        size_t length = in->line.length;
        while (length != 0u && (in->line.text[length - 1u] == '\r' || in->line.text[length - 1u] == ' ')) {
            --length;
        }
        if (length != 0u) { /* an empty line is no request to take over */
            if (claim(link, now)) {
                (void)neu_lines_put(&sampler_lines, in->line.text, length, link == NEU_LINK_USB);
            } else {
                uint8_t packet[64];
                (void)neu_usb_write(packet, busy_packet(packet, sizeof(packet)));
            }
        }
        neu_wipe(&in->line, sizeof(in->line));
    }
}

/* ---- Sending ---- */

/* Fills s_packet. False: nothing to send now. */
static bool next_packet(neu_send_t turn, uint32_t *fill)
{
    s_packet_sent = 0;
    s_packet_length = 0;
    if (s_text_out != s_text_in) {
        const uint32_t i = s_text_out++ % TEXTS;
        s_packet_secret = s_texts[i].secret;
        if (!s_packet_secret || s_client.owner == NEU_LINK_USB) {
            s_packet_length = neu_stream_app_packet(&sampler_stream, s_texts[i].type, s_texts[i].text,
                                                    s_texts[i].length, s_packet, sizeof(s_packet));
        }
        if (s_texts[i].secret) {
            neu_wipe(s_texts[i].text, sizeof(s_texts[i].text));
        }
        return s_packet_length != 0u;
    }
    /* Before the radio goes off the samples must stay in their queue (SPEC C4b). */
    if (turn == NEU_SEND_NOTHING || s_radio == RADIO_DRAINING || s_reboot) {
        return false;
    }
    s_packet_length = neu_stream_read(&sampler_stream, s_packet, sizeof(s_packet), 10);
    if (s_packet_length == 0u && turn == NEU_SEND_FILL && *fill != 0u) {
        static char filler[1000];
        if (filler[0] == '\0') {
            memset(filler, 'x', sizeof(filler));
            memcpy(filler, "{\"filler\":\"", 11);
            memcpy(filler + sizeof(filler) - 2u, "\"}", 2);
        }
        --*fill;
        s_packet_length = neu_stream_app_packet(&sampler_stream, NEU_PKT_APP, filler, sizeof(filler), s_packet,
                                                sizeof(s_packet));
    }
    return s_packet_length != 0u;
}

/* Gives the packet to the connection. True when it is gone completely. */
static bool push_packet(bool *moved)
{
    if (s_client.owner == NEU_LINK_USB) {
        if (!neu_usb_write(s_packet, s_packet_length)) {
            return false;
        }
    } else {
        const int n = send(s_socket, s_packet + s_packet_sent, s_packet_length - s_packet_sent, MSG_DONTWAIT);
        if (n <= 0) {
            if (n == 0 || errno == EWOULDBLOCK || errno == ENOMEM) {
                return false;
            }
            client_gone(NEU_LINK_TCP);
            return false;
        }
        s_packet_sent += (size_t)n;
        *moved = true;
        if (s_packet_sent < s_packet_length) {
            return false;
        }
    }
    s_last_sent = neu_hal_now();
    forget_packet();
    return true;
}

static bool send_some(uint32_t now)
{
    uint32_t fill = FILL_PER_TURN;
    bool moved = false, any = false;
    const neu_send_t turn = neu_pattern_turn(&s_pattern, neu_hal_now());
    for (unsigned i = 0; i < PACKETS_PER_TURN && s_client.owner != NEU_LINK_NONE; ++i) {
        if (s_packet_length == 0u && !next_packet(turn, &fill)) {
            break;
        }
        if (!push_packet(&moved)) {
            break;
        }
        any = true;
    }
    /* Over USB only an empty buffer shows that the computer reads: the buffer itself also takes
     * bytes when nobody does. */
    const neu_link_t link = s_client.owner;
    const bool usb = link == NEU_LINK_USB;
    if (neu_client_check(&s_client, usb ? neu_usb_connected() : s_socket >= 0,
                         usb ? !neu_usb_all_sent() : s_packet_length != 0u, moved, now)) {
        client_gone(link);
    }
    return any;
}

/* ---- Traffic patterns (Test G3) ---- */

static void end_pattern(uint64_t when)
{
    if (s_pattern.active) {
        neu_pattern_end(&s_pattern, when);
        s_pattern_news = true;
    }
}

static void tell_pattern(void)
{
    char text[160];
    if (s_pattern_news && s_client.owner != NEU_LINK_NONE && room()) {
        if (neu_pattern_json(&s_pattern, text, sizeof(text)) != 0u) {
            say(NEU_PKT_APP, text, false);
        }
        s_pattern_news = false;
    }
}

static void run_pattern(uint32_t now)
{
    if (s_radio == RADIO_DRAINING) {
        /* The rest and the reply go out, then the connection closes in the proper way, so that
         * nothing is lost inside the network code. */
        bool ready = s_client.owner != NEU_LINK_TCP;
        if (!ready && s_packet_length == 0u && s_text_in == s_text_out) {
            if (!s_closing) {
                (void)shutdown(s_socket, SHUT_WR);
                s_closing = true;
                s_drain_until = now + CLOSE_LIMIT_MS;
            }
            uint8_t waste[64];
            const int n = recv(s_socket, waste, sizeof(waste), MSG_DONTWAIT);
            ready = n == 0 || (n < 0 && errno != EWOULDBLOCK);
        }
        if (ready || (int32_t)(now - s_drain_until) >= 0) {
            if (s_client.owner == NEU_LINK_TCP) {
                client_gone(NEU_LINK_TCP);
            }
            wifi_radio_off();
            neu_pattern_begin(&s_pattern, NEU_WIFI_OFF, s_off_seconds, neu_hal_now());
            s_pattern_news = true;
            s_radio = RADIO_OFF;
        }
    } else if (neu_pattern_over(&s_pattern, neu_hal_now())) {
        end_pattern(neu_hal_now());
        if (s_radio == RADIO_OFF) {
            wifi_radio_on(now);
            s_radio = RADIO_NORMAL;
        }
    }
}

/* NULL = good, else the reason for the reply. */
static const char *start_pattern(const neu_command_t *c, uint32_t now)
{
    if (s_radio != RADIO_NORMAL || !wifi_works()) {
        return "STATE";
    }
    if (c->wifi != NEU_WIFI_OFF && s_client.owner != NEU_LINK_TCP) {
        return "LINK"; /* no radio traffic without a client on the radio */
    }
    end_pattern(neu_hal_now());
    tell_pattern();
    if (c->wifi == NEU_WIFI_OFF) {
        s_radio = RADIO_DRAINING;
        s_closing = false;
        s_off_seconds = c->number;
        s_drain_until = now + DRAIN_LIMIT_MS;
    } else {
        neu_pattern_begin(&s_pattern, c->wifi, c->number, neu_hal_now());
        s_pattern_news = true;
    }
    return NULL;
}

/* ---- Commands of the ESP32 part ---- */

static void act(sampler_request_t *request, uint32_t now)
{
    static char text[NEU_BODY_MAX + 1u];
    const neu_command_t *c = &request->command;
    const char *problem = NULL;
    size_t n = (size_t)snprintf(text, sizeof(text), "OK %s", neu_command_name(c->kind));
    bool secret = false;

    /* The one who asked must still be there. Above all, WIFI SHOW must never go to TCP. */
    if (s_client.owner != (request->from_usb ? NEU_LINK_USB : NEU_LINK_TCP)) {
        return;
    }
    switch (c->kind) {
    case NEU_CMD_SELFTEST: {
        const bool good = self_test(&request->test, text, sizeof(text));
        say(NEU_PKT_APP, text, false);
        strcpy(text, good ? "OK SELFTEST PASSED" : "OK SELFTEST FAILED");
        break;
    }
    case NEU_CMD_REBOOT:
        s_reboot = true;
        s_drain_until = now + 1000u;
        break;
    case NEU_CMD_WIFI_STATUS:
        say_status();
        break;
    case NEU_CMD_WIFI_SHOW:
        text[n++] = ' ';
        secret = true;
        problem = wifi_show(text + n, sizeof(text) - n) != 0u ? NULL : "STATE";
        break;
    case NEU_CMD_WIFI_AP:
    case NEU_CMD_WIFI_JOIN:
        if (s_radio != RADIO_NORMAL) {
            problem = "STATE";
        } else if (!(c->kind == NEU_CMD_WIFI_AP ? wifi_use_own(now) : wifi_use_network(c->name, c->password, now))) {
            problem = "STORE";
        }
        break;
    case NEU_CMD_WIFI_MODE:
        problem = start_pattern(c, now);
        break;
    default:
        problem = "UNKNOWN";
        break;
    }
    if (problem != NULL) {
        (void)snprintf(text, sizeof(text), "ERR %s %s", neu_command_name(c->kind), problem);
        secret = false;
    }
    say(NEU_PKT_REPLY, text, secret);
    neu_wipe(text, sizeof(text));
}

/* ---- The task ---- */

static void tell_news(void)
{
    if (s_client.owner == NEU_LINK_NONE || s_text_in - s_text_out > 1u) {
        return;
    }
    tell_pattern();
    const uint32_t off = neu_hal_report().run_ok_off_ns;
    if (off != s_run_ok_seen && off != 0u) {
        char text[120];
        (void)snprintf(text, sizeof(text), "RUN_OK fell. The chip measured %lu ns until IF_EN was low.", (unsigned long)off);
        say(NEU_PKT_LOG, text, false);
    }
    s_run_ok_seen = off;
    if (wifi_changed()) {
        say_status();
    }
}

static void run(void *argument)
{
    const bool sampling = argument != NULL;
    uint32_t complained = now_ms();
    (void)esp_task_wdt_add(NULL);
    neu_line_init(&s_usb.line);
    neu_line_init(&s_tcp.line);
    listen_start();
    for (;;) {
        const uint32_t now = now_ms();
        (void)esp_task_wdt_reset();
        wifi_poll(now);
        take_input(&s_usb, NEU_LINK_USB, now);
        if (s_socket >= 0 && s_radio == RADIO_NORMAL) {
            take_input(&s_tcp, NEU_LINK_TCP, now);
        }
        accept_client(now); /* after reading: a program that closed and comes back at once is not BUSY */
        sampler_request_t *request = sampler_request();
        if (request != NULL && !s_reboot && s_text_in == s_text_out) { /* room for all its packets */
            act(request, now);
            if (!s_reboot) { /* after REBOOT the core must take no more commands, above all no WAKE */
                sampler_request_done();
            }
        }
        run_pattern(now);
        tell_news();
        if (!sampling && now - complained > 2000u && room()) {
            char text[120], packet_line[NEU_LINE_MAX];
            size_t length;
            bool from_usb;
            complained = now;
            (void)snprintf(text, sizeof(text), "This module cannot work: %s. Use another one.", neu_hal_problem);
            say(NEU_PKT_LOG, text, false);
            while (neu_lines_pop(&sampler_lines, packet_line, &length, &from_usb)) {
            }
        }
        const bool sent = send_some(now);
        if (s_reboot && ((s_text_in == s_text_out && s_packet_length == 0u && (neu_usb_all_sent() || s_client.owner != NEU_LINK_USB)) ||
                         (int32_t)(now - s_drain_until) >= 0)) {
            if (s_socket >= 0) {
                (void)shutdown(s_socket, SHUT_WR);
            }
            vTaskDelay(pdMS_TO_TICKS(100));
            esp_restart(); /* wrapped in emergency.c: pins first */
        }
        vTaskDelay(sent ? 1 : pdMS_TO_TICKS(3));
    }
}

bool connection_start(bool sampling)
{
    static char yes;
    return xTaskCreatePinnedToCore(run, "connection", STACK, sampling ? &yes : NULL, PRIORITY, NULL, 0) == pdPASS;
}
