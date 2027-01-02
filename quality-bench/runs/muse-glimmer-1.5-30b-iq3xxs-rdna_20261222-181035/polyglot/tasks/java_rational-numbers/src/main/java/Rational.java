
import java.util.Objects;
class Rational {
    private final int num; private final int den;
    Rational(int numerator, int denominator){
        if(denominator==0) throw new IllegalArgumentException("Division by zero");
        int g=gcd(Math.abs(numerator), Math.abs(denominator));
        int n=numerator/g, d=denominator/g;
        if(d<0){ d=-d; n=-n; }
        this.num=n; this.den=d;
    }
    static int gcd(int a,int b){ return b==0?a:gcd(b,a%b); }
    int getNumerator(){ return num; }
    int getDenominator(){ return den; }
    Rational add(Rational o){ return new Rational(num*o.den+o.num*den, den*o.den); }
    Rational subtract(Rational o){ return new Rational(num*o.den-o.num*den, den*o.den); }
    Rational multiply(Rational o){ return new Rational(num*o.num, den*o.den); }
    Rational divide(Rational o){ return new Rational(num*o.den, den*o.num); }
    Rational abs(){ return new Rational(Math.abs(num), den); }
    Rational pow(int power){ if(power==0) return new Rational(1,1); if(power<0){ return new Rational(den, num).pow(-power); } int n=1,d=1; for(int i=0;i<power;i++){ n*=num; d*=den; } return new Rational(n,d); }
    double exp(double exponent){ return Math.pow(Math.E, exponent); }
}
