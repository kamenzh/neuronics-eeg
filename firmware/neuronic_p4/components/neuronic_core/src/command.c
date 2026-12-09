#include "neuronic_core.h"

#include <limits.h>
#include <string.h>

static bool parse_sclk(const char *text, uint32_t *frequency)
{
    if (text == NULL || *text == '\0' || frequency == NULL) {
        return false;
    }
    uint32_t value = 0;
    for (const char *cursor = text; *cursor != '\0'; ++cursor) {
        if (*cursor < '0' || *cursor > '9') {
            return false;
        }
        const uint32_t digit = (uint32_t)(*cursor - '0');
        if (value > (UINT32_MAX - digit) / 10u) {
            return false;
        }
        value = value * 10u + digit;
    }
    if (value == 0u) {
        return false; /* the stack refuses values above its cap with ERR SCLK RANGE */
    }
    *frequency = value;
    return true;
}

bool neuronic_parse_command(const char *line, neuronic_command_t *command)
{
    if (line == NULL || command == NULL) {
        return false;
    }
    memset(command, 0, sizeof(*command));

    char copy[80];
    const size_t line_len = strlen(line);
    if (line_len == 0u || line_len >= sizeof(copy)) {
        return false;
    }
    memcpy(copy, line, line_len + 1u);

    size_t trimmed_len = line_len;
    while (trimmed_len != 0u &&
           (copy[trimmed_len - 1u] == '\r' ||
            copy[trimmed_len - 1u] == ' ' ||
            copy[trimmed_len - 1u] == '\t')) {
        copy[--trimmed_len] = '\0';
    }
    char *start = copy;
    while (*start == ' ' || *start == '\t') {
        ++start;
    }
    if (*start == '\0') {
        return false;
    }

    char *argument = strchr(start, ' ');
    if (argument == NULL) {
        argument = strchr(start, '\t');
    }
    if (argument != NULL) {
        *argument++ = '\0';
        while (*argument == ' ' || *argument == '\t') {
            ++argument;
        }
    }

    if (strcmp(start, "HELLO") == 0 && argument == NULL) {
        command->kind = NEURONIC_CMD_HELLO;
    } else if (strcmp(start, "WAKE") == 0 && argument == NULL) {
        command->kind = NEURONIC_CMD_WAKE;
    } else if (strcmp(start, "START") == 0 && argument == NULL) {
        command->kind = NEURONIC_CMD_START;
    } else if (strcmp(start, "STOP") == 0 && argument == NULL) {
        command->kind = NEURONIC_CMD_STOP;
    } else if (strcmp(start, "SLEEP") == 0 && argument == NULL) {
        command->kind = NEURONIC_CMD_SLEEP;
    } else if (strcmp(start, "REGDUMP") == 0 && argument == NULL) {
        command->kind = NEURONIC_CMD_REGDUMP;
    } else if (strcmp(start, "STATS") == 0 && argument == NULL) {
        command->kind = NEURONIC_CMD_STATS;
    } else if (strcmp(start, "MODE") == 0 && argument != NULL) {
        if (strcmp(argument, "TEST") == 0) {
            command->mode = NEURONIC_MODE_TEST;
        } else if (strcmp(argument, "SHORT") == 0) {
            command->mode = NEURONIC_MODE_SHORT;
        } else if (strcmp(argument, "NORMAL") == 0) {
            command->mode = NEURONIC_MODE_NORMAL;
        } else if (strcmp(argument, "MVDD") == 0) {
            command->mode = NEURONIC_MODE_MVDD;
        } else {
            return false;
        }
        command->kind = NEURONIC_CMD_MODE;
    } else if (strcmp(start, "SCLK") == 0 && argument != NULL &&
               strchr(argument, ' ') == NULL && strchr(argument, '\t') == NULL) {
        if (!parse_sclk(argument, &command->sclk_hz)) {
            return false;
        }
        command->kind = NEURONIC_CMD_SCLK;
    } else if (strcmp(start, "RATE") == 0 && argument != NULL) {
        if (strcmp(argument, "250") == 0) {
            command->rate_sps = 250u;
        } else if (strcmp(argument, "500") == 0) {
            command->rate_sps = 500u;
        } else if (strcmp(argument, "1000") == 0) {
            command->rate_sps = 1000u;
        } else {
            return false;
        }
        command->kind = NEURONIC_CMD_RATE;
    } else {
        return false;
    }
    return true;
}
