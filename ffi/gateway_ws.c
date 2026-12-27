//! Minimal RFC 6455 WebSocket client for Discord Gateway, built on libcurl.
//! Requires libcurl 7.86+ (curl_ws_send / curl_ws_recv, CURLOPT_CONNECT_ONLY=2).
//! TLS verification is always active for wss://; insecure ws:// is only allowed
//! for explicit loopback test URLs when allow_loopback_ws != 0.

#define _POSIX_C_SOURCE 200809L

#include <curl/curl.h>
#include <poll.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

#define GATEWAY_WS_OK 0
#define GATEWAY_WS_ERR_INVALID_ARGUMENT -1
#define GATEWAY_WS_ERR_OUT_OF_MEMORY -2
#define GATEWAY_WS_ERR_CONNECT -3
#define GATEWAY_WS_ERR_TIMEOUT -4
#define GATEWAY_WS_ERR_SEND -5
#define GATEWAY_WS_ERR_RECV -6
#define GATEWAY_WS_ERR_TOO_LARGE -7
#define GATEWAY_WS_ERR_CLOSED -8

static int has_prefix(const uint8_t *bytes, size_t len, const char *prefix) {
    size_t prefix_len = strlen(prefix);
    return bytes != NULL && len >= prefix_len && memcmp(bytes, prefix, prefix_len) == 0;
}

static int valid_bytes(const uint8_t *bytes, size_t len) {
    if (bytes == NULL || len == 0) {
        return 0;
    }
    for (size_t i = 0; i < len; i++) {
        if (bytes[i] <= 0x20 || bytes[i] >= 0x7f) {
            return 0;
        }
    }
    return 1;
}

static uint64_t monotonic_ms(void) {
    struct timespec ts;
    clock_gettime(CLOCK_MONOTONIC, &ts);
    return (uint64_t)ts.tv_sec * 1000u + (uint64_t)(ts.tv_nsec / 1000000L);
}

static int32_t wait_socket(CURL *curl, short events, uint32_t timeout_ms) {
    curl_socket_t socket = CURL_SOCKET_BAD;
    if (curl_easy_getinfo(curl, CURLINFO_ACTIVESOCKET, &socket) != CURLE_OK ||
        socket == CURL_SOCKET_BAD) {
        return GATEWAY_WS_ERR_CONNECT;
    }
    uint64_t deadline = monotonic_ms() + timeout_ms;
    for (;;) {
        uint64_t now = monotonic_ms();
        int wait_ms = now >= deadline ? 0 : (int)(deadline - now);
        struct pollfd pfd;
        pfd.fd = socket;
        pfd.events = events;
        pfd.revents = 0;
        int ready = poll(&pfd, 1, wait_ms);
        if (ready > 0 && (pfd.revents & (events | POLLERR | POLLHUP | POLLNVAL))) {
            return GATEWAY_WS_OK;
        }
        if (ready < 0) {
            return GATEWAY_WS_ERR_RECV;
        }
        if (monotonic_ms() >= deadline) {
            return GATEWAY_WS_ERR_TIMEOUT;
        }
    }
}

void *discord_ws_open(
    const uint8_t *url,
    size_t url_len,
    uint32_t timeout_ms,
    int32_t allow_loopback_ws,
    int32_t *out_error
) {
    if (out_error != NULL) {
        *out_error = GATEWAY_WS_OK;
    }
    if (!valid_bytes(url, url_len) || timeout_ms == 0) {
        if (out_error != NULL) *out_error = GATEWAY_WS_ERR_INVALID_ARGUMENT;
        return NULL;
    }
    int secure = has_prefix(url, url_len, "wss://") && url_len > strlen("wss://");
    int loopback = allow_loopback_ws != 0 &&
        (has_prefix(url, url_len, "ws://127.0.0.1:") ||
         has_prefix(url, url_len, "ws://localhost:") ||
         has_prefix(url, url_len, "ws://[::1]:")) &&
        url_len > strlen("ws://[::1]:");
    if (!secure && !loopback) {
        if (out_error != NULL) *out_error = GATEWAY_WS_ERR_INVALID_ARGUMENT;
        return NULL;
    }

    char *url_text = (char *)malloc(url_len + 1);
    if (url_text == NULL) {
        if (out_error != NULL) *out_error = GATEWAY_WS_ERR_OUT_OF_MEMORY;
        return NULL;
    }
    memcpy(url_text, url, url_len);
    url_text[url_len] = '\0';

    CURL *curl = curl_easy_init();
    if (curl == NULL) {
        free(url_text);
        if (out_error != NULL) *out_error = GATEWAY_WS_ERR_OUT_OF_MEMORY;
        return NULL;
    }

    CURLcode result = CURLE_OK;
#define WS_SETOPT(option, value)                     \
    do {                                             \
        result = curl_easy_setopt(curl, (option), (value)); \
        if (result != CURLE_OK) goto fail;           \
    } while (0)

    WS_SETOPT(CURLOPT_URL, url_text);
    WS_SETOPT(CURLOPT_CONNECT_ONLY, 2L);
    WS_SETOPT(CURLOPT_TIMEOUT_MS, (long)timeout_ms);
    WS_SETOPT(CURLOPT_CONNECTTIMEOUT_MS, (long)timeout_ms);
    WS_SETOPT(CURLOPT_NOSIGNAL, 1L);
    WS_SETOPT(CURLOPT_FOLLOWLOCATION, 0L);
    WS_SETOPT(CURLOPT_SSL_VERIFYPEER, 1L);
    WS_SETOPT(CURLOPT_SSL_VERIFYHOST, 2L);
    WS_SETOPT(CURLOPT_PROTOCOLS_STR, secure ? "wss,https" : "ws,http");
    WS_SETOPT(CURLOPT_REDIR_PROTOCOLS_STR, secure ? "wss,https" : "ws,http");
#undef WS_SETOPT

    result = curl_easy_perform(curl);
    free(url_text);
    if (result != CURLE_OK) {
        int32_t code = result == CURLE_OPERATION_TIMEDOUT
            ? GATEWAY_WS_ERR_TIMEOUT
            : GATEWAY_WS_ERR_CONNECT;
        curl_easy_cleanup(curl);
        if (out_error != NULL) *out_error = code;
        return NULL;
    }
    long status = 0;
    curl_easy_getinfo(curl, CURLINFO_RESPONSE_CODE, &status);
    if (status != 101) {
        curl_easy_cleanup(curl);
        if (out_error != NULL) *out_error = GATEWAY_WS_ERR_CONNECT;
        return NULL;
    }
    return curl;

fail:
    free(url_text);
    curl_easy_cleanup(curl);
    if (out_error != NULL) *out_error = GATEWAY_WS_ERR_CONNECT;
    return NULL;
}

int32_t discord_ws_send_text(void *handle, const uint8_t *payload, size_t len, uint32_t timeout_ms) {
    CURL *curl = (CURL *)handle;
    if (curl == NULL || (len > 0 && payload == NULL) || timeout_ms == 0) {
        return GATEWAY_WS_ERR_INVALID_ARGUMENT;
    }
    size_t offset = 0;
    uint64_t deadline = monotonic_ms() + timeout_ms;
    while (offset < len) {
        size_t sent = 0;
        CURLcode result = curl_ws_send(curl, payload + offset, len - offset, &sent, 0, CURLWS_TEXT);
        if (result == CURLE_OK) {
            if (sent == 0) return GATEWAY_WS_ERR_SEND;
            offset += sent;
            continue;
        }
        if (result == CURLE_AGAIN) {
            int32_t wait = wait_socket(curl, POLLOUT, timeout_ms);
            if (wait != GATEWAY_WS_OK) return wait;
            if (monotonic_ms() >= deadline) return GATEWAY_WS_ERR_TIMEOUT;
            continue;
        }
        return GATEWAY_WS_ERR_SEND;
    }
    return GATEWAY_WS_OK;
}

int32_t discord_ws_recv_frame(
    void *handle,
    uint8_t *buffer,
    size_t capacity,
    size_t *out_len,
    uint32_t *out_flags,
    size_t *out_remaining,
    uint32_t timeout_ms
) {
    CURL *curl = (CURL *)handle;
    if (curl == NULL || buffer == NULL || capacity == 0 || out_len == NULL ||
        out_flags == NULL || out_remaining == NULL || timeout_ms == 0) {
        return GATEWAY_WS_ERR_INVALID_ARGUMENT;
    }
    *out_len = 0;
    *out_flags = 0;
    *out_remaining = 0;
    uint64_t deadline = monotonic_ms() + timeout_ms;
    for (;;) {
        size_t received = 0;
        const struct curl_ws_frame *meta = NULL;
        CURLcode result = curl_ws_recv(curl, buffer, capacity, &received, &meta);
        if (result == CURLE_OK) {
            *out_len = received;
            *out_flags = meta != NULL ? (uint32_t)meta->flags : 0u;
            *out_remaining = meta != NULL && meta->bytesleft > 0
                ? (size_t)meta->bytesleft
                : 0u;
            if (*out_flags & CURLWS_CLOSE) {
                return GATEWAY_WS_ERR_CLOSED;
            }
            return GATEWAY_WS_OK;
        }
        if (result == CURLE_AGAIN) {
            int32_t wait = wait_socket(curl, POLLIN, timeout_ms);
            if (wait != GATEWAY_WS_OK) return wait;
            if (monotonic_ms() >= deadline) return GATEWAY_WS_ERR_TIMEOUT;
            continue;
        }
        return GATEWAY_WS_ERR_RECV;
    }
}

void discord_ws_close(void *handle) {
    CURL *curl = (CURL *)handle;
    if (curl == NULL) return;
    size_t sent = 0;
    (void)curl_ws_send(curl, "", 0, &sent, 0, CURLWS_CLOSE);
    curl_easy_cleanup(curl);
}
