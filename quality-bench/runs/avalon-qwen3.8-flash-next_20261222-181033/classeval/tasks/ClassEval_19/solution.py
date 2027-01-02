class ChandrasekharSieve:
    """
    This is a class that uses the Chandrasekhar's Sieve method to find all prime numbers within the range
    """

    def __init__(self, n):
        """
        Initialize the ChandrasekharSieve class with the given limit.
        :param n: int, the upper limit for generating prime numbers
        """
        self.n = n
        self.primes = self.generate_primes()

    def generate_primes(self):
        """
        Generate prime numbers up to the specified limit using the Chandrasekhar sieve algorithm.
        :return: list, a list of prime numbers
        >>> cs = ChandrasekharSieve(20)
        >>> cs.generate_primes()
        [2, 3, 5, 7, 11, 13, 17, 19]

        """
        limit = int(self.n) if self.n is not None else 0
        primes = []
        if limit < 2:
            self.primes = primes
            return primes

        # Chandrasekhar's sieve over the odd numbers 2m + 1 with m <= n.
        max_m = limit // 2
        crossed_off = [False] * (max_m + 1)
        m = 1
        while (2 * m + 1) ** 2 <= limit:
            if not crossed_off[m]:
                k = 1
                while True:
                    result = 2 * m * k + m + k
                    if result > max_m:
                        break
                    crossed_off[result] = True
                    k += 1
            m += 1

        primes.append(2)
        for m in range(1, max_m + 1):
            candidate = 2 * m + 1
            if candidate <= limit and not crossed_off[m]:
                primes.append(candidate)

        self.primes = primes
        return primes

    def get_primes(self):
        """
        Get the list of generated prime numbers.
        :return: list, a list of prime numbers
        >>> cs = ChandrasekharSieve(20)
        >>> cs.get_primes()
        [2, 3, 5, 7, 11, 13, 17, 19]

        """
        return self.primes
