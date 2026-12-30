"""Derive literal reference constants from the normative SHAKE domains."""
import argparse
import hashlib
from pathlib import Path


def generated():
    rows = []
    for r in range(16):
        values = [int.from_bytes(hashlib.shake_256(
            f'cw-p384/round-{r}/lane-{lane}'.encode('ascii')).digest(8), 'little')
                  for lane in (0, 3)]
        rows.append('    [' + ', '.join(f'0x{v:016x}' for v in values) + '],')
    iv = hashlib.shake_256(b'CrossWeave/IV').digest(16)
    return ('// Literal values of the normative SHAKE256 domains; no C input.\n'
            'pub const RC: [[u64; 2]; 16] = [\n' + '\n'.join(rows) + '\n];\n'
            'pub const IV: [u8; 16] = [' + ', '.join(f'0x{v:02x}' for v in iv) + '];\n')


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--write', action='store_true')
    args = ap.parse_args()
    p = Path(__file__).with_name('src') / 'constants.rs'
    if args.write:
        p.write_text(generated())
    else:
        assert p.read_text() == generated(), 'Rust constants differ from normative SHAKE derivation'
    print('Rust normative constants: 272 bytes checked')
