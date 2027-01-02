#if !defined(COMPLEX_NUMBERS_H)
#define COMPLEX_NUMBERS_H

#include <cmath>

namespace complex_numbers {

class Complex {
   public:
    Complex(double real_part = 0.0, double imaginary_part = 0.0);

    double real() const;
    double imag() const;
    double abs() const;

    Complex conj() const;
    Complex conjugate() const;
    Complex exp() const;
    static Complex polar(double radius, double theta);

    Complex operator+(const Complex& other) const;
    Complex operator-(const Complex& other) const;
    Complex operator*(const Complex& other) const;
    Complex operator/(const Complex& other) const;
    bool operator==(const Complex& other) const;
    bool operator!=(const Complex& other) const;

   private:
    double real_;
    double imag_;
};

}  // namespace complex_numbers

#endif  // COMPLEX_NUMBERS_H
