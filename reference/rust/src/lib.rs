//! Test-only equation reference. No C FFI, external crates or production claims.
#![forbid(unsafe_code)]
mod constants;
use constants::{IV, RC};

pub const MAX_INPUT: usize = 1 << 24;
type State = [u8; 48];

#[derive(Debug, PartialEq, Eq)]
pub enum Error { Length, Authentication }

fn transform(state: &mut State, rounds: usize) {
    let mut lanes = [0u64; 6];
    for (lane, bytes) in lanes.iter_mut().zip(state.chunks_exact(8)) {
        *lane = u64::from_le_bytes(bytes.try_into().expect("eight-byte chunk"));
    }
    for (r, constants) in RC.iter().enumerate().take(rounds) {
        // Deliberately use the normative loop instead of the fixed-round C expansion.
        for i in [0usize, 2, 4, 1, 3, 5] {
            let a = lanes[(i + 1) % 6];
            let b = lanes[(i + 3) % 6];
            let alpha = ((7 * i + 3 * r) % 63 + 1) as u32;
            let beta = ((13 * i + 5 * r) % 63 + 1) as u32;
            lanes[i] ^= a.rotate_left(alpha) ^ b.rotate_left(beta)
                ^ (a & b.rotate_left(11)) ^ a.wrapping_add(b);
        }
        lanes[0] ^= constants[0];
        lanes[3] ^= constants[1];
        let before = lanes;
        for (i, (source, rotation)) in [(2, 1), (5, 7), (1, 19), (4, 31), (0, 43), (3, 57)]
            .into_iter().enumerate() {
            lanes[i] = before[source].rotate_left(rotation);
        }
    }
    for (bytes, lane) in state.chunks_exact_mut(8).zip(lanes) {
        bytes.copy_from_slice(&lane.to_le_bytes());
    }
}

pub fn permute(input: &[u8], rounds: usize) -> Result<State, Error> {
    if input.len() != 48 || !matches!(rounds, 12 | 16) { return Err(Error::Length); }
    let mut state: State = input.try_into().map_err(|_| Error::Length)?;
    transform(&mut state, rounds);
    Ok(state)
}

fn validate(key: &[u8], nonce: &[u8], ad: &[u8], data: &[u8]) -> Result<(), Error> {
    if key.len() != 16 || nonce.len() != 16 || ad.len() > MAX_INPUT || data.len() > MAX_INPUT {
        Err(Error::Length)
    } else { Ok(()) }
}

fn initialize(key: &[u8], nonce: &[u8]) -> State {
    let mut state = [0u8; 48];
    state[..16].copy_from_slice(nonce);
    state[16..32].copy_from_slice(key);
    state[32..].copy_from_slice(&IV);
    transform(&mut state, 16);
    for (value, secret) in state[16..32].iter_mut().zip(key) { *value ^= secret; }
    state
}

fn absorb(state: &mut State, ad: &[u8]) {
    let mut blocks = ad.chunks_exact(16);
    for block in &mut blocks {
        for (value, input) in state[..16].iter_mut().zip(block) { *value ^= input; }
        state[47] ^= 0x11;
        transform(state, 12);
    }
    let tail = blocks.remainder();
    for (value, input) in state.iter_mut().zip(tail) { *value ^= input; }
    state[tail.len()] ^= 0x80;
    state[47] ^= 0x12;
    transform(state, 12);
}

fn message(state: &mut State, data: &[u8], decrypting: bool) -> Vec<u8> {
    let mut output = Vec::with_capacity(data.len());
    let mut offset = 0;
    while data.len() - offset >= 16 {
        for (j, input) in data[offset..offset + 16].iter().enumerate() {
            let value = *input ^ state[j];
            output.push(value);
            state[j] = if decrypting { *input } else { value };
        }
        state[47] ^= 0x21;
        transform(state, 12);
        offset += 16;
    }
    let tail = &data[offset..];
    for (j, input) in tail.iter().enumerate() {
        let value = *input ^ state[j];
        output.push(value);
        state[j] = if decrypting { *input } else { value };
    }
    state[tail.len()] ^= 0x80;
    state[47] ^= 0x22;
    transform(state, 12);
    output
}

fn finalize(state: &mut State, key: &[u8]) -> [u8; 16] {
    for (value, secret) in state[16..32].iter_mut().zip(key) { *value ^= secret; }
    state[47] ^= 0x31;
    transform(state, 16);
    std::array::from_fn(|j| state[j] ^ key[j])
}

pub fn encrypt(key: &[u8], nonce: &[u8], ad: &[u8], plaintext: &[u8])
    -> Result<(Vec<u8>, [u8; 16]), Error> {
    validate(key, nonce, ad, plaintext)?;
    let mut state = initialize(key, nonce);
    absorb(&mut state, ad);
    let ciphertext = message(&mut state, plaintext, false);
    let tag = finalize(&mut state, key);
    Ok((ciphertext, tag))
}

pub fn decrypt(key: &[u8], nonce: &[u8], ad: &[u8], ciphertext: &[u8], tag: &[u8])
    -> Result<Vec<u8>, Error> {
    validate(key, nonce, ad, ciphertext)?;
    if tag.len() != 16 { return Err(Error::Length); }
    let mut state = initialize(key, nonce);
    absorb(&mut state, ad);
    let plaintext = message(&mut state, ciphertext, true);
    let expected = finalize(&mut state, key);
    let difference = tag.iter().zip(expected).fold(0u8, |v, (a, b)| v | (a ^ b));
    if difference != 0 { Err(Error::Authentication) } else { Ok(plaintext) }
}

#[cfg(test)]
mod tests {
    use super::*;
    fn hex(text: &str) -> Vec<u8> {
        text.as_bytes().chunks_exact(2).map(|p|
            u8::from_str_radix(std::str::from_utf8(p).unwrap(), 16).unwrap()).collect()
    }
    #[test]
    fn permutation_known_answers() {
        assert_eq!(permute(&[0; 48], 12).unwrap().to_vec(), hex("f98e26352d066afa483b96a5fad30f0963895e163d529708102e9e8728393b8bb113373987dbf0066981e2fb0ffc2630"));
        assert_eq!(permute(&[0; 48], 16).unwrap().to_vec(), hex("59e853991a8c3b868074ee51104a750d54ca24a15315468d72233a7ed2126b5110b0ef086692e1cc7ba01d0648b15c8f"));
    }
    #[test]
    fn aead_fixed_answers() {
        let key = hex("f38f855b4280efb6c827a2361a03979e");
        let (c, t) = encrypt(&key, &[0; 16], &[], &[]).unwrap();
        assert!(c.is_empty()); assert_eq!(t.to_vec(), hex("7c7d20f684fe8f6d80ae7d20c78cc3cf"));
        let nonce: Vec<_> = (0..16).collect();
        let data: Vec<_> = (0..17).collect();
        let (c, t) = encrypt(&[0; 16], &nonce, &data, &data).unwrap();
        assert_eq!(c, hex("d9284e96da9b49763c268a2abc39abf2c0"));
        assert_eq!(t.to_vec(), hex("c1157d9abecbade2ca62f2611adc0c4a"));
        assert_eq!(decrypt(&[0; 16], &nonce, &data, &c, &t).unwrap(), data);
    }
    #[test]
    fn boundary_feedback_and_full_tag_rejection() {
        for n in [0usize, 1, 7, 8, 15, 16, 17, 31, 32, 33, 63, 64, 65, 127, 128, 129,
                  255, 256, 257, 1023, 1024, 1025] {
            let p: Vec<_> = (0..n).map(|i| i as u8).collect();
            let (c, t) = encrypt(&[4; 16], &[5; 16], &p, &p).unwrap();
            assert_eq!(decrypt(&[4; 16], &[5; 16], &p, &c, &t).unwrap(), p);
            for j in 0..16 { let mut bad = t; bad[j] ^= 1;
                assert_eq!(decrypt(&[4; 16], &[5; 16], &p, &c, &bad), Err(Error::Authentication)); }
        }
    }
    #[test]
    fn rejects_wrong_lengths_and_rounds() {
        assert_eq!(permute(&[0; 47], 12), Err(Error::Length));
        assert_eq!(permute(&[0; 48], 13), Err(Error::Length));
        assert_eq!(encrypt(&[0; 15], &[0; 16], &[], &[]), Err(Error::Length));
        assert_eq!(encrypt(&[0; 16], &[0; 15], &[], &[]), Err(Error::Length));
        assert_eq!(decrypt(&[0; 16], &[0; 16], &[], &[], &[0; 15]), Err(Error::Length));
        let oversized = vec![0u8; MAX_INPUT + 1];
        assert_eq!(encrypt(&[0; 16], &[0; 16], &oversized, &[]), Err(Error::Length));
        assert_eq!(encrypt(&[0; 16], &[0; 16], &[], &oversized), Err(Error::Length));
    }
}
