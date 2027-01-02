class ChandrasekharSieve:
    """Generate all primes through the configured upper limit."""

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
                for multiple in range(number * number, self.n + 1, number):
                    sieve[multiple] = False
        return [number for number in range(2, self.n + 1) if sieve[number]]

    def get_primes(self):
        return self.primes
