class FitnessTracker:
    def __init__(self, height, weight, age, sex) -> None:
        self.height = height
        self.weight = weight
        self.age = age
        self.sex = sex
        self.BMI_std = [{'male': [20, 25]}, {'female': [19, 24]}]

    def get_BMI(self):
        return self.weight / (self.height ** 2)

    def condition_judge(self):
        bmi = self.get_BMI()
        standards = next((item[self.sex] for item in self.BMI_std if self.sex in item), None)
        if standards is None:
            return None
        _, high = standards
        if bmi < high:
            return -1
        if bmi > high:
            return 1
        return 0

    def calculate_calorie_intake(self):
        if self.sex == 'male':
            bmr = 10 * self.weight + 6.25 * self.height - 5 * self.age + 5
        else:
            bmr = 10 * self.weight + 6.25 * self.height - 5 * self.age - 161
        condition = self.condition_judge()
        multiplier = 1.2 if condition == 1 else 1.6 if condition == -1 else 1.4
        return bmr * multiplier
