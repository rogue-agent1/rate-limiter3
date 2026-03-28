#!/usr/bin/env python3
"""Rate limiter (Token Bucket, Sliding Window, Leaky Bucket) — zero-dep."""
import time

class TokenBucket:
    def __init__(self, rate, capacity):
        self.rate=rate; self.capacity=capacity
        self.tokens=capacity; self.last=time.monotonic()
    def allow(self):
        now=time.monotonic(); self.tokens=min(self.capacity,self.tokens+(now-self.last)*self.rate)
        self.last=now
        if self.tokens>=1: self.tokens-=1; return True
        return False

class SlidingWindow:
    def __init__(self, limit, window_sec):
        self.limit=limit; self.window=window_sec; self.requests=[]
    def allow(self):
        now=time.monotonic()
        self.requests=[t for t in self.requests if now-t<self.window]
        if len(self.requests)<self.limit: self.requests.append(now); return True
        return False

class LeakyBucket:
    def __init__(self, rate, capacity):
        self.rate=rate; self.capacity=capacity; self.water=0; self.last=time.monotonic()
    def allow(self):
        now=time.monotonic(); leaked=(now-self.last)*self.rate
        self.water=max(0,self.water-leaked); self.last=now
        if self.water<self.capacity: self.water+=1; return True
        return False

if __name__=="__main__":
    for name,limiter in [("TokenBucket",TokenBucket(5,10)),("SlidingWindow",SlidingWindow(5,1)),("LeakyBucket",LeakyBucket(5,10))]:
        allowed=sum(limiter.allow() for _ in range(15))
        print(f"  {name}: {allowed}/15 requests allowed")
