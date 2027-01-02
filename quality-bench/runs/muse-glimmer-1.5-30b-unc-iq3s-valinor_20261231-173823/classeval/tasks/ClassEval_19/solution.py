class ChandrasekharSieve:
    def __init__(self, n): self.n=n; self.primes=self.generate_primes()
    def generate_primes(self):
        sieve=[True]*(self.n+1); res=[]
        for i in range(2,self.n+1):
            if sieve[i]:
                res.append(i)
                for j in range(i*i, self.n+1, i):
                    if j<=self.n: sieve[j]=False
        return res
    def get_primes(self): return self.primes
