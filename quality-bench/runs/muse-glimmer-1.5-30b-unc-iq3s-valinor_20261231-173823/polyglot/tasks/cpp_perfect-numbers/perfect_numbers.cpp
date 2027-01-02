#include "perfect_numbers.h"
#include <stdexcept>
namespace perfect_numbers {
Classification classify(int n){ if(n<=0) throw std::domain_error("n"); int sum=0; for(int i=1;i<n;i++) if(n%i==0) sum+=i; if(sum==n) return Classification::Perfect; if(sum>n) return Classification::Abundant; return Classification::Deficient; }
}