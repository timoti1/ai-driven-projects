#if !defined(COMPLEX_NUMBERS_H)
#define COMPLEX_NUMBERS_H
namespace complex_numbers {
class ComplexNumber {
 public:
  ComplexNumber(double real, double imag);
  double real() const;
  double imag() const;
  ComplexNumber operator+(const ComplexNumber& other) const;
  ComplexNumber operator-(const ComplexNumber& other) const;
  ComplexNumber operator*(const ComplexNumber& other) const;
  ComplexNumber operator/(const ComplexNumber& other) const;
  ComplexNumber add(const ComplexNumber& other) const;
  ComplexNumber sub(const ComplexNumber& other) const;
  ComplexNumber mul(const ComplexNumber& other) const;
  ComplexNumber div(const ComplexNumber& other) const;
  ComplexNumber conjugate() const;
  double abs() const;
  ComplexNumber exp() const;
 private:
  double real_;
  double imag_;
};
}
#endif
