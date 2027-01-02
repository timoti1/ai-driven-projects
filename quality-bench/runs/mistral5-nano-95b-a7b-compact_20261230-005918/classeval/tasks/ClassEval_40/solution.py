class FitnessTracker:
    """BMI condition and calorie-intake calculations."""

    def __init__(self, height, weight, age, sex):
        self.height = height
        self.weight = weight
        self.age = age
        self.sex = sex
        self.BMI_std = [{"male": [20, 25]}, {"female": [19, 24]}]

    def get_BMI(self):
        return self.weight / (self.height ** 2)

    def condition_judge(self):
        bmi = self.get_BMI()
        standard = next((item[self.sex] for item in self.BMI_std if self.sex in item), [20, 25])
        if bmi < standard[0]:
            return -1
        if bmi > standard[1]:
            return 1
        return 0

    def calculate_calorie_intake(self):
        if self.sex == "male":
            bmr = 10 * self.weight + 6.25 * self.height - 5 * self.age + 5
        else:
            bmr = 10 * self.weight + 6.25 * self.height - 5 * self.age - 161
        condition = self.condition_judge()
        if condition == 1:
            return bmr * 1.2
        if condition == -1:
            return bmr * 1.6
        return bmr * 1.4
