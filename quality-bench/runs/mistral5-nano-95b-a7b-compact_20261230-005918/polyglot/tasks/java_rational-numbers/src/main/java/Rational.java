import java.util.Objects;

class Rational {
    private final int numerator;
    private final int denominator;

    Rational(int numerator, int denominator) {
        if (denominator == 0) {
            if (numerator == 0) throw new IllegalArgumentException("Zero over zero is undefined");
            this.numerator = numerator;
            this.denominator = 0;
            return;
        }
        long n = numerator;
        long d = denominator;
        if (d < 0) {
            n = -n;
            d = -d;
        }
        final long divisor = gcd(abs(n), abs(d));
        n /= divisor;
        d /= divisor;
        if (n < Integer.MIN_VALUE || n > Integer.MAX_VALUE || d < Integer.MIN_VALUE || d > Integer.MAX_VALUE) {
            throw new ArithmeticException("Reduced rational does not fit in an int");
        }
        this.numerator = (int) n;
        this.denominator = (int) d;
    }

    int getNumerator() {
        return numerator;
    }

    int getDenominator() {
        return denominator;
    }

    Rational add(Rational other) {
        final long n = Math.addExact(Math.multiplyExact((long) numerator, other.denominator),
                Math.multiplyExact((long) other.numerator, denominator));
        final long d = Math.multiplyExact((long) denominator, other.denominator);
        return create(n, d);
    }

    Rational subtract(Rational other) {
        final long n = Math.subtractExact(Math.multiplyExact((long) numerator, other.denominator),
                Math.multiplyExact((long) other.numerator, denominator));
        final long d = Math.multiplyExact((long) denominator, other.denominator);
        return create(n, d);
    }

    Rational multiply(Rational other) {
        return create(Math.multiplyExact((long) numerator, other.numerator),
                Math.multiplyExact((long) denominator, other.denominator));
    }

    Rational divide(Rational other) {
        if (other.numerator == 0) throw new ArithmeticException("Division by zero");
        return create(Math.multiplyExact((long) numerator, other.denominator),
                Math.multiplyExact((long) denominator, other.numerator));
    }

    Rational abs() {
        if (numerator == Integer.MIN_VALUE) throw new ArithmeticException("Absolute value is out of range");
        return create(Math.abs((long) numerator), Math.abs((long) denominator));
    }

    Rational pow(int power) {
        if (power == 0) return new Rational(1, 1);
        long exponent = power;
        long n = numerator;
        long d = denominator;
        if (power < 0) {
            exponent = -(long) power;
            final long temporary = n;
            n = d;
            d = temporary;
        }
        return create(powerLong(n, exponent), powerLong(d, exponent));
    }

    double exp(double exponent) {
        return Math.pow((double) numerator, exponent) / Math.pow((double) denominator, exponent);
    }

    static double exp(double base, Rational exponent) {
        return Math.pow(base, (double) exponent.numerator / exponent.denominator);
    }

    static double pow(double base, Rational exponent) {
        return exp(base, exponent);
    }

    private static Rational create(long n, long d) {
        if (d == 0) {
            if (n == 0) throw new ArithmeticException("Zero over zero is undefined");
            if (n < Integer.MIN_VALUE || n > Integer.MAX_VALUE) throw new ArithmeticException("Numerator is out of range");
            return new Rational((int) n, 0);
        }
        if (d < 0) {
            n = -n;
            d = -d;
        }
        final long divisor = gcd(abs(n), abs(d));
        n /= divisor;
        d /= divisor;
        if (n < Integer.MIN_VALUE || n > Integer.MAX_VALUE || d < Integer.MIN_VALUE || d > Integer.MAX_VALUE) {
            throw new ArithmeticException("Result does not fit in an int");
        }
        return new Rational((int) n, (int) d);
    }

    private static long gcd(long a, long b) {
        while (b != 0) {
            final long remainder = a % b;
            a = b;
            b = remainder;
        }
        return a;
    }

    private static long abs(long value) {
        return value < 0 ? -value : value;
    }

    private static long powerLong(long base, long exponent) {
        long result = 1;
        long factor = base;
        long remaining = exponent;
        while (remaining > 0) {
            if ((remaining & 1) != 0) result = Math.multiplyExact(result, factor);
            remaining >>>= 1;
            if (remaining > 0) factor = Math.multiplyExact(factor, factor);
        }
        return result;
    }

    @Override
    public String toString() {
        return String.format("%d/%d", this.getNumerator(), this.getDenominator());
    }

    @Override
    public boolean equals(Object obj) {
        if (obj instanceof Rational other) {
            return this.getNumerator() == other.getNumerator()
                    && this.getDenominator() == other.getDenominator();
        }
        return false;
    }

    @Override
    public int hashCode() {
        return Objects.hash(this.getNumerator(), this.getDenominator());
    }
}
