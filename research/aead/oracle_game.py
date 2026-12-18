"""Research-only oracle boundaries. Python privacy is not a process isolation claim."""

# Allow direct script execution and qualified package imports from any working directory.
import sys as _sys
from pathlib import Path as _Path
_REPO_ROOT = _Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in _sys.path:
    _sys.path.insert(0, str(_REPO_ROOT))

import os
from research.common import exact_records as evidence


class Game:
    __slots__=('__key','__bit','__encryption_nonces','__responses')

    def __init__(self,bit,key=None):
        if bit not in (0,1):raise ValueError('hidden bit')
        self.__key=os.urandom(16) if key is None else bytes(key)
        if len(self.__key)!=16:raise ValueError('key length')
        self.__bit=bit;self.__encryption_nonces=set();self.__responses=set()

    def encrypt(self,nonce,ad,left,right):
        if len(left)!=len(right):raise ValueError('LR lengths differ')
        if len(nonce)!=16 or nonce in self.__encryption_nonces:raise ValueError('encryption nonce invalid/repeated')
        c,t=evidence.reference.encrypt(self.__key,nonce,ad,(left,right)[self.__bit])
        self.__encryption_nonces.add(nonce);self.__responses.add((nonce,ad,c,t))
        return c,t

    def decrypt(self,nonce,ad,ciphertext,tag):
        if (nonce,ad,ciphertext,tag) in self.__responses:
            raise ValueError('exact encryption response excluded from LR decryption queries')
        try:return evidence.reference.decrypt(self.__key,nonce,ad,ciphertext,tag)
        except ValueError:return None


def check():
    nonce=bytes(16);key=bytes(16);ad=b'ad';left=b'left';right=b'RGHT';checks=0
    for bit in (0,1):
        game=Game(bit,key);c,t=game.encrypt(nonce,ad,left,right)
        assert (c,t)==evidence.reference.encrypt(key,nonce,ad,(left,right)[bit]);checks+=1
        for action in (lambda:game.encrypt(nonce,ad,left,right),lambda:game.encrypt(b'1'*16,ad,b'a',b'bb'),lambda:game.decrypt(nonce,ad,c,t)):
            try:action();raise AssertionError('accepted invalid oracle query')
            except ValueError:checks+=1
        bad=bytes([t[0]^1])+t[1:]
        assert game.decrypt(nonce,ad,c,bad) is None and game.decrypt(nonce,ad,c,bad) is None;checks+=2
    return dict(oracle_contract_checks=checks,lr_branches=2,encryption_nonce_reuse_rejected=True,
                verification_nonce_reuse_allowed=True,exact_response_decryption_rejected=True,failed_plaintext=None,
                limitations=['Fixture key is known to the test owner only; this is an interface regression, not an attack','No isolated process boundary or Python key cleansing claim'])

if __name__=='__main__':
    import json
    print(json.dumps(check()))
