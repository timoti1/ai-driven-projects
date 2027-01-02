#include "complex_numbers.h"

#include <complex>
#include <stdexcept>

namespace complex_numbers {

Complex::Complex(double real_part, double imaginary_part)
    : real_(real_part), imag_(imaginary_part) {}

double Complex::real() const { return real_; }

double Complex::imag() const { return imag_; }

double Complex::abs() const { return std::hypot(real_, imag_); }

Complex Complex::conj() const { return Complex(real_, -imag_); }

Complex Complex::conjugate() const { return conj(); }

Complex Complex::exp() const {
    const double factor = std::exp(real_);
    return Complex(factor * std::cos(imag_), factor * std::sin(imag_));
}

Complex Complex::polar(double radius, double theta) {
    return Complex(radius * std::cos(theta), radius * std::sin(theta));
}

Complex Complex::operator+(const Complex& other) const {
    return Complex(real_ + other.real_, imag_ + other.imag_);
}

Complex Complex::operator-(const Complex& other) const {
    return Complex(real_ - other.real_, imag_ - other.imag_);
}

Complex Complex::operator*(const Complex& other) const {
    return Complex(real_ * other.real_ - imag_ * other.imag_,
                   real_ * other.imag_ + imag_ * other.real_);
}

Complex Complex::operator/(const Complex& other) const {
    const std::complex<double> left(real_, imag_);
    const std::complex<double> right(other.real_, other.imag_);
    const std::complex<double> result = left / right;
    return Complex(result.real(), result.imag());
}

bool Complex::operator==(const Complex& other) const {
    return real_ == other.real_ && imag_ == other.imag_;
}

bool Complex::operator!=(const Complex& other) const { return !(*this == other); }

}  // namespace complex_numbers
