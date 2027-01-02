#if !defined(COMPLEX_NUMBERS_H)
#define COMPLEX_NUMBERS_H

namespace complex_numbers {

class ComplexNumber {
 public:
  ComplexNumber(double real, double imaginary);
  ComplexNumber operator+(const ComplexNumber& other) const;
  ComplexNumber operator-(const ComplexNumber& other) const;
  ComplexNumber operator*(const ComplexNumber& other) const;
  ComplexNumber operator/(const ComplexNumber& other) const;
  ComplexNumber conjugate() const;
  double abs() const;
  ComplexNumber exp() const;
  double real() const;
  double imaginary() const;

 private:
  double real_;
  double imaginary_;
};

}  // namespace complex_numbers

#endif  // COMPLEX_NUMBERS_H
