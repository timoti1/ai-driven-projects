import time


class Thermostat:
    """
    The class manages temperature control, including setting and retrieving the target temperature, adjusting the mode, and simulating temperature operation.
    """

    def __init__(self, current_temperature, target_temperature, mode):
        """
        Initialize instances of the Thermostat class.
        """
        self.current_temperature = current_temperature
        self.target_temperature = target_temperature
        self.mode = mode

    def get_target_temperature(self):
        """
        Get the target temperature.
        """
        return self.target_temperature

    def set_target_temperature(self, temperature):
        """
        Set the target temperature.
        """
        self.target_temperature = temperature

    def get_mode(self):
        """
        Get the current work mode.
        """
        return self.mode

    def set_mode(self, mode):
        """
        Set the work mode, only 'heat' or 'cool'.
        """
        if mode in ('heat', 'cool'):
            self.mode = mode

    def auto_set_mode(self):
        """
        Set the operating mode by comparing the current and target
        temperatures.
        """
        if self.current_temperature < self.target_temperature:
            self.mode = 'heat'
        else:
            self.mode = 'cool'

    def auto_check_conflict(self):
        """
        Check for a conflict between the mode and the temperature
        relationship; adjust the mode if there is a conflict.
        Returns True if no conflict, False otherwise.
        """
        if self.current_temperature < self.target_temperature:
            if self.mode == 'heat':
                return True
            self.mode = 'heat'
            return False
        if self.current_temperature > self.target_temperature:
            if self.mode == 'cool':
                return True
            self.mode = 'cool'
            return False
        return True

    def simulate_operation(self):
        """
        Simulate the operation: set the mode automatically, then adjust the
        current temperature until the target is reached.
        Returns the number of steps taken.
        """
        self.auto_set_mode()
        steps = 0
        while steps < 100000:
            if self.mode == 'heat':
                if self.current_temperature >= self.target_temperature:
                    break
                self.current_temperature += 1.0
            else:
                if self.current_temperature <= self.target_temperature:
                    break
                self.current_temperature -= 1.0
            steps += 1
        return steps