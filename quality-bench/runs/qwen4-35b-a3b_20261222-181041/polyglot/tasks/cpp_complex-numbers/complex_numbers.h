#if !defined(COMPLEX_NUMBERS_H)
#define COMPLEX_NUMBERS_H

#include <cmath>

namespace complex_numbers {

class ComplexNumber {
public:
  ComplexNumber(double real, double imaginary)
      : _real(real), _imaginary(imaginary) {}

  double real() const { return _real; }
  double imaginary() const { return _imaginary; }

  ComplexNumber add(const ComplexNumber& other) const {
    return ComplexNumber(_real + other._real, _imaginary + other._imaginary);
  }

  ComplexNumber sub(const ComplexNumber& other) const {
    return ComplexNumber(_real - other._real, _imaginary - other._imaginary);
  }

  ComplexNumber mul(const ComplexNumber& other) const {
    return ComplexNumber(_real * other._real - _imaginary * other._imaginary,
                         _imaginary * other._real + _real * other._imaginary);
  }

  ComplexNumber div(const ComplexNumber& other) const {
    double denom = other._real * other._real + other._imaginary * other._imaginary;
    return ComplexNumber((_real * other._real + _imaginary * other._imaginary) / denom,
                         (_imaginary * other._real - _real * other._imaginary) / denom);
  }

  ComplexNumber conjugate() const {
    return ComplexNumber(_real, -_imaginary);
  }

  double abs() const { return std::hypot(_real, _imaginary); }

  ComplexNumber exp() const {
    double factor = std::exp(_real);
    return ComplexNumber(factor * std::cos(_imaginary),
                         factor * std::sin(_imaginary));
  }

  friend ComplexNumber operator+(const ComplexNumber& a, const ComplexNumber& b) {
    return a.add(b);
  }
  friend ComplexNumber operator-(const ComplexNumber& a, const ComplexNumber& b) {
    return a.sub(b);
  }
  friend ComplexNumber operator*(const ComplexNumber& a, const ComplexNumber& b) {
    return a.mul(b);
  }
  friend ComplexNumber operator/(const ComplexNumber& a, const ComplexNumber& b) {
    return a.div(b);
  }

private:
  double _real;
  double _imaginary;
};

}  // namespace complex_numbers

#endif  // COMPLEX_NUMBERS_H