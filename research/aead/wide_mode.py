"""Normative-width mode transitions with selectable R/I-Q/I-PQ primitives."""

# Allow direct script execution and qualified package imports from any working directory.
import sys as _sys
from pathlib import Path as _Path
_REPO_ROOT = _Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in _sys.path:
    _sys.path.insert(0, str(_REPO_ROOT))

import hashlib
import hmac
import sys
from research.common import structure_records as evidence
from research.aead import ideal_mode as ideal_mode

from tests import reference as reference


def actual_q(x,inverse=False):
    s=reference.lanes(x.to_bytes(48,'little'))
    for r in reversed(range(12,16)) if inverse else range(12,16):s=reference.round_state(s,r,inverse)
    return int.from_bytes(reference.serialize(s),'little')


class Fixed:
    def __init__(self):self.sigma=0;self.q_public=0
    def apply(self,x,long=False,inverse=False,public=False):
        if public:self.q_public+=1
        else:self.sigma+=1
        return int.from_bytes(reference.permute(x.to_bytes(48,'little'),16 if long else 12,inverse),'little')


class Mode:
    def __init__(self,model,seed=0):
        self.primitive=Fixed() if model=='R' else ideal_mode.Primitive(model,seed,384,actual_q)
    def permute(self,s,long=False):
        return bytearray(self.primitive.apply(int.from_bytes(s,'little'),long=long).to_bytes(48,'little'))
    def initial(self,key,nonce,ad):
        if len(key)!=16 or len(nonce)!=16 or len(ad)>16777216:raise ValueError('mode input contract')
        s=self.permute(nonce+key+hashlib.shake_256(b'CrossWeave/IV').digest(16),True)
        for i,k in enumerate(key):s[16+i]^=k
        full=len(ad)//16*16
        for offset in range(0,full,16):
            for i in range(16):s[i]^=ad[offset+i]
            s[47]^=0x11;s=self.permute(s)
        tail=ad[full:]
        for i,b in enumerate(tail):s[i]^=b
        s[len(tail)]^=0x80;s[47]^=0x12
        return self.permute(s)
    def crypt(self,key,nonce,ad,data,decrypt=False):
        if len(data)>16777216:raise ValueError('message limit')
        s=self.initial(key,nonce,ad);out=bytearray();full=len(data)//16*16
        for offset in range(0,full,16):
            block=bytes(data[offset+i]^s[i] for i in range(16));out.extend(block)
            s[:16]=data[offset:offset+16] if decrypt else block;s[47]^=0x21;s=self.permute(s)
        tail=data[full:];block=bytes(b^s[i] for i,b in enumerate(tail));out.extend(block)
        s[:len(tail)]=tail if decrypt else block;s[len(tail)]^=0x80;s[47]^=0x22;s=self.permute(s)
        for i,k in enumerate(key):s[16+i]^=k
        s[47]^=0x31;s=self.permute(s,True);tag=bytes(s[i]^key[i] for i in range(16))
        return bytes(out),tag
    def encrypt(self,key,nonce,ad,message):return self.crypt(key,nonce,ad,message)
    def decrypt(self,key,nonce,ad,ciphertext,tag):
        if len(tag)!=16:return None
        plaintext,expected=self.crypt(key,nonce,ad,ciphertext,True)
        return plaintext if hmac.compare_digest(tag,expected) else None


class Game:
    def __init__(self,mode,key,bit):self.mode=mode;self.key=key;self.bit=bit;self.nonces=set();self.responses=set();self.qE=0;self.qV=0
    def challenge(self,nonce,ad,m0,m1):
        if len(m0)!=len(m1):raise ValueError('unequal LR lengths')
        if nonce in self.nonces:raise ValueError('repeated encryption nonce')
        self.nonces.add(nonce);self.qE+=1;c,t=self.mode.encrypt(self.key,nonce,ad,(m0,m1)[self.bit]);self.responses.add((nonce,ad,c,t));return c,t
    def verify(self,nonce,ad,c,t):
        if (nonce,ad,c,t) in self.responses:raise ValueError('exact encryption response excluded')
        self.qV+=1;return self.mode.decrypt(self.key,nonce,ad,c,t)
