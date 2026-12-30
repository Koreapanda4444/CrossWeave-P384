//! One bounded binary test record per process. See README.md.
#![forbid(unsafe_code)]
use std::io::{self, Read, Write};
use crossweave_reference::{decrypt, encrypt, permute, Error, MAX_INPUT};

fn evaluate(packet: &[u8]) -> Result<Vec<u8>, Error> {
    let op = *packet.first().ok_or(Error::Length)?;
    if op <= 1 { return permute(&packet[1..], if op == 0 { 12 } else { 16 }).map(|s| s.to_vec()); }
    if !matches!(op, 2 | 3) || packet.len() < 49 { return Err(Error::Length); }
    let a = u64::from_le_bytes(packet[33..41].try_into().unwrap());
    let m = u64::from_le_bytes(packet[41..49].try_into().unwrap());
    if a > MAX_INPUT as u64 || m > MAX_INPUT as u64 { return Err(Error::Length); }
    let (a, m) = (a as usize, m as usize);
    if packet.len() != 49 + a + m + if op == 3 { 16 } else { 0 } { return Err(Error::Length); }
    let (key, nonce, ad, data) = (&packet[1..17], &packet[17..33], &packet[49..49+a], &packet[49+a..49+a+m]);
    if op == 2 {
        let (mut c, t) = encrypt(key, nonce, ad, data)?;
        c.extend_from_slice(&t); Ok(c)
    } else { decrypt(key, nonce, ad, data, &packet[49+a+m..]) }
}

fn main() {
    let mut packet = Vec::new();
    if io::stdin().take((2 * MAX_INPUT + 66) as u64).read_to_end(&mut packet).is_err() {
        std::process::exit(3);
    }
    match evaluate(&packet) {
        Ok(output) => if io::stdout().write_all(&output).is_err() { std::process::exit(3); },
        Err(Error::Length) => std::process::exit(2),
        Err(Error::Authentication) => std::process::exit(7),
    }
}
