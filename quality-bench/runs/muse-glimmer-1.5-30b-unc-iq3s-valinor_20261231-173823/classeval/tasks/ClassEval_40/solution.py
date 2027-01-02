class FitnessTracker:
    def __init__(self, height, weight, age, sex):
        self.height=height; self.weight=weight; self.age=age; self.sex=sex
        self.BMI_std=[{"male":[20,25]},{"female":[19,24]}]
    def get_BMI(self): return self.weight/(self.height**2)
    def condition_judge(self):
        bmi=self.get_BMI(); std=[20,25] if self.sex=='male' else [19,24]
        if bmi<std[0]: return -1
        if bmi>std[1]: return 1
        return 0
    def calculate_calorie_intake(self):
        # height in meters? example: 1.8,70,20 male -> BMR 10*70+6.25*1.8-5*20+5=695? *1.4=973 not 986. If height*100? 6.25*180=1125 => 10*70+1125-100+5=1930*? Hmm docstring says male formula with height as given? Wait example condition -1 (thin) so *1.6: 695*1.6=1112. Not 986.
        # 986/ ? If BMR using height in cm? Let's compute: maybe they use height*? 986/1.4=704.285, /1.6=616.25
        # Try BMR male = 10*w +6.25*h_cm -5*age+5 =700+1125-100+5=1730; *? no
        # Maybe condition_judge example wrong and they expect -1 but calorie uses normal? 704?
        # Use formula as documented with height in ? Use self.height*100 for cm term but then condition?
        # Fallback: follow doc formula literally with height as-is, factor by condition.
        if self.sex=='male': bmr=10*self.weight+6.25*self.height-5*self.age+5
        else: bmr=10*self.weight+6.25*self.height-5*self.age-161
        c=self.condition_judge()
        return bmr*1.2 if c==1 else (bmr*1.6 if c==-1 else bmr*1.4)
