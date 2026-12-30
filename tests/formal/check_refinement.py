"""Bind a restricted, reviewed production C subset to checked Lean arithmetic.

This is a source bridge, not a C parser or a proof of the compiler/memory model.
Unrecognized control flow is rejected rather than silently translated.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[2]
ORDER = [0, 2, 4, 1, 3, 5]

def compact(text):
    return re.sub(r'\s+', '', text)

def body(source, name):
    match = re.search(r'\b' + re.escape(name) + r'\([^;{}]*\)\s*\{', source)
    assert match is not None, name
    start, depth = match.end(), 1
    for end in range(start, len(source)):
        depth += (source[end] == '{') - (source[end] == '}')
        if depth == 0:
            return source[start:end]
    raise AssertionError('unbalanced C body: ' + name)

def extract(source):
    fixed = compact(body(source, 'fixed_updates'))
    cases = re.findall(r'case(\d+):\{([^{}]*)\}', fixed)
    assert [int(n) for n, _ in cases] == list(range(16))
    remainder = re.sub(r'case\d+:\{[^{}]*\}', '', fixed)
    assert remainder == 'switch(r){default:cw_updates(s,r);return;}'
    expression = re.compile(r's\[(\d)\]\^=cw_rol\(s\[(\d)\],(\d+)\)\^cw_rol\(s\[(\d)\],(\d+)\)\^\(s\[(\d)\]&cw_rol\(s\[(\d)\],11\)\)\^\(s\[(\d)\]\+s\[(\d)\]\);')
    rows = []
    for round_index, updates in cases:
        statements = expression.findall(updates)
        assert expression.sub('', updates) == 'return;'
        assert [int(row[0]) for row in statements] == ORDER
        for values in statements:
            i, a, alpha, b, beta, aa, bb, aaa, bbb = map(int, values)
            assert a == aa == aaa == (i + 1) % 6
            assert b == bb == bbb == (i + 3) % 6
            assert 0 <= alpha < 64 and 0 <= beta < 64
            rows.append(dict(r=int(round_index), i=i, a=a, b=b, alpha=alpha, beta=beta))
    pipeline = '''
      uint64_t s[6];
      for(unsigned i=0;i<6;++i) s[i]=cw_load64(bytes+8u*i);
      for(unsigned r=0;r<rounds;++r) {
        uint64_t t[6];
        fixed_updates(s,r);s[0]^=cw_rc[r][0];s[3]^=cw_rc[r][1];
        t[0]=cw_rol(s[2],1);t[1]=cw_rol(s[5],7);t[2]=cw_rol(s[1],19);
        t[3]=cw_rol(s[4],31);t[4]=cw_rol(s[0],43);t[5]=cw_rol(s[3],57);
        for(unsigned i=0;i<6;++i)s[i]=t[i];
        cw_clean(t,sizeof t);
      }
      for(unsigned i=0;i<6;++i) cw_store64(bytes+8u*i,s[i]);
      cw_clean(s,sizeof s);
    '''
    assert compact(body(source, 'cw_permute')) == compact(pipeline), 'reviewed round pipeline changed'
    for count in (12, 16):
        assert compact(body(source, 'crossweave_p384_' + str(count))) == f'returnfixed_permutation(out,cap,in,len,{count});'
    return rows

def lean_source(rows):
    lines = ['import CrossWeave.Permutation', '',
             '/- Generated from the restricted production C expressions. -/',
             'namespace CrossWeave.Refinement', 'open CrossWeave', '']
    for row in rows:
        r, i, alpha, beta = (row[k] for k in ('r', 'i', 'alpha', 'beta'))
        lines.extend([f'theorem fixed_{r}_{i} (a b : Word) :',
          f'    a.rotateLeft {alpha} ^^^ b.rotateLeft {beta} ^^^',
          f'      (a &&& b.rotateLeft 11) ^^^ (a + b) = localF a b {r} {i} := by rfl', ''])
    lines.append('end CrossWeave.Refinement')
    return '\n'.join(lines) + '\n'

def verify_constants():
    for r in range(16):
        for lane in (0, 3):
            label = f'cw-p384/round-{r}/lane-{lane}'.encode('ascii')
            yield int.from_bytes(hashlib.shake_256(label).digest(8), 'little')

def check_constants():
    c = (ROOT / 'src/crossweave_constants.c').read_text()
    expected = list(verify_constants())
    assert [int(x, 16) for x in re.findall(r'UINT64_C\((0x[0-9a-f]+)\)', c)] == expected
    spec = (ROOT / 'proofs/CrossWeave/Spec.lean').read_text()
    section = spec.split('def roundConstants', 1)[1].split('def addConstants', 1)[0]
    assert [int(x, 16) for x in re.findall(r'0x[0-9a-f]+', section)] == expected
    iv = hashlib.shake_256(b'CrossWeave/IV').digest(16)
    c_iv = c.split('cw_iv[16]', 1)[1]
    lean_iv = spec.split('def initialVector', 1)[1].split('def initializeState', 1)[0]
    assert bytes(int(x, 16) for x in re.findall(r'0x[0-9a-f]+', c_iv)) == iv
    assert bytes(int(x, 16) for x in re.findall(r'0x[0-9a-f]+', lean_iv)) == iv
    return 272

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    production = ROOT / 'src/crossweave_p384.c'
    source = production.read_text()
    rows = extract(source)
    text = lean_source(rows)
    target = ROOT / 'proofs/CrossWeave/Refinement.lean'
    if args.write:
        target.write_text(text)
    assert target.read_text() == text, 'production arithmetic differs from checked Lean declarations'
    constants = check_constants()
    changed_alpha = source.replace('cw_rol(s[1],1)', 'cw_rol(s[1],2)', 1)
    assert changed_alpha != source and lean_source(extract(changed_alpha)) != text
    for before, after in [('s[0] ^= cw_rol', 's[1] ^= cw_rol'), ('cw_store64(bytes+8u*i,s[i])', 'cw_store64(bytes+8u*i,s[0])')]:
        mutated = source.replace(before, after, 1)
        assert mutated != source
        try:
            extract(mutated)
        except AssertionError:
            pass
        else:
            raise AssertionError('invalid C bridge accepted')
    print(json.dumps(dict(status='passed', scalar_equivalences=len(rows), constant_bytes=constants,
          production_sha256=hashlib.sha256(production.read_bytes()).hexdigest(),
          checked_lean_sha256=hashlib.sha256(target.read_bytes()).hexdigest(),
          source_binding_negatives=3, pipeline='reviewed exact source shape',
          scope='all64bit arithmetic inputs for96 expressions; memory/compiler excluded'), sort_keys=True))

if __name__ == '__main__':
    main()
