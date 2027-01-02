#include "complex_numbers.h"
#include <cmath>
#include <stdexcept>
namespace complex_numbers {
ComplexNumber::ComplexNumber(double real, double imag) : real_(real), imag_(imag) {}
double ComplexNumber::real() const { return real_; }
double ComplexNumber::imag() const { return imag_; }
ComplexNumber ComplexNumber::operator+(const ComplexNumber& other) const { return {real_ + other.real_, imag_ + other.imag_}; }
ComplexNumber ComplexNumber::operator-(const ComplexNumber& other) const { return {real_ - other.real_, imag_ - other.imag_}; }
ComplexNumber ComplexNumber::operator*(const ComplexNumber& other) const { return {real_ * other.real_ - imag_ * other.imag_, imag_ * other.real_ + real_ * other.imag_}; }
ComplexNumber ComplexNumber::operator/(const ComplexNumber& other) const {
  double denominator = other.real_ * other.real_ + other.imag_ * other.imag_;
  if (denominator == 0) throw std::invalid_argument("division by zero");
  return {(real_ * other.real_ + imag_ * other.imag_) / denominator, (imag_ * other.real_ - real_ * other.imag_) / denominator};
}
ComplexNumber ComplexNumber::add(const ComplexNumber& other) const { return *this + other; }
ComplexNumber ComplexNumber::sub(const ComplexNumber& other) const { return *this - other; }
ComplexNumber ComplexNumber::mul(const ComplexNumber& other) const { return *this * other; }
ComplexNumber ComplexNumber::div(const ComplexNumber& other) const { return *this / other; }
ComplexNumber ComplexNumber::conjugate() const { return {real_, -imag_}; }
double ComplexNumber::abs() const { return std::sqrt(real_ * real_ + imag_ * imag_); }
ComplexNumber ComplexNumber::exp() const {
  double magnitude = std::exp(real_);
  return {magnitude * std::cos(imag_), magnitude * std::sin(imag_)};
}
}
