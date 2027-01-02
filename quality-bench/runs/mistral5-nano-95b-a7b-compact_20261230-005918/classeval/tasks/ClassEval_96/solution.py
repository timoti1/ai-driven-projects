class WeatherSystem:
    """City weather lookup and temperature conversion."""

    def __init__(self, city):
        self.temperature = None
        self.weather = None
        self.city = city
        self.weather_list = {}

    def query(self, weather_list, tmp_units="celsius"):
        self.weather_list = weather_list
        information = weather_list.get(self.city)
        if information is None:
            return False
        temperature = information["temperature"]
        source_units = information.get("temperature units", "celsius")
        if source_units == tmp_units:
            converted = temperature
        elif source_units == "celsius" and tmp_units == "fahrenheit":
            converted = temperature * 9 / 5 + 32
        elif source_units == "fahrenheit" and tmp_units == "celsius":
            converted = (temperature - 32) * 5 / 9
        else:
            return False
        self.temperature = converted
        self.weather = information["weather"]
        return self.temperature, self.weather

    def set_city(self, city):
        self.city = city
        return None

    def celsius_to_fahrenheit(self):
        return self.temperature * 9 / 5 + 32

    def fahrenheit_to_celsius(self):
        return (self.temperature - 32) * 5 / 9
