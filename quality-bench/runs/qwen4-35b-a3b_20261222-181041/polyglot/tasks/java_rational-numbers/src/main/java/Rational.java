import java.util.ArrayList;
import java.util.List;

class Rational {

    private final long numerator;
    private final long denominator;

    Rational(int numerator, int denominator) {
        if (denominator == 0) {
            throw new ArithmeticException("Denominator cannot be zero.");
        }
        long n = numerator;
        long d = denominator;
        if (d < 0) {
            n = -n;
            d = -d;
        }
        long g = gcd(Math.abs(n), d);
        if (g != 0) {
            n /= g;
            d /= g;
        }
        this.numerator = n;
        this.denominator = d;
    }

    private static long gcd(long a, long b) {
        while (b != 0) {
            long t = a % b;
            a = b;
            b = t;
        }
        return a;
    }

    int getNumerator() {
        return (int) numerator;
    }

    int getDenominator() {
        return (int) denominator;
    }

    Rational add(Rational other) {
        return new Rational(
                (int) (numerator * other.denominator + other.numerator * denominator),
                (int) (denominator * other.denominator));
    }

    Rational subtract(Rational other) {
        return new Rational(
                (int) (numerator * other.denominator - other.numerator * denominator),
                (int) (denominator * other.denominator));
    }

    Rational multiply(Rational other) {
        return new Rational(
                (int) (numerator * other.numerator),
                (int) (denominator * other.denominator));
    }

    Rational divide(Rational other) {
        if (other.numerator == 0) {
            throw new ArithmeticException("Division by zero.");
        }
        return new Rational(
                (int) (numerator * other.denominator),
                (int) (denominator * other.numerator));
    }

    Rational abs() {
        return new Rational((int) Math.abs(numerator), (int) denominator);
    }

    Rational pow(int power) {
        if (power < 0) {
            Rational inverted = new Rational((int) denominator, (int) numerator);
            return inverted.pow(-power);
        }
        return new Rational((int) Math.pow(numerator, power), (int) Math.pow(denominator, power));
    }

    double exp(double exponent) {
        return Math.pow(numerator, exponent) / Math.pow(denominator, exponent);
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
        return java.util.Objects.hash(this.getNumerator(), this.getDenominator());
    }
}