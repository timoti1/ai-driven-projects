import math


class Thermostat:
    """Temperature target, operating mode, and simulation."""

    def __init__(self, current_temperature, target_temperature, mode):
        self.current_temperature = current_temperature
        self.target_temperature = target_temperature
        self.mode = mode

    def get_target_temperature(self):
        return self.target_temperature

    def set_target_temperature(self, temperature):
        self.target_temperature = temperature
        return None

    def get_mode(self):
        return self.mode

    def set_mode(self, mode):
        if mode not in ("heat", "cool"):
            return False
        self.mode = mode
        return True

    def auto_set_mode(self):
        self.mode = "heat" if self.current_temperature < self.target_temperature else "cool"
        return self.mode

    def auto_check_conflict(self):
        expected = "heat" if self.current_temperature < self.target_temperature else "cool"
        if self.mode != expected:
            self.mode = expected
            return False
        return True

    def simulate_operation(self):
        self.auto_set_mode()
        difference = abs(self.target_temperature - self.current_temperature)
        operations = int(math.ceil(difference))
        self.current_temperature = self.target_temperature
        return operations
