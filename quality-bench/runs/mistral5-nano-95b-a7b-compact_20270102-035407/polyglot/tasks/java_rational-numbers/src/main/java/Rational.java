import java.util.Objects;

class Rational {
    private final int numerator;
    private final int denominator;

    Rational(int numerator, int denominator) {
        if (denominator == 0) throw new IllegalArgumentException("denominator cannot be zero");
        if (denominator < 0) { numerator = -numerator; denominator = -denominator; }
        int divisor = gcd(numerator, denominator);
        this.numerator = numerator / divisor;
        this.denominator = denominator / divisor;
    }
    private static int gcd(int a, int b) {
        a = Math.abs(a); b = Math.abs(b);
        while (b != 0) { int remainder = a % b; a = b; b = remainder; }
        return a == 0 ? 1 : a;
    }
    int getNumerator() { return numerator; }
    int getDenominator() { return denominator; }
    Rational add(Rational other) { return new Rational(numerator * other.denominator + other.numerator * denominator, denominator * other.denominator); }
    Rational subtract(Rational other) { return new Rational(numerator * other.denominator - other.numerator * denominator, denominator * other.denominator); }
    Rational multiply(Rational other) { return new Rational(numerator * other.numerator, denominator * other.denominator); }
    Rational divide(Rational other) {
        if (other.numerator == 0) throw new ArithmeticException("division by zero");
        return new Rational(numerator * other.denominator, denominator * other.numerator);
    }
    Rational abs() { return new Rational(Math.abs(numerator), denominator); }
    Rational pow(int power) {
        if (power == 0) return new Rational(1, 1);
        if (numerator == 0 && power < 0) throw new ArithmeticException("zero to negative power");
        int p = Math.abs(power);
        if (power > 0) return new Rational((int)Math.pow(numerator, p), (int)Math.pow(denominator, p));
        return new Rational((int)Math.pow(denominator, p), (int)Math.pow(numerator, p));
    }
    double exp(double exponent) { return Math.pow((double) numerator / denominator, exponent); }
    @Override public String toString() { return String.format("%d/%d", numerator, denominator); }
    @Override public boolean equals(Object obj) {
        return obj instanceof Rational other && numerator == other.numerator && denominator == other.denominator;
    }
    @Override public int hashCode() { return Objects.hash(numerator, denominator); }
}
