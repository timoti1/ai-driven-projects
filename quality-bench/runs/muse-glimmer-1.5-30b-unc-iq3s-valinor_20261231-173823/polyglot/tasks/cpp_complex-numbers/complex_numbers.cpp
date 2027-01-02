#include "complex_numbers.h"
namespace complex_numbers {
Complex::Complex(double r, double i):r_(r),i_(i){}
double Complex::real() const { return r_; } double Complex::imag() const { return i_; }
Complex Complex::add(const Complex& o) const { return {r_+o.r_, i_+o.i_}; }
Complex Complex::subtract(const Complex& o) const { return {r_-o.r_, i_-o.i_}; }
Complex Complex::multiply(const Complex& o) const { return {r_*o.r_-i_*o.i_, r_*o.i_+i_*o.r_}; }
Complex Complex::divide(const Complex& o) const { double d=o.r_*o.r_+o.i_*o.i_; return {(r_*o.r_+i_*o.i_)/d, (i_*o.r_-r_*o.i_)/d}; }
double Complex::abs() const { return std::sqrt(r_*r_+i_*i_); }
Complex Complex::conjugate() const { return {r_,-i_}; }
Complex Complex::exp() const { return {std::exp(r_)*std::cos(i_), std::exp(r_)*std::sin(i_)}; }
}