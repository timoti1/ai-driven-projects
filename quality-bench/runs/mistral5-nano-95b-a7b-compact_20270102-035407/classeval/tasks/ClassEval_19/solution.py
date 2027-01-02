class ChandrasekharSieve:
    def __init__(self, n):
        self.n = n
        self.primes = self.generate_primes()

    def generate_primes(self):
        if self.n < 2:
            return []
        sieve = [True] * (self.n + 1)
        sieve[0] = sieve[1] = False
        for number in range(2, int(self.n ** 0.5) + 1):
            if sieve[number]:
                sieve[number * number:self.n + 1:number] = [False] * (
                    (self.n - number * number) // number + 1
                )
        return [number for number, is_prime in enumerate(sieve) if is_prime]

    def get_primes(self):
        return self.primes
