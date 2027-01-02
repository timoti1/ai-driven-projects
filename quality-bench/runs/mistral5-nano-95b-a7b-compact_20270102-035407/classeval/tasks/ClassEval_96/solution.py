class WeatherSystem:
    def __init__(self, city) -> None:
        self.temperature = None
        self.weather = None
        self.city = city
        self.weather_list = {}

    def query(self, weather_list, tmp_units='celsius'):
        self.weather_list = weather_list
        info = weather_list.get(self.city)
        if info is None:
            return None
        self.weather = info.get('weather')
        temperature = info.get('temperature')
        source_units = info.get('temperature units', 'celsius')
        if source_units != tmp_units:
            if source_units == 'celsius' and tmp_units == 'fahrenheit':
                temperature = temperature * 9 / 5 + 32
            elif source_units == 'fahrenheit' and tmp_units == 'celsius':
                temperature = (temperature - 32) * 5 / 9
        self.temperature = temperature
        return temperature, self.weather

    def set_city(self, city):
        self.city = city

    def celsius_to_fahrenheit(self):
        return self.temperature * 9 / 5 + 32

    def fahrenheit_to_celsius(self):
        return (self.temperature - 32) * 5 / 9
