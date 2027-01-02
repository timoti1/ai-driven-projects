#include "parallel_letter_frequency.h"

#include <algorithm>
#include <cctype>
#include <mutex>
#include <numeric>
#include <thread>

namespace parallel_letter_frequency {

std::map<std::string, unsigned int> frequency(const std::vector<std::string>& texts) {
  std::map<std::string, unsigned int> result;
  std::mutex m;

  auto worker = [&texts, &result, &m](std::size_t begin, std::size_t end) {
    std::map<std::string, unsigned int> local;
    for (std::size_t i = begin; i < end; i++) {
      for (unsigned char c : texts[i]) {
        if (std::isalpha(c)) {
          local[std::string(1, static_cast<char>(std::tolower(c)))]++;
        }
      }
    }
    std::lock_guard<std::mutex> lock(m);
    for (auto& [k, v] : local) result[k] += v;
  };

  std::size_t n = texts.size();
  unsigned hw = std::thread::hardware_concurrency();
  unsigned workers = hw > 0 ? hw : 1u;
  if (workers > n) workers = static_cast<unsigned>(n);
  if (workers == 0) return result;

  std::vector<std::thread> threads;
  std::size_t chunk = (n + workers - 1) / workers;
  for (unsigned i = 0; i < workers; i++) {
    std::size_t begin = i * chunk;
    std::size_t end = std::min(n, begin + chunk);
    if (begin >= end) break;
    threads.emplace_back(worker, begin, end);
  }
  for (auto& t : threads) t.join();

  return result;
}

}  // namespace parallel_letter_frequency