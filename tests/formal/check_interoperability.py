"""Deterministic functional interoperability; no cryptanalytic experiments."""
import argparse
import functools
import hashlib
import importlib.util
import json
from pathlib import Path
import struct
import sys
import time
from check_rust import invoke, packet

ROOT = Path(__file__).resolve().parents[2]
LENGTHS = [0,1,7,8,15,16,17,31,32,33,63,64,65,127,128,129,255,256,257,1023,1024,1025]
MAXIMUM = 1 << 24


def fixture(label, index, n):
    return hashlib.shake_256(b'CrossWeave/assurance/interop/v1/' + label.encode('ascii')
                            + struct.pack('<Q', index)).digest(n)


def oracle():
    spec = importlib.util.spec_from_file_location('cw_independent_python', ROOT / 'tests/reference.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    # Memoize only immutable public SHAKE constants, preserving every equation.
    module.rc = functools.cache(module.rc)
    return module


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--c-runner', required=True, type=Path)
    ap.add_argument('--rust-runner', required=True, type=Path)
    ap.add_argument('--maximum', action='store_true')
    ap.add_argument('--maximum-only', action='store_true')
    ap.add_argument('--maximum-python', action='store_true')
    ap.add_argument('--output', type=Path)
    args = ap.parse_args()
    c, rust, py = args.c_runner.resolve(), args.rust_runner.resolve(), oracle()
    start=time.monotonic(); digest=hashlib.sha256(); p_count=0
    for index in range(0 if args.maximum_only else 260):
        state = bytes(48) if index==0 else bytes([255])*48 if index==1 else bytes(range(48)) if index==2 else bytes([128])*48 if index==3 else fixture('permutation',index,48)
        for op, rounds in enumerate((12,16)):
            expected=py.permute(state,rounds)
            assert invoke(c,bytes([op])+state)==expected
            assert invoke(rust,bytes([op])+state)==expected
            digest.update(expected);p_count+=1
    case_count=cross=negative=0
    for a in ([] if args.maximum_only else LENGTHS):
        for m in LENGTHS:
            i=case_count;key=fixture('key',i,16);nonce=i.to_bytes(16,'little')
            ad=fixture('ad',i,a);plaintext=fixture('message',i,m)
            pc,pt=py.encrypt(key,nonce,ad,plaintext)
            outputs={'Python':pc+pt,'C':invoke(c,packet(2,key,nonce,ad,plaintext)),
                     'Rust':invoke(rust,packet(2,key,nonce,ad,plaintext))}
            assert len(set(outputs.values()))==1,(a,m)
            for origin, value in outputs.items():
                ct,tag=value[:-16],value[-16:]
                assert py.decrypt(key,nonce,ad,ct,tag)==plaintext
                assert invoke(c,packet(3,key,nonce,ad,ct,tag))==plaintext
                assert invoke(rust,packet(3,key,nonce,ad,ct,tag))==plaintext
                cross+=3
            bad=bytes([pt[0]^1])+pt[1:]
            invoke(c,packet(3,key,nonce,ad,pc,bad),7)
            invoke(rust,packet(3,key,nonce,ad,pc,bad),7)
            try: py.decrypt(key,nonce,ad,pc,bad)
            except ValueError: pass
            else: raise AssertionError('Python released unauthenticated result')
            digest.update(pc+pt);negative+=3;case_count+=1
    assert cross == case_count * 9
    print(f'normal matrix: {case_count} cases, {cross} total decryptions; {case_count*6} distinct-implementation, {case_count*3} self',flush=True)
    maximum=[]
    if args.maximum or args.maximum_python or args.maximum_only:
        pairs=[(MAXIMUM-1,0),(MAXIMUM,0),(0,MAXIMUM-1),(0,MAXIMUM),
               (MAXIMUM-1,MAXIMUM-1),(MAXIMUM,MAXIMUM)]
        for i,(a,m) in enumerate(pairs):
            t0=time.monotonic();key=fixture('max-key',i,16);nonce=(10000+i).to_bytes(16,'little')
            ad=fixture('max-ad',i,a);plaintext=fixture('max-message',i,m)
            encrypted=invoke(c,packet(2,key,nonce,ad,plaintext))
            assert invoke(rust,packet(2,key,nonce,ad,plaintext))==encrypted
            ct,tag=encrypted[:-16],encrypted[-16:]
            assert invoke(c,packet(3,key,nonce,ad,ct,tag))==plaintext
            assert invoke(rust,packet(3,key,nonce,ad,ct,tag))==plaintext
            row={'ad_bytes':a,'message_bytes':m,'C':'encrypt/decrypt passed','Rust':'encrypt/decrypt passed',
                 'Python':'not run for this maximum pair','sha256':hashlib.sha256(encrypted).hexdigest()}
            if args.maximum_python and (a,m)==(MAXIMUM,MAXIMUM):
                pc,pt=py.encrypt(key,nonce,ad,plaintext)
                assert pc+pt==encrypted
                assert py.decrypt(key,nonce,ad,ct,tag)==plaintext
                row['Python']='encrypt/decrypt passed'
            row['seconds']=round(time.monotonic()-t0,3);maximum.append(row)
            print(f'maximum ({a},{m}): passed ({row["seconds"]}s)',flush=True)
    for a,m in [(MAXIMUM+1,0),(0,MAXIMUM+1)]:
        header=bytes([2])+bytes(32)+struct.pack('<QQ',a,m)
        invoke(c,header,2);invoke(rust,header,2)
        oversized=bytes(MAXIMUM+1)
        try: py.encrypt(bytes(16),bytes(16),oversized if a else b'',oversized if m else b'')
        except ValueError: pass
        else: raise AssertionError('Python accepted excessive length')
    for malformed in (b'',b'\xff',b'\0'+bytes(47),b'\1'+bytes(49),bytes([2])+bytes(48)):
        # Last record encodes a valid empty input, so add a trailing byte instead.
        if len(malformed)==49: malformed+=b'\x01'
        invoke(c,malformed,2);invoke(rust,malformed,2)
    result={'status':'passed','fixture_domain':'CrossWeave/assurance/interop/v1/',
            'permutation_states':0 if args.maximum_only else 260,'permutation_outputs_per_implementation':p_count,
            'ad_and_message_boundary_lengths':LENGTHS,'aead_three_way_cases':case_count,
            'cross_implementation_decryptions':cross, # legacy name includes self; preserved for record compatibility
            'legacy_cross_count_includes_self':True,'total_origin_destination_decryptions':cross,
            'distinct_implementation_decryptions':case_count*6,'same_implementation_decryptions':case_count*3,
            'origin_destination_pairs':9,'distinct_implementation_pairs':6,'self_pairs':3,
            'modified_tag_rejections':negative,'excessive_length_cases_per_implementation':2,
            'malformed_adapter_cases_per_binary':5,'maximum_cases':maximum,
            'maximum_python_requested':args.maximum_python,'maximum_only':args.maximum_only,'output_digest_sha256':digest.hexdigest(),
            'seconds':round(time.monotonic()-start,3),'Python_optimization':'immutable rc memoization only',
            'scope':'functional equality and rejection; no security-strength or leakage inference'}
    if args.output: args.output.write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:result[k] for k in ('status','aead_three_way_cases','total_origin_destination_decryptions','distinct_implementation_decryptions','same_implementation_decryptions','seconds')}))


if __name__=='__main__':main()
