// Minimal libcurl transport shim for discord.rt's REST client.

#include <curl/curl.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>

#if LIBCURL_VERSION_NUM < 0x075500
#error "discord.rt REST transport requires libcurl 7.85.0 or newer"
#endif

enum {
    DISCORD_REST_OK = 0,
    DISCORD_REST_ERR_OUT_OF_MEMORY = -1,
    DISCORD_REST_ERR_RESPONSE_TOO_LARGE = -2,
    DISCORD_REST_ERR_INVALID_ARGUMENT = -3,
    DISCORD_REST_ERR_INVALID_RESPONSE = -4,
};

typedef struct {
    int32_t error;
    uint16_t status;
    char *body;
    size_t len;
} DiscordRestResult;

typedef struct {
    char *body;
    size_t len;
    size_t max_bytes;
    bool too_large;
    bool allocation_failed;
} BodyBuffer;

static bool has_prefix(const uint8_t *bytes, size_t len, const char *prefix) {
    size_t prefix_len = strlen(prefix);
    return len >= prefix_len && memcmp(bytes, prefix, prefix_len) == 0;
}

static bool valid_url_bytes(const uint8_t *bytes, size_t len) {
    if (bytes == NULL || len == 0) {
        return false;
    }
    for (size_t i = 0; i < len; i++) {
        if (bytes[i] <= 0x20 || bytes[i] >= 0x7f) {
            return false;
        }
    }
    return true;
}

static bool valid_header_value(const uint8_t *bytes, size_t len) {
    if (bytes == NULL || len == 0) {
        return false;
    }
    for (size_t i = 0; i < len; i++) {
        if (bytes[i] < 0x20 || bytes[i] > 0x7e) {
            return false;
        }
    }
    return true;
}

static char *copy_bytes(const uint8_t *bytes, size_t len) {
    if (len == SIZE_MAX) {
        return NULL;
    }
    char *copy = (char *)malloc(len + 1);
    if (copy == NULL) {
        return NULL;
    }
    if (len > 0) {
        memcpy(copy, bytes, len);
    }
    copy[len] = '\0';
    return copy;
}

static char *join_header(const char *prefix, const uint8_t *value, size_t value_len) {
    size_t prefix_len = strlen(prefix);
    if (prefix_len > SIZE_MAX - value_len - 1) {
        return NULL;
    }
    size_t total = prefix_len + value_len;
    char *line = (char *)malloc(total + 1);
    if (line == NULL) {
        return NULL;
    }
    memcpy(line, prefix, prefix_len);
    memcpy(line + prefix_len, value, value_len);
    line[total] = '\0';
    return line;
}

static bool append_header(struct curl_slist **headers, const char *line) {
    struct curl_slist *next = curl_slist_append(*headers, line);
    if (next == NULL) {
        return false;
    }
    *headers = next;
    return true;
}

static bool add_value_header(
    struct curl_slist **headers,
    const char *prefix,
    const uint8_t *value,
    size_t value_len
) {
    char *line = join_header(prefix, value, value_len);
    if (line == NULL) {
        return false;
    }
    bool ok = append_header(headers, line);
    free(line);
    return ok;
}

static size_t collect_body(char *data, size_t size, size_t nmemb, void *userdata) {
    BodyBuffer *buffer = (BodyBuffer *)userdata;
    if (size != 0 && nmemb > SIZE_MAX / size) {
        buffer->too_large = true;
        return 0;
    }
    size_t chunk = size * nmemb;
    if (chunk == 0) {
        return 0;
    }
    if (buffer->len > buffer->max_bytes || chunk > buffer->max_bytes - buffer->len) {
        buffer->too_large = true;
        return 0;
    }
    size_t used = buffer->len;
    size_t total = used + chunk;
    if (total == SIZE_MAX) {
        buffer->too_large = true;
        return 0;
    }
    char *grown = (char *)realloc(buffer->body, total + 1);
    if (grown == NULL) {
        buffer->allocation_failed = true;
        return 0;
    }
    memcpy(grown + used, data, chunk);
    grown[total] = '\0';
    buffer->body = grown;
    buffer->len = total;
    return chunk;
}

void *discord_rest_perform(
    const uint8_t *method,
    size_t method_len,
    const uint8_t *url,
    size_t url_len,
    const uint8_t *token,
    size_t token_len,
    const uint8_t *user_agent,
    size_t user_agent_len,
    const uint8_t *body,
    size_t body_len,
    uint32_t timeout_ms,
    size_t max_response_bytes,
    int32_t allow_http
) {
    DiscordRestResult *result = (DiscordRestResult *)calloc(1, sizeof(DiscordRestResult));
    if (result == NULL) {
        return NULL;
    }

    int32_t error = DISCORD_REST_OK;
    uint16_t status = 0;
    CURL *curl = NULL;
    CURLcode set_result = CURLE_OK;
    struct curl_slist *headers = NULL;
    char *url_text = NULL;
    BodyBuffer buffer;
    memset(&buffer, 0, sizeof(buffer));
    buffer.max_bytes = max_response_bytes;

    bool is_get = method != NULL && method_len == 3 && memcmp(method, "GET", 3) == 0;
    bool is_post = method != NULL && method_len == 4 && memcmp(method, "POST", 4) == 0;
    bool valid_url = valid_url_bytes(url, url_len);
    bool https = valid_url && has_prefix(url, url_len, "https://");
    bool loopback_http = false;
    if (allow_http != 0 && valid_url) {
        loopback_http =
            has_prefix(url, url_len, "http://127.0.0.1:") ||
            has_prefix(url, url_len, "http://localhost:") ||
            has_prefix(url, url_len, "http://[::1]:");
    }

    if ((!is_get && !is_post) ||
        !valid_url ||
        (!https && !loopback_http) ||
        !valid_url_bytes(token, token_len) ||
        !valid_header_value(user_agent, user_agent_len) ||
        timeout_ms == 0 ||
        max_response_bytes == 0 ||
        (body_len > 0 && body == NULL) ||
        (!is_post && body_len > 0)) {
        error = DISCORD_REST_ERR_INVALID_ARGUMENT;
        goto cleanup;
    }

    url_text = copy_bytes(url, url_len);
    if (url_text == NULL) {
        error = DISCORD_REST_ERR_OUT_OF_MEMORY;
        goto cleanup;
    }

    if (!add_value_header(&headers, "Authorization: Bot ", token, token_len) ||
        !add_value_header(&headers, "User-Agent: ", user_agent, user_agent_len) ||
        !append_header(&headers, "Accept: application/json")) {
        error = DISCORD_REST_ERR_OUT_OF_MEMORY;
        goto cleanup;
    }
    if (is_post) {
        if (!append_header(&headers, "Content-Type: application/json") ||
            !append_header(&headers, "Expect:")) {
            error = DISCORD_REST_ERR_OUT_OF_MEMORY;
            goto cleanup;
        }
    }

    curl = curl_easy_init();
    if (curl == NULL) {
        error = DISCORD_REST_ERR_OUT_OF_MEMORY;
        goto cleanup;
    }

#define DISCORD_REST_SETOPT(option, value)                      \
    do {                                                        \
        set_result = curl_easy_setopt(curl, (option), (value)); \
        if (set_result != CURLE_OK) {                           \
            error = (int32_t)set_result;                        \
            goto cleanup;                                       \
        }                                                       \
    } while (0)

    DISCORD_REST_SETOPT(CURLOPT_URL, url_text);
    DISCORD_REST_SETOPT(CURLOPT_HTTPHEADER, headers);
    DISCORD_REST_SETOPT(CURLOPT_WRITEFUNCTION, collect_body);
    DISCORD_REST_SETOPT(CURLOPT_WRITEDATA, &buffer);
    DISCORD_REST_SETOPT(CURLOPT_TIMEOUT_MS, (long)timeout_ms);
    DISCORD_REST_SETOPT(CURLOPT_CONNECTTIMEOUT_MS, (long)timeout_ms);
    DISCORD_REST_SETOPT(CURLOPT_NOSIGNAL, 1L);
    DISCORD_REST_SETOPT(CURLOPT_FOLLOWLOCATION, 0L);
    DISCORD_REST_SETOPT(CURLOPT_PROTOCOLS_STR, https ? "https" : "http,https");
    DISCORD_REST_SETOPT(CURLOPT_REDIR_PROTOCOLS_STR, https ? "https" : "http,https");
    DISCORD_REST_SETOPT(CURLOPT_SSL_VERIFYPEER, 1L);
    DISCORD_REST_SETOPT(CURLOPT_SSL_VERIFYHOST, 2L);
    DISCORD_REST_SETOPT(CURLOPT_MAXFILESIZE_LARGE, (curl_off_t)max_response_bytes);

    if (is_post) {
        const char *post_body = body_len > 0 ? (const char *)body : "";
        DISCORD_REST_SETOPT(CURLOPT_POST, 1L);
        DISCORD_REST_SETOPT(CURLOPT_POSTFIELDS, post_body);
        DISCORD_REST_SETOPT(CURLOPT_POSTFIELDSIZE_LARGE, (curl_off_t)body_len);
    } else {
        DISCORD_REST_SETOPT(CURLOPT_HTTPGET, 1L);
    }

#undef DISCORD_REST_SETOPT

    {
        CURLcode perform_result = curl_easy_perform(curl);
        if (buffer.too_large) {
            error = DISCORD_REST_ERR_RESPONSE_TOO_LARGE;
        } else if (buffer.allocation_failed) {
            error = DISCORD_REST_ERR_OUT_OF_MEMORY;
        } else if (perform_result == CURLE_FILESIZE_EXCEEDED) {
            error = DISCORD_REST_ERR_RESPONSE_TOO_LARGE;
        } else if (perform_result != CURLE_OK) {
            error = (int32_t)perform_result;
        } else {
            long response_code = 0;
            CURLcode info_result = curl_easy_getinfo(curl, CURLINFO_RESPONSE_CODE, &response_code);
            if (info_result != CURLE_OK) {
                error = (int32_t)info_result;
            } else if (response_code < 100 || response_code > 65535) {
                error = DISCORD_REST_ERR_INVALID_RESPONSE;
            } else {
                status = (uint16_t)response_code;
            }
        }
    }

cleanup:
    if (error == DISCORD_REST_OK) {
        result->status = status;
        result->body = buffer.body;
        result->len = buffer.len;
        buffer.body = NULL;
        buffer.len = 0;
    }
    result->error = error;
    if (curl != NULL) {
        curl_easy_cleanup(curl);
    }
    if (headers != NULL) {
        curl_slist_free_all(headers);
    }
    free(url_text);
    free(buffer.body);
    return result;
}

int32_t discord_rest_result_error(const void *result) {
    return ((const DiscordRestResult *)result)->error;
}

uint16_t discord_rest_result_status(const void *result) {
    return ((const DiscordRestResult *)result)->status;
}

const char *discord_rest_result_body(const void *result) {
    return ((const DiscordRestResult *)result)->body;
}

size_t discord_rest_result_body_len(const void *result) {
    return ((const DiscordRestResult *)result)->len;
}

void discord_rest_result_free(void *result) {
    if (result == NULL) {
        return;
    }
    DiscordRestResult *owned = (DiscordRestResult *)result;
    free(owned->body);
    free(owned);
}
