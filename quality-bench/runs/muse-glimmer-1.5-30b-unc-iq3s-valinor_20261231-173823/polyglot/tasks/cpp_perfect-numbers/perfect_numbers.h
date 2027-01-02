#pragma once
namespace perfect_numbers {
enum class Classification { Perfect, Abundant, Deficient };
Classification classify(int);
}