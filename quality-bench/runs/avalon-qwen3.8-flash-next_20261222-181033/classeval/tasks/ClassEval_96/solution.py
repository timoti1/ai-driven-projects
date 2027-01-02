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
        Query the weather system for the weather and temperature of the city, and convert the temperature units based on the input parameter.
        :param weather_list: a dictionary of weather information for different cities, dict.
        :param tmp_units: the temperature units to convert to, str.
        :return: the temperature and weather of the city, tuple.
        >>> weatherSystem = WeatherSystem('New York')
        >>> weather_list = {'New York': {'weather': 'sunny','temperature': 27,'temperature units': 'celsius'},'Beijing': {'weather': 'cloudy','temperature': 23,'temperature units': 'celsius'}}
        >>> weatherSystem.query(weather_list)
        (27, 'sunny')
        """
        self.weather_list = weather_list
        information = None

        if isinstance(weather_list, dict):
            information = weather_list.get(self.city)
        else:
            for entry in weather_list:
                if entry.get('city') == self.city:
                    information = entry
                    break

        if information is None:
            self.temperature = None
            self.weather = None
            return None

        self.weather = information.get('weather')
        temperature = information.get('temperature')
        units = information.get('temperature units', 'celsius')
        target = tmp_units or 'celsius'

        if units != target:
            temperature = self.convert(temperature, units, target)

        self.temperature = temperature
        return (self.temperature, self.weather)

    @staticmethod
    def convert(temperature, units_from, units_to):
        """Convert a temperature between celsius, fahrenheit and kelvin."""
        if units_from == units_to:
            return temperature

        if units_from == 'celsius' and units_to == 'fahrenheit':
            return temperature * 9 / 5 + 32
        if units_from == 'fahrenheit' and units_to == 'celsius':
            return (temperature - 32) * 5 / 9
        if units_from == 'celsius' and units_to == 'kelvin':
            return temperature + 273.15
        if units_from == 'kelvin' and units_to == 'celsius':
            return temperature - 273.15
        if units_from == 'fahrenheit' and units_to == 'kelvin':
            return (temperature - 32) * 5 / 9 + 273.15
        if units_from == 'kelvin' and units_to == 'fahrenheit':
            return (temperature - 273.15) * 9 / 5 + 32
        return temperature

    def set_city(self, city):
        """
        Set the city of the weather system.
        :param city: the city to set, str.
        :return: None
        >>> weatherSystem = WeatherSystem('New York')
        >>> weatherSystem.set_city('Beijing')
        >>> weatherSystem.city
        'Beijing'
        """
        self.city = city
        self.temperature = None
        self.weather = None
        return None

    def celsius_to_fahrenheit(self):
        """
        Convert the temperature from Celsius to Fahrenheit.
        :return: the temperature in Fahrenheit, float.
        >>> weatherSystem = WeatherSystem('New York')
        >>> weatherSystem.temperature = 27
        >>> weatherSystem.celsius_to_fahrenheit()
        80.6
        """
        if self.temperature is None:
            return None
        self.temperature = self.temperature * 9 / 5 + 32
        return self.temperature

    def fahrenheit_to_celsius(self):
        """
        Convert the temperature from Fahrenheit to Celsius.
        :return: the temperature in Celsius, float.
        >>> weatherSystem = WeatherSystem('New York')
        >>> weatherSystem.temperature = 80.6
        >>> weatherSystem.fahrenheit_to_celsius()
        26.999999999999996
        """
        if self.temperature is None:
            return None
        self.temperature = (self.temperature - 32) * 5 / 9
        return self.temperature
