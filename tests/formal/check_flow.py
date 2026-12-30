"""Source-bound defensive dataflow review; selected ELF regression checks.

This does not infer general noninterference or establish physical constant time.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess

ROOT=Path(__file__).resolve().parents[2]


def predicates(source):
    result=[]
    for match in re.finditer(r'\b(if|for|while|switch)\s*\(',source):
        start=match.end();depth=1
        for end in range(start,len(source)):
            depth+=(source[end]=='(')-(source[end]==')')
            if depth==0:break
        assert depth==0
        text=re.sub(r'\s+','',source[start:end])
        assert not re.search(r'\b(s|key|nonce|tag|local_tag|plaintext|ciphertext|input|output)\[',text),text
        result.append({'control':match[1],'expression':text})
    return result


def guard(source):
    result=predicates(source)
    assert not re.search(r'(?<!CRYPTO_)\bmemcmp\s*\(',source), 'nonconstant-time tag comparison'
    assert not re.search(r'\[[^\]\n]*\b(?:s|key|tag)\[',source), 'secret-derived array subscript'
    return result


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--build',type=Path)
    ap.add_argument('--output',type=Path)
    args=ap.parse_args()
    review=json.loads((ROOT/'docs/formal/dataflow.json').read_text())
    actual={};controls={}
    for name,expected in review['source_sha256'].items():
        source=(ROOT/name).read_text();actual[name]=hashlib.sha256(source.encode()).hexdigest()
        assert actual[name]==expected,'source changed; repeat source/compiled review: '+name
        controls[name]=guard(source)
    source=(ROOT/'src/crossweave_aead.c').read_text()
    assert 'CRYPTO_memcmp(tag,local_tag,16)' in source
    assert 'status==CROSSWEAVE_OK && ciphertext_len!=0' in source
    negatives=[]
    for changed in ('if (key[0]) return;', 'memcmp(tag,local_tag,16);', 'x=cw_rc[s[0]][0];'):
        try:guard(changed)
        except AssertionError:negatives.append('rejected')
        else:raise AssertionError('dataflow negative control accepted')
    compiled=None
    if args.build:
        obj=args.build/'CMakeFiles/crossweave.dir/src/crossweave_p384.c.o'
        local=subprocess.check_output(['objdump','-dr','--disassemble=cw_local',str(obj)],text=True)
        instructions=re.findall(r'^\s*[0-9a-f]+:\s+(?:[0-9a-f]{2}\s+)+([a-z][a-z0-9.]*)',local,re.M)
        assert instructions and not any(op.startswith('j') for op in instructions),instructions
        aead=subprocess.check_output(['objdump','-dr',str(args.build/'CMakeFiles/crossweave.dir/src/crossweave_aead.c.o')],text=True)
        assert 'CRYPTO_memcmp-' in aead and not re.search(r'\s+memcmp-',aead)
        compiled={'flags':(args.build/'CMakeFiles/crossweave.dir/flags.make').read_text(),'cw_local':local,'instruction_count':len(instructions),'cw_local_conditional_jumps':0,
                  'aead_disassembly_sha256':hashlib.sha256(aead.encode()).hexdigest(),
                  'full_tag_compare_external_call':True,'scope':'selected Linux x86-64 ELF functions; manual public-control review'}
    result={'status':'passed','classification':'REVIEWED','source_sha256':actual,
            'control_inventory':controls,'negative_controls':negatives,'compiled':compiled,
            'not_proved':['whole-program noninterference','OpenSSL internal timing','all CPUs/compilers',
                          'cache/power/fault/speculative-execution resistance']}
    if args.output:args.output.write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({'status':'passed','source_files':len(actual),'negative_controls':3,'compiled':compiled is not None}))


if __name__=='__main__':main()
