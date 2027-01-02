#if !defined(SPACE_AGE_H)
#define SPACE_AGE_H

namespace space_age {

class space_age {
   public:
    explicit space_age(long long seconds);

    long long seconds() const;

    double earth_years() const;
    double mercury_years() const;
    double venus_years() const;
    double mars_years() const;
    double jupiter_years() const;
    double saturn_years() const;
    double uranus_years() const;
    double neptune_years() const;

   private:
    long long seconds_;
};

}  // namespace space_age

#endif  // SPACE_AGE_H
