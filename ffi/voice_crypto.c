#include <openssl/evp.h>
#include <openssl/rand.h>
#include <sodium.h>
#include <stdint.h>
#include <string.h>

#define VC_OK 0
#define VC_ERR_INVALID_ARGUMENT -1
#define VC_ERR_ENCRYPT -2
#define VC_ERR_DECRYPT -3
#define VC_ERR_RANDOM -4
#define VC_ERR_BUFFER_TOO_SMALL -5

static int valid_slice(const uint8_t *ptr, size_t len) {
    if (len == 0) return 1;
    return ptr != NULL;
}

int32_t discord_voice_random_bytes(uint8_t *out, size_t out_len) {
    if (!valid_slice(out, out_len)) return VC_ERR_INVALID_ARGUMENT;
    if (out_len == 0) return VC_OK;
    if (RAND_bytes(out, (int)out_len) != 1) return VC_ERR_RANDOM;
    return VC_OK;
}

/* AES-256-GCM. out must have room for plaintext_len + 16 (tag). out_len receives written bytes. */
int32_t discord_voice_aes256_gcm_encrypt(
    const uint8_t *key, size_t key_len,
    const uint8_t *nonce, size_t nonce_len,
    const uint8_t *aad, size_t aad_len,
    const uint8_t *plaintext, size_t plaintext_len,
    uint8_t *out, size_t out_cap, size_t *out_len
) {
    if (key == NULL || key_len != 32) return VC_ERR_INVALID_ARGUMENT;
    if (nonce == NULL || nonce_len != 12) return VC_ERR_INVALID_ARGUMENT;
    if (!valid_slice(aad, aad_len) || !valid_slice(plaintext, plaintext_len) || out == NULL || out_len == NULL) return VC_ERR_INVALID_ARGUMENT;
    if (out_cap < plaintext_len + 16) return VC_ERR_BUFFER_TOO_SMALL;

    EVP_CIPHER_CTX *ctx = EVP_CIPHER_CTX_new();
    if (ctx == NULL) return VC_ERR_ENCRYPT;
    int len = 0;
    int total = 0;
    int ok = 1;

    ok = ok && EVP_EncryptInit_ex(ctx, EVP_aes_256_gcm(), NULL, NULL, NULL) == 1;
    ok = ok && EVP_CIPHER_CTX_ctrl(ctx, EVP_CTRL_GCM_SET_IVLEN, (int)nonce_len, NULL) == 1;
    ok = ok && EVP_EncryptInit_ex(ctx, NULL, NULL, key, nonce) == 1;
    if (ok && aad_len > 0) {
        ok = ok && EVP_EncryptUpdate(ctx, NULL, &len, aad, (int)aad_len) == 1;
    }
    if (ok && plaintext_len > 0) {
        ok = ok && EVP_EncryptUpdate(ctx, out, &len, plaintext, (int)plaintext_len) == 1;
        total += len;
    }
    if (ok) {
        ok = ok && EVP_EncryptFinal_ex(ctx, out + total, &len) == 1;
        total += len;
    }
    if (ok) {
        ok = ok && EVP_CIPHER_CTX_ctrl(ctx, EVP_CTRL_GCM_GET_TAG, 16, out + total) == 1;
        total += 16;
    }
    EVP_CIPHER_CTX_free(ctx);
    if (!ok) return VC_ERR_ENCRYPT;
    *out_len = (size_t)total;
    return VC_OK;
}

int32_t discord_voice_aes256_gcm_decrypt(
    const uint8_t *key, size_t key_len,
    const uint8_t *nonce, size_t nonce_len,
    const uint8_t *aad, size_t aad_len,
    const uint8_t *ciphertext, size_t ciphertext_len,
    uint8_t *out, size_t out_cap, size_t *out_len
) {
    if (key == NULL || key_len != 32) return VC_ERR_INVALID_ARGUMENT;
    if (nonce == NULL || nonce_len != 12) return VC_ERR_INVALID_ARGUMENT;
    if (!valid_slice(aad, aad_len) || !valid_slice(ciphertext, ciphertext_len) || out == NULL || out_len == NULL) return VC_ERR_INVALID_ARGUMENT;
    if (ciphertext_len < 16) return VC_ERR_INVALID_ARGUMENT;
    size_t plain_len = ciphertext_len - 16;
    if (out_cap < plain_len) return VC_ERR_BUFFER_TOO_SMALL;

    EVP_CIPHER_CTX *ctx = EVP_CIPHER_CTX_new();
    if (ctx == NULL) return VC_ERR_DECRYPT;
    int len = 0;
    int total = 0;
    int ok = 1;

    ok = ok && EVP_DecryptInit_ex(ctx, EVP_aes_256_gcm(), NULL, NULL, NULL) == 1;
    ok = ok && EVP_CIPHER_CTX_ctrl(ctx, EVP_CTRL_GCM_SET_IVLEN, (int)nonce_len, NULL) == 1;
    ok = ok && EVP_DecryptInit_ex(ctx, NULL, NULL, key, nonce) == 1;
    if (ok && aad_len > 0) {
        ok = ok && EVP_DecryptUpdate(ctx, NULL, &len, aad, (int)aad_len) == 1;
    }
    if (ok && plain_len > 0) {
        ok = ok && EVP_DecryptUpdate(ctx, out, &len, ciphertext, (int)plain_len) == 1;
        total += len;
    }
    if (ok) {
        ok = ok && EVP_CIPHER_CTX_ctrl(ctx, EVP_CTRL_GCM_SET_TAG, 16, (void *)(ciphertext + plain_len)) == 1;
    }
    if (ok) {
        ok = ok && EVP_DecryptFinal_ex(ctx, out + total, &len) == 1;
        total += len;
    }
    EVP_CIPHER_CTX_free(ctx);
    if (!ok) return VC_ERR_DECRYPT;
    *out_len = (size_t)total;
    return VC_OK;
}


static void ensure_sodium_init(void) {
    static int initialized = 0;
    if (!initialized) {
        if (sodium_init() >= 0) {
            initialized = 1;
        }
    }
}

int32_t discord_voice_xchacha20_poly1305_encrypt(
    const uint8_t *key, size_t key_len,
    const uint8_t *nonce, size_t nonce_len,
    const uint8_t *aad, size_t aad_len,
    const uint8_t *plaintext, size_t plaintext_len,
    uint8_t *out, size_t out_cap, size_t *out_len
) {
    ensure_sodium_init();
    if (key == NULL || key_len != crypto_aead_xchacha20poly1305_ietf_KEYBYTES) return VC_ERR_INVALID_ARGUMENT;
    if (nonce == NULL || nonce_len != crypto_aead_xchacha20poly1305_ietf_NPUBBYTES) return VC_ERR_INVALID_ARGUMENT;
    if (!valid_slice(aad, aad_len) || !valid_slice(plaintext, plaintext_len) || out == NULL || out_len == NULL) return VC_ERR_INVALID_ARGUMENT;
    if (out_cap < plaintext_len + crypto_aead_xchacha20poly1305_ietf_ABYTES) return VC_ERR_BUFFER_TOO_SMALL;
    unsigned long long clen = 0;
    int rc = crypto_aead_xchacha20poly1305_ietf_encrypt(
        out, &clen,
        plaintext, (unsigned long long)plaintext_len,
        aad, (unsigned long long)aad_len,
        NULL,
        nonce,
        key
    );
    if (rc != 0) return VC_ERR_ENCRYPT;
    *out_len = (size_t)clen;
    return VC_OK;
}

int32_t discord_voice_xchacha20_poly1305_decrypt(
    const uint8_t *key, size_t key_len,
    const uint8_t *nonce, size_t nonce_len,
    const uint8_t *aad, size_t aad_len,
    const uint8_t *ciphertext, size_t ciphertext_len,
    uint8_t *out, size_t out_cap, size_t *out_len
) {
    ensure_sodium_init();
    if (key == NULL || key_len != crypto_aead_xchacha20poly1305_ietf_KEYBYTES) return VC_ERR_INVALID_ARGUMENT;
    if (nonce == NULL || nonce_len != crypto_aead_xchacha20poly1305_ietf_NPUBBYTES) return VC_ERR_INVALID_ARGUMENT;
    if (!valid_slice(aad, aad_len) || !valid_slice(ciphertext, ciphertext_len) || out == NULL || out_len == NULL) return VC_ERR_INVALID_ARGUMENT;
    if (out_cap < ciphertext_len) return VC_ERR_BUFFER_TOO_SMALL;
    unsigned long long mlen = 0;
    int rc = crypto_aead_xchacha20poly1305_ietf_decrypt(
        out, &mlen,
        NULL,
        ciphertext, (unsigned long long)ciphertext_len,
        aad, (unsigned long long)aad_len,
        nonce,
        key
    );
    if (rc != 0) return VC_ERR_DECRYPT;
    *out_len = (size_t)mlen;
    return VC_OK;
}


int32_t discord_voice_xsalsa20_poly1305_encrypt(
    const uint8_t *key, size_t key_len,
    const uint8_t *nonce, size_t nonce_len,
    const uint8_t *plaintext, size_t plaintext_len,
    uint8_t *out, size_t out_cap, size_t *out_len
) {
    ensure_sodium_init();
    if (key == NULL || key_len != crypto_secretbox_KEYBYTES) return VC_ERR_INVALID_ARGUMENT;
    if (nonce == NULL || nonce_len != crypto_secretbox_NONCEBYTES) return VC_ERR_INVALID_ARGUMENT;
    if (!valid_slice(plaintext, plaintext_len) || out == NULL || out_len == NULL) return VC_ERR_INVALID_ARGUMENT;
    if (out_cap < plaintext_len + crypto_secretbox_MACBYTES) return VC_ERR_BUFFER_TOO_SMALL;
    int rc = crypto_secretbox_easy(out, plaintext, (unsigned long long)plaintext_len, nonce, key);
    if (rc != 0) return VC_ERR_ENCRYPT;
    *out_len = plaintext_len + crypto_secretbox_MACBYTES;
    return VC_OK;
}

int32_t discord_voice_xsalsa20_poly1305_decrypt(
    const uint8_t *key, size_t key_len,
    const uint8_t *nonce, size_t nonce_len,
    const uint8_t *ciphertext, size_t ciphertext_len,
    uint8_t *out, size_t out_cap, size_t *out_len
) {
    ensure_sodium_init();
    if (key == NULL || key_len != crypto_secretbox_KEYBYTES) return VC_ERR_INVALID_ARGUMENT;
    if (nonce == NULL || nonce_len != crypto_secretbox_NONCEBYTES) return VC_ERR_INVALID_ARGUMENT;
    if (!valid_slice(ciphertext, ciphertext_len) || out == NULL || out_len == NULL) return VC_ERR_INVALID_ARGUMENT;
    if (ciphertext_len < crypto_secretbox_MACBYTES) return VC_ERR_INVALID_ARGUMENT;
    size_t mlen = ciphertext_len - crypto_secretbox_MACBYTES;
    if (out_cap < mlen) return VC_ERR_BUFFER_TOO_SMALL;
    int rc = crypto_secretbox_open_easy(out, ciphertext, (unsigned long long)ciphertext_len, nonce, key);
    if (rc != 0) return VC_ERR_DECRYPT;
    *out_len = mlen;
    return VC_OK;
}
