import java.util.Objects;

class Rational {

    private final int numerator;
    private final int denominator;

    Rational(int numerator, int denominator) {
        if (denominator == 0) {
            throw new IllegalArgumentException("Denominator cannot be zero");
        }
        int sign = denominator < 0 ? -1 : 1;
        int top = sign * numerator;
        int bottom = sign * denominator;
        int divisor = gcd(Math.abs(top), Math.abs(bottom));
        if (divisor == 0) {
            divisor = 1;
        }
        this.numerator = top / divisor;
        this.denominator = bottom / divisor;
    }

    private static int gcd(int a, int b) {
        while (b != 0) {
            int temporary = a % b;
            a = b;
            b = temporary;
        }
        return a;
    }

    int getNumerator() {
        return numerator;
    }

    int getDenominator() {
        return denominator;
    }

    Rational add(Rational other) {
        int top = this.numerator * other.denominator + other.numerator * this.denominator;
        int bottom = this.denominator * other.denominator;
        return new Rational(top, bottom);
    }

    Rational subtract(Rational other) {
        int top = this.numerator * other.denominator - other.numerator * this.denominator;
        int bottom = this.denominator * other.denominator;
        return new Rational(top, bottom);
    }

    Rational multiply(Rational other) {
        return new Rational(this.numerator * other.numerator,
                            this.denominator * other.denominator);
    }

    Rational divide(Rational other) {
        return new Rational(this.numerator * other.denominator,
                            this.denominator * other.numerator);
    }

    Rational abs() {
        return new Rational(Math.abs(this.numerator), Math.abs(this.denominator));
    }

    private static int intPow(int base, int power) {
        long result = 1;
        for (int index = 0; index < power; index += 1) {
            result *= base;
        }
        return (int) result;
    }

    Rational pow(int power) {
        if (power >= 0) {
            return new Rational(intPow(this.numerator, power), intPow(this.denominator, power));
        }
        int inverse = -power;
        return new Rational(intPow(this.denominator, inverse), intPow(this.numerator, inverse));
    }

    double exp(double exponent) {
        return Math.pow((double) this.numerator / this.denominator, exponent);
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
