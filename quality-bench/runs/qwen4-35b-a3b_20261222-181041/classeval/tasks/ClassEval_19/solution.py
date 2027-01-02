class ChandrasekharSieve:
    """
    This is a class that uses the Chandrasekhar's Sieve method to find all prime numbers within the range
    """

    def __init__(self, n):
        """
        Initialize the ChandrasekharSieve class with the given limit.
        """
        self.n = n
        self.primes = self.generate_primes()

    def generate_primes(self):
        """
        Generate prime numbers up to the specified limit using a sieve algorithm.
        """
        if self.n < 2:
            return []
        sieve = [True] * (self.n + 1)
        sieve[0] = False
        sieve[1] = False
        i = 2
        while i * i <= self.n:
            if sieve[i]:
                for j in range(i * i, self.n + 1, i):
                    sieve[j] = False
            i += 1
        return [i for i in range(2, self.n + 1) if sieve[i]]

    def get_primes(self):
        """
        Get the list of generated prime numbers.
        """
        return self.primes