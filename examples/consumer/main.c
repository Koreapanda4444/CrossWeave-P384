#include <crossweave.h>
#include <string.h>

int main(void) {
    const uint8_t state[48] = {0};
    /* Fixed zero-state P12 KAT from tests/vectors.json. */
    const uint8_t p12[48] = {
        0xf9,0x8e,0x26,0x35,0x2d,0x06,0x6a,0xfa,0x48,0x3b,0x96,0xa5,
        0xfa,0xd3,0x0f,0x09,0x63,0x89,0x5e,0x16,0x3d,0x52,0x97,0x08,
        0x10,0x2e,0x9e,0x87,0x28,0x39,0x3b,0x8b,0xb1,0x13,0x37,0x39,
        0x87,0xdb,0xf0,0x06,0x69,0x81,0xe2,0xfb,0x0f,0xfc,0x26,0x30
    };
    const uint8_t key[16] = {0};
    uint8_t nonce[16], input[17], output[17], recovered[17], tag[16], permuted[48];
    const uint8_t ciphertext[17] = {
        0xd9,0x28,0x4e,0x96,0xda,0x9b,0x49,0x76,0x3c,
        0x26,0x8a,0x2a,0xbc,0x39,0xab,0xf2,0xc0
    };
    const uint8_t expected_tag[16] = {
        0xc1,0x15,0x7d,0x9a,0xbe,0xcb,0xad,0xe2,
        0xca,0x62,0xf2,0x61,0x1a,0xdc,0x0c,0x4a
    };
    for (size_t i = 0; i < sizeof(nonce); ++i) nonce[i] = (uint8_t)i;
    for (size_t i = 0; i < sizeof(input); ++i) input[i] = (uint8_t)i;
    if (crossweave_p384_12(permuted, sizeof(permuted), state, sizeof(state)) != CROSSWEAVE_OK ||
        memcmp(permuted, p12, sizeof(p12)) != 0) return 1;
    if (crossweave_encrypt(output, sizeof(output), tag, sizeof(tag), input, sizeof(input),
            input, sizeof(input), nonce, sizeof(nonce), key, sizeof(key)) != CROSSWEAVE_OK ||
        memcmp(output, ciphertext, sizeof(output)) != 0 ||
        memcmp(tag, expected_tag, sizeof(tag)) != 0) return 2;
    if (crossweave_decrypt(recovered, sizeof(recovered), output, sizeof(output), tag, sizeof(tag),
            input, sizeof(input), nonce, sizeof(nonce), key, sizeof(key)) != CROSSWEAVE_OK ||
        memcmp(recovered, input, sizeof(input)) != 0) return 3;
    tag[0] ^= 1;
    memset(recovered, 0xa5, sizeof(recovered));
    if (crossweave_decrypt(recovered, sizeof(recovered), output, sizeof(output), tag, sizeof(tag),
            input, sizeof(input), nonce, sizeof(nonce), key, sizeof(key)) != CROSSWEAVE_EAUTH) return 4;
    for (size_t i = 0; i < sizeof(recovered); ++i)
        if (recovered[i] != 0xa5) return 5;
    return 0;
}
