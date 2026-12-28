#include <openssl/evp.h>
#include <openssl/rand.h>
#include <openssl/hmac.h>
#include <sodium.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>

#define VC_OK 0
#define VC_ERR_INVALID_ARGUMENT -1
#define VC_ERR_ENCRYPT -2
#define VC_ERR_DECRYPT -3
#define VC_ERR_RANDOM -4
#define VC_ERR_BUFFER_TOO_SMALL -5
#define VC_ERR_VERIFY -6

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


/* ---- MLS / DAVE primitives (RFC 9420 key schedule inputs) ---- */

int32_t discord_voice_sha256(const uint8_t *data, size_t data_len, uint8_t *out32) {
    if (out32 == NULL) return VC_ERR_INVALID_ARGUMENT;
    if (!valid_slice(data, data_len)) return VC_ERR_INVALID_ARGUMENT;
    if (EVP_Q_digest(NULL, "SHA256", NULL, data, data_len, out32, NULL) != 1) return VC_ERR_ENCRYPT;
    return VC_OK;
}

int32_t discord_voice_hkdf_extract(const uint8_t *salt, size_t salt_len, const uint8_t *ikm, size_t ikm_len, uint8_t *out32) {
    static const uint8_t zeros[32] = {0};
    if (out32 == NULL || !valid_slice(ikm, ikm_len)) return VC_ERR_INVALID_ARGUMENT;
    const uint8_t *salt_ptr = salt;
    size_t salt_actual = salt_len;
    if (salt == NULL || salt_len == 0) { salt_ptr = zeros; salt_actual = 32; }
    unsigned int olen = 0;
    if (HMAC(EVP_sha256(), salt_ptr, (int)salt_actual, ikm, ikm_len, out32, &olen) == NULL || olen != 32) return VC_ERR_ENCRYPT;
    return VC_OK;
}

int32_t discord_voice_hkdf_expand(const uint8_t *prk, size_t prk_len, const uint8_t *info, size_t info_len, uint8_t *out, size_t out_len) {
    if (prk == NULL || prk_len == 0 || out == NULL || out_len == 0) return VC_ERR_INVALID_ARGUMENT;
    if (!valid_slice(info, info_len)) return VC_ERR_INVALID_ARGUMENT;
    uint8_t prev[32];
    uint8_t block[32];
    size_t prev_len = 0;
    size_t produced = 0;
    uint8_t counter = 1;
    while (produced < out_len) {
        size_t total_len = prev_len + info_len + 1;
        uint8_t *buf = (uint8_t *)malloc(total_len);
        if (buf == NULL) return VC_ERR_ENCRYPT;
        if (prev_len > 0) memcpy(buf, prev, prev_len);
        if (info_len > 0) memcpy(buf + prev_len, info, info_len);
        buf[prev_len + info_len] = counter;
        unsigned int olen = 0;
        uint8_t *rc = HMAC(EVP_sha256(), prk, (int)prk_len, buf, total_len, block, &olen);
        free(buf);
        if (rc == NULL || olen != 32) return VC_ERR_ENCRYPT;
        size_t take = out_len - produced;
        if (take > 32) take = 32;
        memcpy(out + produced, block, take);
        memcpy(prev, block, 32);
        prev_len = 32;
        produced += take;
        counter += 1;
    }
    return VC_OK;
}

int32_t discord_voice_x25519_keypair(uint8_t *pub_out, uint8_t *sec_out) {
    if (pub_out == NULL || sec_out == NULL) return VC_ERR_INVALID_ARGUMENT;
    EVP_PKEY_CTX *ctx = EVP_PKEY_CTX_new_id(EVP_PKEY_X25519, NULL);
    if (ctx == NULL) return VC_ERR_RANDOM;
    EVP_PKEY *pkey = NULL;
    int ok = EVP_PKEY_keygen_init(ctx) > 0 && EVP_PKEY_keygen(ctx, &pkey) > 0 && pkey != NULL;
    EVP_PKEY_CTX_free(ctx);
    if (!ok) return VC_ERR_RANDOM;
    size_t plen = 32;
    size_t slen = 32;
    ok = EVP_PKEY_get_raw_public_key(pkey, pub_out, &plen) == 1
        && EVP_PKEY_get_raw_private_key(pkey, sec_out, &slen) == 1
        && plen == 32 && slen == 32;
    EVP_PKEY_free(pkey);
    return ok ? VC_OK : VC_ERR_RANDOM;
}

int32_t discord_voice_x25519_public(const uint8_t *sec32, uint8_t *pub_out) {
    if (sec32 == NULL || pub_out == NULL) return VC_ERR_INVALID_ARGUMENT;
    EVP_PKEY *mine = EVP_PKEY_new_raw_private_key(EVP_PKEY_X25519, NULL, sec32, 32);
    if (mine == NULL) return VC_ERR_DECRYPT;
    size_t olen = 32;
    int ok = EVP_PKEY_get_raw_public_key(mine, pub_out, &olen) == 1 && olen == 32;
    EVP_PKEY_free(mine);
    return ok ? VC_OK : VC_ERR_DECRYPT;
}

int32_t discord_voice_x25519_shared(const uint8_t *sec32, const uint8_t *pub32, uint8_t *out32) {
    if (sec32 == NULL || pub32 == NULL || out32 == NULL) return VC_ERR_INVALID_ARGUMENT;
    EVP_PKEY *mine = EVP_PKEY_new_raw_private_key(EVP_PKEY_X25519, NULL, sec32, 32);
    EVP_PKEY *peer = EVP_PKEY_new_raw_public_key(EVP_PKEY_X25519, NULL, pub32, 32);
    if (mine == NULL || peer == NULL) {
        if (mine) EVP_PKEY_free(mine);
        if (peer) EVP_PKEY_free(peer);
        return VC_ERR_DECRYPT;
    }
    EVP_PKEY_CTX *ctx = EVP_PKEY_CTX_new(mine, NULL);
    size_t olen = 32;
    int ok = ctx != NULL
        && EVP_PKEY_derive_init(ctx) > 0
        && EVP_PKEY_derive_set_peer(ctx, peer) > 0
        && EVP_PKEY_derive(ctx, out32, &olen) > 0
        && olen == 32;
    if (ctx) EVP_PKEY_CTX_free(ctx);
    EVP_PKEY_free(mine);
    EVP_PKEY_free(peer);
    return ok ? VC_OK : VC_ERR_DECRYPT;
}

/* AES-128-GCM. Encrypt appends the full 16-byte tag. */
int32_t discord_voice_aes128_gcm_encrypt(
    const uint8_t *key, size_t key_len,
    const uint8_t *nonce, size_t nonce_len,
    const uint8_t *aad, size_t aad_len,
    const uint8_t *plaintext, size_t plaintext_len,
    uint8_t *out, size_t out_cap, size_t *out_len
) {
    if (key == NULL || key_len != 16) return VC_ERR_INVALID_ARGUMENT;
    if (nonce == NULL || nonce_len != 12) return VC_ERR_INVALID_ARGUMENT;
    if (out == NULL || out_len == NULL) return VC_ERR_INVALID_ARGUMENT;
    if (aad_len > 0 && aad == NULL) return VC_ERR_INVALID_ARGUMENT;
    if (plaintext_len > 0 && plaintext == NULL) return VC_ERR_INVALID_ARGUMENT;
    if (out_cap < plaintext_len + 16) return VC_ERR_BUFFER_TOO_SMALL;
    EVP_CIPHER_CTX *ctx = EVP_CIPHER_CTX_new();
    if (ctx == NULL) return VC_ERR_ENCRYPT;
    int len = 0;
    int total = 0;
    int ok = 1;
    ok = ok && EVP_EncryptInit_ex(ctx, EVP_aes_128_gcm(), NULL, NULL, NULL) == 1;
    ok = ok && EVP_CIPHER_CTX_ctrl(ctx, EVP_CTRL_GCM_SET_IVLEN, (int)nonce_len, NULL) == 1;
    ok = ok && EVP_EncryptInit_ex(ctx, NULL, NULL, key, nonce) == 1;
    if (ok && aad_len > 0) ok = ok && EVP_EncryptUpdate(ctx, NULL, &len, aad, (int)aad_len) == 1;
    if (ok && plaintext_len > 0) { ok = ok && EVP_EncryptUpdate(ctx, out, &len, plaintext, (int)plaintext_len) == 1; total += len; }
    if (ok) { ok = ok && EVP_EncryptFinal_ex(ctx, out + total, &len) == 1; total += len; }
    if (ok) { ok = ok && EVP_CIPHER_CTX_ctrl(ctx, EVP_CTRL_GCM_GET_TAG, 16, out + total) == 1; total += 16; }
    EVP_CIPHER_CTX_free(ctx);
    if (!ok) return VC_ERR_ENCRYPT;
    *out_len = (size_t)total;
    return VC_OK;
}

/* AES-128-GCM decrypt with an explicit tag (supports DAVE 8-byte truncated tags). */
int32_t discord_voice_aes128_gcm_decrypt(
    const uint8_t *key, size_t key_len,
    const uint8_t *nonce, size_t nonce_len,
    const uint8_t *aad, size_t aad_len,
    const uint8_t *ciphertext, size_t ciphertext_len,
    const uint8_t *tag, size_t tag_len,
    uint8_t *out, size_t out_cap, size_t *out_len
) {
    if (key == NULL || key_len != 16) return VC_ERR_INVALID_ARGUMENT;
    if (nonce == NULL || nonce_len != 12) return VC_ERR_INVALID_ARGUMENT;
    if (tag == NULL || tag_len < 4 || tag_len > 16) return VC_ERR_INVALID_ARGUMENT;
    if (out == NULL || out_len == NULL) return VC_ERR_INVALID_ARGUMENT;
    if (aad_len > 0 && aad == NULL) return VC_ERR_INVALID_ARGUMENT;
    if (ciphertext_len > 0 && ciphertext == NULL) return VC_ERR_INVALID_ARGUMENT;
    if (out_cap < ciphertext_len) return VC_ERR_BUFFER_TOO_SMALL;
    EVP_CIPHER_CTX *ctx = EVP_CIPHER_CTX_new();
    if (ctx == NULL) return VC_ERR_DECRYPT;
    int len = 0;
    int total = 0;
    int ok = 1;
    ok = ok && EVP_DecryptInit_ex(ctx, EVP_aes_128_gcm(), NULL, NULL, NULL) == 1;
    ok = ok && EVP_CIPHER_CTX_ctrl(ctx, EVP_CTRL_GCM_SET_IVLEN, (int)nonce_len, NULL) == 1;
    ok = ok && EVP_DecryptInit_ex(ctx, NULL, NULL, key, nonce) == 1;
    if (ok && aad_len > 0) ok = ok && EVP_DecryptUpdate(ctx, NULL, &len, aad, (int)aad_len) == 1;
    if (ok && ciphertext_len > 0) { ok = ok && EVP_DecryptUpdate(ctx, out, &len, ciphertext, (int)ciphertext_len) == 1; total += len; }
    if (ok) ok = ok && EVP_CIPHER_CTX_ctrl(ctx, EVP_CTRL_GCM_SET_TAG, (int)tag_len, (void *)tag) == 1;
    if (ok) { ok = ok && EVP_DecryptFinal_ex(ctx, out + total, &len) == 1; total += len; }
    EVP_CIPHER_CTX_free(ctx);
    if (!ok) return VC_ERR_DECRYPT;
    *out_len = (size_t)total;
    return VC_OK;
}

int32_t discord_voice_ed25519_keypair(uint8_t *pub_out, uint8_t *sec_out) {
    ensure_sodium_init();
    if (pub_out == NULL || sec_out == NULL) return VC_ERR_INVALID_ARGUMENT;
    if (crypto_sign_keypair(pub_out, sec_out) != 0) return VC_ERR_RANDOM;
    return VC_OK;
}

int32_t discord_voice_ed25519_sign(const uint8_t *sec64, const uint8_t *msg, size_t msg_len, uint8_t *sig_out) {
    ensure_sodium_init();
    if (sec64 == NULL || sig_out == NULL || !valid_slice(msg, msg_len)) return VC_ERR_INVALID_ARGUMENT;
    unsigned long long sig_len = 0;
    if (crypto_sign_detached(sig_out, &sig_len, msg, (unsigned long long)msg_len, sec64) != 0 || sig_len != 64) return VC_ERR_ENCRYPT;
    return VC_OK;
}

int32_t discord_voice_ed25519_verify(const uint8_t *pub32, const uint8_t *msg, size_t msg_len, const uint8_t *sig64) {
    ensure_sodium_init();
    if (pub32 == NULL || sig64 == NULL || !valid_slice(msg, msg_len)) return VC_ERR_INVALID_ARGUMENT;
    if (crypto_sign_verify_detached(sig64, msg, (unsigned long long)msg_len, pub32) != 0) return VC_ERR_VERIFY;
    return VC_OK;
}
