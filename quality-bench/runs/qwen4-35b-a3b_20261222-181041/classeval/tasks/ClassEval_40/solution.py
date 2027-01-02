class FitnessTracker:
    """
    This is a class as fitness tracker that implements to calculate BMI (Body Mass Index) and calorie intake based on the user's height, weight, age, and sex.
    """

    def __init__(self, height, weight, age, sex) -> None:
        """
        Initialize the class with height, weight, age, and sex, and calculate the BMI standard based on sex.
        """
        self.height = height
        self.weight = weight
        self.age = age
        self.sex = sex
        self.BMI_std = [
            {"male": [20, 25]},
            {"female": [19, 24]}
        ]

    def get_BMI(self):
        """
        Calculate the BMI based on the height and weight.
        """
        return self.weight / (self.height * self.height)

    def _get_std(self):
        for std in self.BMI_std:
            if self.sex in std:
                return std[self.sex]
        return [20, 25]

    def condition_judge(self):
        """
        Judge the condition of the user based on the BMI standard.
        Returns 1 if too fat, -1 if too thin, 0 if normal.
        """
        bmi = self.get_BMI()
        low, high = self._get_std()
        if bmi > high:
            return 1
        if bmi < high:
            return -1
        return 0

    def calculate_calorie_intake(self):
        """
        Calculate the calorie intake based on the user's condition and BMR.
        """
        if self.sex == 'male':
            bmr = 10 * self.weight + 6.25 * self.height - 5 * self.age + 5
        else:
            bmr = 10 * self.weight + 6.25 * self.height - 5 * self.age - 161
        condition = self.condition_judge()
        if condition == 1:
            return bmr * 1.2
        if condition == -1:
            return bmr * 1.6
        return bmr * 1.4