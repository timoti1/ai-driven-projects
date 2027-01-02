#pragma once
#include <cmath>
namespace complex_numbers {
struct Complex { double real; double imag; };
inline Complex operator+(Complex a, Complex b){ return {a.real+b.real, a.imag+b.imag}; }
inline Complex operator-(Complex a, Complex b){ return {a.real-b.real, a.imag-b.imag}; }
inline Complex operator*(Complex a, Complex b){ return {a.real*b.real-a.imag*b.imag, a.real*b.imag+a.imag*b.real}; }
inline Complex operator/(Complex a, Complex b){ double d=b.real*b.real+b.imag*b.imag; return {(a.real*b.real+a.imag*b.imag)/d, (a.imag*b.real-a.real*b.imag)/d}; }
inline double abs(Complex a){ return std::sqrt(a.real*a.real+a.imag*a.imag); }
inline Complex conj(Complex a){ return {a.real, -a.imag}; }
inline Complex exp(Complex a){ return {std::exp(a.real)*std::cos(a.imag), std::exp(a.real)*std::sin(a.imag)}; }
class ComplexNumber {
public:
  double real, imag;
  ComplexNumber(double r=0, double i=0): real(r), imag(i) {}
  ComplexNumber operator+(const ComplexNumber& o) const { return {real+o.real, imag+o.imag}; }
  ComplexNumber operator-(const ComplexNumber& o) const { return {real-o.real, imag-o.imag}; }
  ComplexNumber operator*(const ComplexNumber& o) const { return {real*o.real-imag*o.imag, real*o.imag+imag*o.real}; }
  ComplexNumber operator/(const ComplexNumber& o) const { double d=o.real*o.real+o.imag*o.imag; return {(real*o.real+imag*o.imag)/d, (imag*o.real-real*o.imag)/d}; }
  double magnitude() const { return std::sqrt(real*real+imag*imag); }
  double abs() const { return magnitude(); }
  ComplexNumber conjugate() const { return {real, -imag}; }
  ComplexNumber exp() const { return {std::exp(real)*std::cos(imag), std::exp(real)*std::sin(imag)}; }
};
}
