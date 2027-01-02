#pragma once
#include <cmath>
namespace complex_numbers {
class Complex {
 public: Complex(double real=0, double imag=0); double real() const; double imag() const; Complex add(const Complex&) const; Complex subtract(const Complex&) const; Complex multiply(const Complex&) const; Complex divide(const Complex&) const; double abs() const; Complex conjugate() const; Complex exp() const;
 private: double r_, i_;
};
}