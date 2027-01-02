#include "complex_numbers.h"

#include <cmath>
#include <stdexcept>

namespace complex_numbers {

ComplexNumber::ComplexNumber(double real, double imaginary) : real_(real), imaginary_(imaginary) {}

ComplexNumber ComplexNumber::operator+(const ComplexNumber& other) const {
  return {real_ + other.real_, imaginary_ + other.imaginary_};
}

ComplexNumber ComplexNumber::operator-(const ComplexNumber& other) const {
  return {real_ - other.real_, imaginary_ - other.imaginary_};
}

ComplexNumber ComplexNumber::operator*(const ComplexNumber& other) const {
  return {real_ * other.real_ - imaginary_ * other.imaginary_,
          real_ * other.imaginary_ + imaginary_ * other.real_};
}

ComplexNumber ComplexNumber::operator/(const ComplexNumber& other) const {
  const double divisor = other.real_ * other.real_ + other.imaginary_ * other.imaginary_;
  if (divisor == 0) throw std::invalid_argument("Cannot divide by zero");
  return {(real_ * other.real_ + imaginary_ * other.imaginary_) / divisor,
          (imaginary_ * other.real_ - real_ * other.imaginary_) / divisor};
}

ComplexNumber ComplexNumber::conjugate() const { return {real_, -imaginary_}; }
double ComplexNumber::abs() const { return std::sqrt(real_ * real_ + imaginary_ * imaginary_); }

ComplexNumber ComplexNumber::exp() const {
  const double magnitude = std::exp(real_);
  return {magnitude * std::cos(imaginary_), magnitude * std::sin(imaginary_)};
}

double ComplexNumber::real() const { return real_; }
double ComplexNumber::imaginary() const { return imaginary_; }

}  // namespace complex_numbers
