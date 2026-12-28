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
    DISCORD_REST_ERR_HEADERS_TOO_LARGE = -5,
};

typedef struct {
    char *name;
    size_t name_len;
    char *value;
    size_t value_len;
} DiscordRestHeader;

typedef struct {
    int32_t error;
    uint16_t status;
    char *body;
    size_t len;
    DiscordRestHeader *headers;
    size_t header_count;
} DiscordRestResult;

typedef struct {
    char *body;
    size_t len;
    size_t max_bytes;
    bool too_large;
    bool allocation_failed;
} BodyBuffer;

typedef struct {
    DiscordRestHeader *entries;
    size_t count;
    size_t capacity;
    size_t bytes;
    size_t max_bytes;
    size_t max_count;
    bool too_large;
    bool allocation_failed;
} HeaderBuffer;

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

static void clear_header_entries(HeaderBuffer *buffer) {
    for (size_t i = 0; i < buffer->count; i++) {
        free(buffer->entries[i].name);
        free(buffer->entries[i].value);
    }
    buffer->count = 0;
    buffer->bytes = 0;
}

static void free_header_buffer(HeaderBuffer *buffer) {
    clear_header_entries(buffer);
    free(buffer->entries);
    buffer->entries = NULL;
    buffer->capacity = 0;
}

static bool starts_with_http_status(const char *line, size_t len) {
    if (len < 5 || line[4] != '/') {
        return false;
    }
    char h = line[0];
    char t1 = line[1];
    char t2 = line[2];
    char p = line[3];
    return (h == 'H' || h == 'h') &&
        (t1 == 'T' || t1 == 't') &&
        (t2 == 'T' || t2 == 't') &&
        (p == 'P' || p == 'p');
}

static bool valid_response_name(const char *bytes, size_t len) {
    if (len == 0) {
        return false;
    }
    for (size_t i = 0; i < len; i++) {
        uint8_t byte = (uint8_t)bytes[i];
        if (byte <= 0x20 || byte >= 0x7f || byte == ':') {
            return false;
        }
    }
    return true;
}

static bool valid_response_value(const char *bytes, size_t len) {
    for (size_t i = 0; i < len; i++) {
        uint8_t byte = (uint8_t)bytes[i];
        if ((byte < 0x20 && byte != '\t') || byte == 0x7f) {
            return false;
        }
    }
    return true;
}

static void process_header_line(HeaderBuffer *buffer, const char *line, size_t len) {
    while (len > 0 && (line[len - 1] == '\r' || line[len - 1] == '\n')) {
        len--;
    }
    if (len == 0) {
        return;
    }
    if (starts_with_http_status(line, len)) {
        clear_header_entries(buffer);
        return;
    }

    size_t colon = 0;
    while (colon < len && line[colon] != ':') {
        colon++;
    }
    if (colon == 0 || colon == len) {
        return;
    }

    size_t name_start = 0;
    size_t name_end = colon;
    while (name_start < name_end && (line[name_start] == ' ' || line[name_start] == '\t')) {
        name_start++;
    }
    while (name_end > name_start && (line[name_end - 1] == ' ' || line[name_end - 1] == '\t')) {
        name_end--;
    }
    size_t name_len = name_end - name_start;
    if (!valid_response_name(line + name_start, name_len)) {
        return;
    }

    size_t value_start = colon + 1;
    size_t value_end = len;
    while (value_start < value_end && (line[value_start] == ' ' || line[value_start] == '\t')) {
        value_start++;
    }
    while (value_end > value_start && (line[value_end - 1] == ' ' || line[value_end - 1] == '\t')) {
        value_end--;
    }
    size_t value_len = value_end - value_start;
    if (!valid_response_value(line + value_start, value_len)) {
        return;
    }

    if (buffer->count >= buffer->max_count || buffer->bytes > buffer->max_bytes) {
        buffer->too_large = true;
        return;
    }
    size_t available = buffer->max_bytes - buffer->bytes;
    if (name_len > available) {
        buffer->too_large = true;
        return;
    }
    available -= name_len;
    if (value_len > available) {
        buffer->too_large = true;
        return;
    }

    if (buffer->count == buffer->capacity) {
        size_t next = buffer->capacity == 0 ? 8 : buffer->capacity * 2;
        if (next < buffer->capacity || next > buffer->max_count) {
            next = buffer->max_count;
        }
        if (next <= buffer->count) {
            buffer->too_large = true;
            return;
        }
        if (next > SIZE_MAX / sizeof(DiscordRestHeader)) {
            buffer->allocation_failed = true;
            return;
        }
        DiscordRestHeader *grown = (DiscordRestHeader *)realloc(
            buffer->entries,
            next * sizeof(DiscordRestHeader)
        );
        if (grown == NULL) {
            buffer->allocation_failed = true;
            return;
        }
        buffer->entries = grown;
        buffer->capacity = next;
    }

    char *name = copy_bytes((const uint8_t *)(line + name_start), name_len);
    if (name == NULL) {
        buffer->allocation_failed = true;
        return;
    }
    char *value = copy_bytes((const uint8_t *)(line + value_start), value_len);
    if (value == NULL) {
        free(name);
        buffer->allocation_failed = true;
        return;
    }

    buffer->entries[buffer->count].name = name;
    buffer->entries[buffer->count].name_len = name_len;
    buffer->entries[buffer->count].value = value;
    buffer->entries[buffer->count].value_len = value_len;
    buffer->count++;
    buffer->bytes += name_len + value_len;
}

static size_t collect_header(char *data, size_t size, size_t nmemb, void *userdata) {
    HeaderBuffer *buffer = (HeaderBuffer *)userdata;
    if (size != 0 && nmemb > SIZE_MAX / size) {
        buffer->too_large = true;
        return 0;
    }
    size_t len = size * nmemb;
    if (len == 0) {
        return 0;
    }

    size_t start = 0;
    while (start < len) {
        size_t end = start;
        while (end < len && data[end] != '\n') {
            end++;
        }
        process_header_line(buffer, data + start, end - start);
        if (buffer->too_large || buffer->allocation_failed) {
            return 0;
        }
        if (end == len) {
            break;
        }
        start = end + 1;
    }
    return len;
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
    size_t max_header_bytes,
    size_t max_header_count,
    int32_t allow_http,
    const uint8_t *reason,
    size_t reason_len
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
    HeaderBuffer header_buffer;
    memset(&buffer, 0, sizeof(buffer));
    memset(&header_buffer, 0, sizeof(header_buffer));
    buffer.max_bytes = max_response_bytes;
    header_buffer.max_bytes = max_header_bytes;
    header_buffer.max_count = max_header_count;

    bool is_get = method != NULL && method_len == 3 && memcmp(method, "GET", 3) == 0;
    bool is_post = method != NULL && method_len == 4 && memcmp(method, "POST", 4) == 0;
    bool is_patch = method != NULL && method_len == 5 && memcmp(method, "PATCH", 5) == 0;
    bool is_put = method != NULL && method_len == 3 && memcmp(method, "PUT", 3) == 0;
    bool is_delete = method != NULL && method_len == 6 && memcmp(method, "DELETE", 6) == 0;
    bool has_body = is_post || is_patch || is_put;
    bool known_method = is_get || has_body || is_delete;
    bool valid_url = valid_url_bytes(url, url_len);
    bool https = valid_url && has_prefix(url, url_len, "https://");
    bool loopback_http = false;
    if (allow_http != 0 && valid_url) {
        loopback_http =
            has_prefix(url, url_len, "http://127.0.0.1:") ||
            has_prefix(url, url_len, "http://localhost:") ||
            has_prefix(url, url_len, "http://[::1]:");
    }

    if (!known_method ||
        !valid_url ||
        (!https && !loopback_http) ||
        !valid_url_bytes(token, token_len) ||
        !valid_header_value(user_agent, user_agent_len) ||
        timeout_ms == 0 ||
        max_response_bytes == 0 ||
        max_header_bytes == 0 ||
        max_header_count == 0 ||
        (body_len > 0 && body == NULL) ||
        (!has_body && body_len > 0)) {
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
    if (reason_len > 0) {
        if (reason == NULL || !valid_header_value(reason, reason_len)) {
            error = DISCORD_REST_ERR_INVALID_ARGUMENT;
            goto cleanup;
        }
        if (!add_value_header(&headers, "X-Audit-Log-Reason: ", reason, reason_len)) {
            error = DISCORD_REST_ERR_OUT_OF_MEMORY;
            goto cleanup;
        }
    }
    if (has_body) {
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
    DISCORD_REST_SETOPT(CURLOPT_HEADERFUNCTION, collect_header);
    DISCORD_REST_SETOPT(CURLOPT_HEADERDATA, &header_buffer);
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
    } else if (has_body || is_delete) {
        const char *custom = is_patch ? "PATCH" : (is_put ? "PUT" : "DELETE");
        DISCORD_REST_SETOPT(CURLOPT_CUSTOMREQUEST, custom);
        if (has_body) {
            const char *request_body = body_len > 0 ? (const char *)body : "";
            DISCORD_REST_SETOPT(CURLOPT_POSTFIELDS, request_body);
            DISCORD_REST_SETOPT(CURLOPT_POSTFIELDSIZE_LARGE, (curl_off_t)body_len);
        }
    } else {
        DISCORD_REST_SETOPT(CURLOPT_HTTPGET, 1L);
    }

#undef DISCORD_REST_SETOPT

    {
        CURLcode perform_result = curl_easy_perform(curl);
        if (header_buffer.too_large) {
            error = DISCORD_REST_ERR_HEADERS_TOO_LARGE;
        } else if (header_buffer.allocation_failed) {
            error = DISCORD_REST_ERR_OUT_OF_MEMORY;
        } else if (buffer.too_large) {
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
        result->headers = header_buffer.entries;
        result->header_count = header_buffer.count;
        header_buffer.entries = NULL;
        header_buffer.count = 0;
        header_buffer.capacity = 0;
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
    free_header_buffer(&header_buffer);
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

size_t discord_rest_result_header_count(const void *result) {
    if (result == NULL) {
        return 0;
    }
    return ((const DiscordRestResult *)result)->header_count;
}

static const DiscordRestHeader *header_at(const void *result, size_t index) {
    if (result == NULL) {
        return NULL;
    }
    const DiscordRestResult *owned = (const DiscordRestResult *)result;
    if (index >= owned->header_count || owned->headers == NULL) {
        return NULL;
    }
    return &owned->headers[index];
}

const char *discord_rest_result_header_name(const void *result, size_t index) {
    const DiscordRestHeader *header = header_at(result, index);
    return header == NULL ? NULL : header->name;
}

size_t discord_rest_result_header_name_len(const void *result, size_t index) {
    const DiscordRestHeader *header = header_at(result, index);
    return header == NULL ? 0 : header->name_len;
}

const char *discord_rest_result_header_value(const void *result, size_t index) {
    const DiscordRestHeader *header = header_at(result, index);
    return header == NULL ? NULL : header->value;
}

size_t discord_rest_result_header_value_len(const void *result, size_t index) {
    const DiscordRestHeader *header = header_at(result, index);
    return header == NULL ? 0 : header->value_len;
}

void discord_rest_result_free(void *result) {
    if (result == NULL) {
        return;
    }
    DiscordRestResult *owned = (DiscordRestResult *)result;
    if (owned->headers != NULL) {
        for (size_t i = 0; i < owned->header_count; i++) {
            free(owned->headers[i].name);
            free(owned->headers[i].value);
        }
        free(owned->headers);
    }
    free(owned->body);
    free(owned);
}


enum {
    DISCORD_REST_ERR_TOO_MANY_PARTS = -6,
};

#define DISCORD_REST_MAX_MULTIPART_PARTS 64

typedef struct {
    char *name;
    size_t name_len;
    char *filename;
    size_t filename_len;
    char *content_type;
    size_t content_type_len;
    uint8_t *data;
    size_t data_len;
    bool is_file;
} DiscordMultipartPart;

typedef struct {
    DiscordMultipartPart *parts;
    size_t count;
    size_t capacity;
    int32_t error;
} DiscordMultipartForm;

static bool valid_part_name(const uint8_t *bytes, size_t len) {
    if (bytes == NULL || len == 0 || len > 256) {
        return false;
    }
    for (size_t i = 0; i < len; i++) {
        uint8_t b = bytes[i];
        if (b < 0x20 || b == 0x7f || b == '"' || b == '\\') {
            return false;
        }
    }
    return true;
}

static bool valid_part_filename(const uint8_t *bytes, size_t len) {
    if (bytes == NULL || len == 0 || len > 255) {
        return false;
    }
    for (size_t i = 0; i < len; i++) {
        uint8_t b = bytes[i];
        if (b < 0x20 || b == 0x7f || b == '"' || b == '\\' || b == '/') {
            return false;
        }
    }
    return true;
}

static bool valid_part_content_type(const uint8_t *bytes, size_t len) {
    if (bytes == NULL || len == 0 || len > 128) {
        return false;
    }
    for (size_t i = 0; i < len; i++) {
        uint8_t b = bytes[i];
        if (b < 0x20 || b > 0x7e || b == '"' || b == '\\') {
            return false;
        }
    }
    return true;
}

static bool valid_part_value(const uint8_t *bytes, size_t len) {
    return len == 0 || bytes != NULL;
}

static DiscordMultipartPart *multipart_reserve(DiscordMultipartForm *form) {
    if (form->count >= DISCORD_REST_MAX_MULTIPART_PARTS) {
        form->error = DISCORD_REST_ERR_TOO_MANY_PARTS;
        return NULL;
    }
    if (form->count == form->capacity) {
        size_t next = form->capacity == 0 ? 4 : form->capacity * 2;
        if (next > DISCORD_REST_MAX_MULTIPART_PARTS) {
            next = DISCORD_REST_MAX_MULTIPART_PARTS;
        }
        DiscordMultipartPart *grown = (DiscordMultipartPart *)realloc(
            form->parts,
            next * sizeof(DiscordMultipartPart)
        );
        if (grown == NULL) {
            form->error = DISCORD_REST_ERR_OUT_OF_MEMORY;
            return NULL;
        }
        form->parts = grown;
        form->capacity = next;
    }
    DiscordMultipartPart *part = &form->parts[form->count];
    memset(part, 0, sizeof(*part));
    form->count += 1;
    return part;
}

static bool multipart_copy(const uint8_t *src, size_t len, char **out, size_t *out_len) {
    *out = NULL;
    *out_len = 0;
    if (len == 0) {
        return true;
    }
    char *copy = copy_bytes(src, len);
    if (copy == NULL) {
        return false;
    }
    *out = copy;
    *out_len = len;
    return true;
}

void *discord_rest_multipart_new(void) {
    DiscordMultipartForm *form = (DiscordMultipartForm *)calloc(1, sizeof(DiscordMultipartForm));
    if (form == NULL) {
        return NULL;
    }
    form->error = DISCORD_REST_OK;
    return form;
}

size_t discord_rest_multipart_count(const void *raw) {
    if (raw == NULL) {
        return 0;
    }
    return ((const DiscordMultipartForm *)raw)->count;
}

void discord_rest_multipart_free(void *raw) {
    if (raw == NULL) {
        return;
    }
    DiscordMultipartForm *form = (DiscordMultipartForm *)raw;
    if (form->parts != NULL) {
        for (size_t i = 0; i < form->count; i++) {
            free(form->parts[i].name);
            free(form->parts[i].filename);
            free(form->parts[i].content_type);
            free(form->parts[i].data);
        }
        free(form->parts);
    }
    free(form);
}

int32_t discord_rest_multipart_add_field(
    void *raw,
    const uint8_t *name,
    size_t name_len,
    const uint8_t *value,
    size_t value_len
) {
    if (raw == NULL) {
        return DISCORD_REST_ERR_INVALID_ARGUMENT;
    }
    DiscordMultipartForm *form = (DiscordMultipartForm *)raw;
    if (form->error != DISCORD_REST_OK) {
        return form->error;
    }
    if (!valid_part_name(name, name_len) || !valid_part_value(value, value_len)) {
        form->error = DISCORD_REST_ERR_INVALID_ARGUMENT;
        return form->error;
    }
    DiscordMultipartPart *part = multipart_reserve(form);
    if (part == NULL) {
        return form->error;
    }
    part->is_file = false;
    if (!multipart_copy(name, name_len, &part->name, &part->name_len) ||
        !multipart_copy(value, value_len, &part->data, &part->data_len)) {
        form->error = DISCORD_REST_ERR_OUT_OF_MEMORY;
        return form->error;
    }
    return DISCORD_REST_OK;
}

int32_t discord_rest_multipart_add_file(
    void *raw,
    const uint8_t *name,
    size_t name_len,
    const uint8_t *filename,
    size_t filename_len,
    const uint8_t *content_type,
    size_t content_type_len,
    const uint8_t *data,
    size_t data_len
) {
    if (raw == NULL) {
        return DISCORD_REST_ERR_INVALID_ARGUMENT;
    }
    DiscordMultipartForm *form = (DiscordMultipartForm *)raw;
    if (form->error != DISCORD_REST_OK) {
        return form->error;
    }
    if (!valid_part_name(name, name_len) ||
        !valid_part_filename(filename, filename_len) ||
        !valid_part_content_type(content_type, content_type_len) ||
        !valid_part_value(data, data_len)) {
        form->error = DISCORD_REST_ERR_INVALID_ARGUMENT;
        return form->error;
    }
    DiscordMultipartPart *part = multipart_reserve(form);
    if (part == NULL) {
        return form->error;
    }
    part->is_file = true;
    if (!multipart_copy(name, name_len, &part->name, &part->name_len) ||
        !multipart_copy(filename, filename_len, &part->filename, &part->filename_len) ||
        !multipart_copy(content_type, content_type_len, &part->content_type, &part->content_type_len) ||
        !multipart_copy(data, data_len, &part->data, &part->data_len)) {
        form->error = DISCORD_REST_ERR_OUT_OF_MEMORY;
        return form->error;
    }
    return DISCORD_REST_OK;
}

void *discord_rest_perform_multipart(
    const uint8_t *method,
    size_t method_len,
    const uint8_t *url,
    size_t url_len,
    const uint8_t *token,
    size_t token_len,
    const uint8_t *user_agent,
    size_t user_agent_len,
    void *form_ptr,
    uint32_t timeout_ms,
    size_t max_response_bytes,
    size_t max_header_bytes,
    size_t max_header_count,
    int32_t allow_http,
    const uint8_t *reason,
    size_t reason_len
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
    curl_mime *mime = NULL;
    char *url_text = NULL;
    BodyBuffer buffer;
    HeaderBuffer header_buffer;
    memset(&buffer, 0, sizeof(buffer));
    memset(&header_buffer, 0, sizeof(header_buffer));
    buffer.max_bytes = max_response_bytes;
    header_buffer.max_bytes = max_header_bytes;
    header_buffer.max_count = max_header_count;

    bool is_post = method != NULL && method_len == 4 && memcmp(method, "POST", 4) == 0;
    bool is_patch = method != NULL && method_len == 5 && memcmp(method, "PATCH", 5) == 0;
    bool is_put = method != NULL && method_len == 3 && memcmp(method, "PUT", 3) == 0;
    bool known_method = is_post || is_patch || is_put;
    bool valid_url = valid_url_bytes(url, url_len);
    bool https = valid_url && has_prefix(url, url_len, "https://");
    bool loopback_http = false;
    if (allow_http != 0 && valid_url) {
        loopback_http =
            has_prefix(url, url_len, "http://127.0.0.1:") ||
            has_prefix(url, url_len, "http://localhost:") ||
            has_prefix(url, url_len, "http://[::1]:");
    }
    const DiscordMultipartForm *form = (const DiscordMultipartForm *)form_ptr;

    if (!known_method ||
        !valid_url ||
        (!https && !loopback_http) ||
        !valid_url_bytes(token, token_len) ||
        !valid_header_value(user_agent, user_agent_len) ||
        timeout_ms == 0 ||
        max_response_bytes == 0 ||
        max_header_bytes == 0 ||
        max_header_count == 0 ||
        form == NULL ||
        form->error != DISCORD_REST_OK ||
        form->count == 0 ||
        form->parts == NULL) {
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
        !append_header(&headers, "Accept: application/json") ||
        !append_header(&headers, "Expect:")) {
        error = DISCORD_REST_ERR_OUT_OF_MEMORY;
        goto cleanup;
    }
    if (reason_len > 0) {
        if (reason == NULL || !valid_header_value(reason, reason_len)) {
            error = DISCORD_REST_ERR_INVALID_ARGUMENT;
            goto cleanup;
        }
        if (!add_value_header(&headers, "X-Audit-Log-Reason: ", reason, reason_len)) {
            error = DISCORD_REST_ERR_OUT_OF_MEMORY;
            goto cleanup;
        }
    }

    curl = curl_easy_init();
    if (curl == NULL) {
        error = DISCORD_REST_ERR_OUT_OF_MEMORY;
        goto cleanup;
    }
    mime = curl_mime_init(curl);
    if (mime == NULL) {
        error = DISCORD_REST_ERR_OUT_OF_MEMORY;
        goto cleanup;
    }
    for (size_t i = 0; i < form->count; i++) {
        const DiscordMultipartPart *part = &form->parts[i];
        curl_mimepart *mp = curl_mime_addpart(mime);
        if (mp == NULL) {
            error = DISCORD_REST_ERR_OUT_OF_MEMORY;
            goto cleanup;
        }
        char *part_name = copy_bytes((const uint8_t *)part->name, part->name_len);
        if (part_name == NULL) {
            error = DISCORD_REST_ERR_OUT_OF_MEMORY;
            goto cleanup;
        }
        set_result = curl_mime_name(mp, part_name);
        free(part_name);
        if (set_result != CURLE_OK) {
            error = (int32_t)set_result;
            goto cleanup;
        }
        if (part->is_file) {
            char *filename = copy_bytes((const uint8_t *)part->filename, part->filename_len);
            if (filename == NULL) {
                error = DISCORD_REST_ERR_OUT_OF_MEMORY;
                goto cleanup;
            }
            set_result = curl_mime_filename(mp, filename);
            free(filename);
            if (set_result != CURLE_OK) {
                error = (int32_t)set_result;
                goto cleanup;
            }
            char *content_type = copy_bytes((const uint8_t *)part->content_type, part->content_type_len);
            if (content_type == NULL) {
                error = DISCORD_REST_ERR_OUT_OF_MEMORY;
                goto cleanup;
            }
            set_result = curl_mime_type(mp, content_type);
            free(content_type);
            if (set_result != CURLE_OK) {
                error = (int32_t)set_result;
                goto cleanup;
            }
        }
        const char *payload = part->data_len > 0 ? (const char *)part->data : "";
        set_result = curl_mime_data(mp, payload, part->data_len);
        if (set_result != CURLE_OK) {
            error = (int32_t)set_result;
            goto cleanup;
        }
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
    DISCORD_REST_SETOPT(CURLOPT_HEADERFUNCTION, collect_header);
    DISCORD_REST_SETOPT(CURLOPT_HEADERDATA, &header_buffer);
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
        DISCORD_REST_SETOPT(CURLOPT_POST, 1L);
    } else {
        DISCORD_REST_SETOPT(CURLOPT_CUSTOMREQUEST, is_patch ? "PATCH" : "PUT");
    }
    DISCORD_REST_SETOPT(CURLOPT_MIMEPOST, mime);

#undef DISCORD_REST_SETOPT

    {
        CURLcode perform_result = curl_easy_perform(curl);
        if (header_buffer.too_large) {
            error = DISCORD_REST_ERR_HEADERS_TOO_LARGE;
        } else if (header_buffer.allocation_failed) {
            error = DISCORD_REST_ERR_OUT_OF_MEMORY;
        } else if (buffer.too_large) {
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
        result->headers = header_buffer.entries;
        result->header_count = header_buffer.count;
        header_buffer.entries = NULL;
        header_buffer.count = 0;
        header_buffer.capacity = 0;
    }
    result->error = error;
    if (curl != NULL) {
        curl_easy_cleanup(curl);
    }
    if (mime != NULL) {
        curl_mime_free(mime);
    }
    if (headers != NULL) {
        curl_slist_free_all(headers);
    }
    free(url_text);
    free(buffer.body);
    free_header_buffer(&header_buffer);
    return result;
}
