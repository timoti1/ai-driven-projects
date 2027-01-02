import java.util.Objects;
class Rational {
    private int num, den;
    Rational(int numerator, int denominator) { if(denominator==0) throw new IllegalArgumentException("zero denominator"); int g=gcd(Math.abs(numerator),Math.abs(denominator)); num=numerator/g; den=denominator/g; if(den<0){num=-num; den=-den;} }
    private static int gcd(int a,int b){ return b==0?a:gcd(b,a%b); }
    int getNumerator(){ return num; } int getDenominator(){ return den; }
    Rational add(Rational other){ return new Rational(num*other.den+other.num*den, den*other.den); }
    Rational subtract(Rational other){ return new Rational(num*other.den-other.num*den, den*other.den); }
    Rational multiply(Rational other){ return new Rational(num*other.num, den*other.den); }
    Rational divide(Rational other){ return new Rational(num*other.den, den*other.num); }
    Rational abs(){ return new Rational(Math.abs(num), den); }
    Rational pow(int power){ Rational r=new Rational(1,1); for(int i=0;i<power;i++) r=r.multiply(this); return r; }
    double exp(double exponent){ return Math.pow((double)num/den, exponent); }
    @Override public String toString(){ return String.format("%d/%d", num, den); }
    @Override public boolean equals(Object obj){ if(obj instanceof Rational other) return num==other.num&&den==other.den; return false; }
    @Override public int hashCode(){ return Objects.hash(num, den); }
}