class WeatherSystem:
    """
    This is a class representing a weather system that provides functionality to query weather information for a specific city and convert temperature units between Celsius and Fahrenheit.
    """

    def __init__(self, city) -> None:
        """
        Initialize the weather system with a city name.
        """
        self.temperature = None
        self.weather = None
        self.city = city
        self.weather_list = {}

    def query(self, weather_list, tmp_units='celsius'):
        """
        Query the weather and temperature of the city, converting the
        temperature units based on the input parameter.
        """
        self.weather_list = weather_list
        if self.city not in weather_list:
            return None
        info = weather_list[self.city]
        weather = info.get('weather')
        temperature = info.get('temperature')
        source_units = info.get('temperature units', 'celsius')
        if source_units != tmp_units:
            if tmp_units == 'fahrenheit':
                temperature = temperature * 9 / 5 + 32
            else:
                temperature = (temperature - 32) * 5 / 9
        self.weather = weather
        self.temperature = temperature
        return (temperature, weather)

    def set_city(self, city):
        """
        Set the city of the weather system.
        """
        self.city = city

    def celsius_to_fahrenheit(self):
        """
        Convert the temperature from Celsius to Fahrenheit.
        """
        self.temperature = self.temperature * 9 / 5 + 32
        return self.temperature

    def fahrenheit_to_celsius(self):
        """
        Convert the temperature from Fahrenheit to Celsius.
        """
        self.temperature = (self.temperature - 32) * 5 / 9
        return self.temperature