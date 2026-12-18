"""Explicit 8-bit toy; this is not the normative CrossWeave algorithm."""

# Allow direct script execution and qualified package imports from any working directory.
import sys as _sys
from pathlib import Path as _Path
_REPO_ROOT = _Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in _sys.path:
    _sys.path.insert(0, str(_REPO_ROOT))

import random


class LazyPermutation:
    def __init__(self,seed,bits=8):
        self.bits=bits;self.n=1<<bits;self.rng=random.Random(seed);self.forward={};self.backward={}

    def call(self,x,inverse=False):
        if not 0<=x<self.n:raise ValueError('permutation input')
        a,b=(self.backward,self.forward) if inverse else (self.forward,self.backward)
        if x not in a:
            # Uniform rank in the unassigned range, unranked without a 2^384 list.
            y=self.rng.randrange(self.n-len(b))
            for used in sorted(b):
                if used<=y:y+=1
                else:break
            a[x]=y;b[y]=x
        return a[x]


def fixed_q(x,inverse=False):
    if inverse:
        x^=0xa7;return ((x>>3)|(x<<5))&255
    return (((x<<3)|(x>>5))&255)^0xa7


class Primitive:
    def __init__(self,model,seed,bits=8,q_function=fixed_q):
        if model not in ('I-Q','I-PQ'):raise ValueError('toy ideal model')
        self.model=model;self.p=LazyPermutation(seed,bits);self.q=LazyPermutation(seed^0x43573351514,bits) if model=='I-PQ' else None
        self.q_function=q_function
        self.sigma=0;self.q_public=0;self.primitive_p_calls=0;self.primitive_q_calls=0

    def Q(self,x,inverse=False):
        if self.q is None:return self.q_function(x,inverse)
        self.primitive_q_calls+=1;return self.q.call(x,inverse)

    def apply(self,x,long=False,inverse=False,public=False):
        if public:self.q_public+=1
        else:self.sigma+=1
        if long and inverse:x=self.Q(x,True)
        self.primitive_p_calls+=1;x=self.p.call(x,inverse)
        if long and not inverse:x=self.Q(x)
        return x


def validate(value,length):
    if not 0<=length<=4 or not 0<=value<(1<<length):raise ValueError('toy bit string')


def frames(value,length,phase):
    validate(value,length);full=length//2
    rows=[(phase+'.full',j,2,(value>>(2*j))&3) for j in range(full)]
    rem=length%2;rows.append((phase+'.tail',full,rem,((value>>(2*full))&((1<<rem)-1))|(1<<rem)))
    return rows


class ToyMode:
    RATE=2;KEY=2;NONCE=2;TAG=2;STATE=8;IV=0xa
    def __init__(self,primitive):self.primitive=primitive

    def initial(self,key,nonce,ad,ad_length):
        if not 0<=key<4 or not 0<=nonce<4:raise ValueError('toy key/nonce')
        s=self.primitive.apply(nonce|(key<<2)|(self.IV<<4),long=True)^(key<<2)
        for phase,index,length,block in frames(ad,ad_length,'AD'):
            domain=1 if phase.endswith('full') else 2
            s=self.primitive.apply(s^block^(domain<<5))
        return s

    def crypt(self,key,nonce,ad,ad_length,message,length,decrypt=False):
        validate(message,length);s=self.initial(key,nonce,ad,ad_length);out=0
        for index in range(length//2):
            block=(message>>(2*index))&3;other=(s&3)^block
            out|=other<<(2*index);cipher=block if decrypt else other
            s=self.primitive.apply(((s&~3)|cipher) ^ (3<<5))
        rem=length%2;mask=(1<<rem)-1;tail=(message>>(2*(length//2)))&mask
        other=(s&mask)^tail;out|=other<<(2*(length//2));cipher=tail if decrypt else other
        s=(s&~mask)|cipher;s^=(1<<rem)^(4<<5);s=self.primitive.apply(s)
        s^=(key<<2)^(5<<5);s=self.primitive.apply(s,long=True)
        return out,(s&3)^key

    def encrypt(self,key,nonce,ad,ad_length,message,length):return self.crypt(key,nonce,ad,ad_length,message,length)

    def decrypt(self,key,nonce,ad,ad_length,cipher,length,tag):
        plain,expected=self.crypt(key,nonce,ad,ad_length,cipher,length,True)
        return plain if tag==expected else None


class LRGame:
    def __init__(self,mode,key,challenge_bit=0):
        self.mode=mode;self.key=key;self.bit=challenge_bit;self.nonces=set();self.responses=set();self.qE=0;self.qV=0

    def challenge(self,nonce,ad,ad_length,m0,m1,length):
        validate(m0,length);validate(m1,length)
        if nonce in self.nonces:raise ValueError('repeated encryption nonce')
        self.nonces.add(nonce);self.qE+=1
        c,t=self.mode.encrypt(self.key,nonce,ad,ad_length,(m0,m1)[self.bit],length)
        self.responses.add((nonce,ad,ad_length,c,length,t));return c,t

    def verify(self,nonce,ad,ad_length,c,length,t):
        if (nonce,ad,ad_length,c,length,t) in self.responses:raise ValueError('exact response replay excluded')
        self.qV+=1;return self.mode.decrypt(self.key,nonce,ad,ad_length,c,length,t)
