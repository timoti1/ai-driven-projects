import time
import math


class Thermostat:
    def __init__(self, current_temperature, target_temperature, mode):
        self.current_temperature = current_temperature
        self.target_temperature = target_temperature
        self.mode = mode

    def get_target_temperature(self):
        return self.target_temperature

    def set_target_temperature(self, temperature):
        self.target_temperature = temperature

    def get_mode(self):
        return self.mode

    def set_mode(self, mode):
        if mode not in ('heat', 'cool'):
            raise ValueError('Mode must be heat or cool')
        self.mode = mode

    def auto_set_mode(self):
        self.mode = 'heat' if self.current_temperature < self.target_temperature else 'cool'

    def auto_check_conflict(self):
        needed_mode = 'heat' if self.current_temperature < self.target_temperature else 'cool'
        if self.mode != needed_mode:
            self.auto_set_mode()
            return False
        return True

    def simulate_operation(self):
        self.auto_set_mode()
        steps = math.ceil(abs(self.target_temperature - self.current_temperature))
        self.current_temperature = self.target_temperature
        return steps
