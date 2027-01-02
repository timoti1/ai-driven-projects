#if !defined(CLOCK_H)
#define CLOCK_H

#include <ostream>
#include <string>

namespace date_independent {

class clock {
   public:
    static clock at(int hours, int minutes = 0);

    clock& plus(int minutes);
    clock& minus(int minutes);

    bool operator==(const clock& other) const;
    bool operator!=(const clock& other) const;

    friend std::ostream& operator<<(std::ostream& out, const clock& value);

    std::string to_string() const;

   private:
    clock(int total_minutes);

    void normalize();

    int minutes_;
};

}  // namespace date_independent

#endif  // CLOCK_H
