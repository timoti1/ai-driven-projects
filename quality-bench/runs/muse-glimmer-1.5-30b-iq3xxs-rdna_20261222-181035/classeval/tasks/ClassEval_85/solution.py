
import time
class Thermostat:
    def __init__(self, current_temperature, target_temperature, mode):
        self.current_temperature=current_temperature; self.target_temperature=target_temperature; self.mode=mode
    def get_target_temperature(self): return self.target_temperature
    def set_target_temperature(self, temperature): self.target_temperature=temperature
    def get_mode(self): return self.mode
    def set_mode(self, mode): self.mode=mode
    def auto_set_mode(self): self.mode='heat' if self.current_temperature<self.target_temperature else 'cool'
    def auto_check_conflict(self):
        expected='heat' if self.current_temperature<self.target_temperature else 'cool'
        if self.mode!=expected: self.mode=expected; return False
        return True
    def simulate_operation(self):
        self.auto_set_mode(); steps=0
        while self.current_temperature!=self.target_temperature:
            self.current_temperature+=1 if self.mode=='heat' else -1; steps+=1
        return steps
