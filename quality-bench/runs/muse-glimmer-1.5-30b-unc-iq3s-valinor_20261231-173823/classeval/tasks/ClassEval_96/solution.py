class WeatherSystem:
    def __init__(self, city): self.temperature=None; self.weather=None; self.city=city; self.weather_list={}
    def query(self, weather_list, tmp_units='celsius'):
        self.weather_list=weather_list
        info=weather_list.get(self.city)
        if not info: return (None, None)
        self.weather=info.get('weather'); self.temperature=info.get('temperature')
        unit=info.get('temperature units','celsius')
        if tmp_units=='fahrenheit' and unit=='celsius': return (self.celsius_to_fahrenheit(), self.weather)
        if tmp_units=='celsius' and unit=='fahrenheit': return (self.fahrenheit_to_celsius(), self.weather)
        return (self.temperature, self.weather)
    def set_city(self, city): self.city=city
    def celsius_to_fahrenheit(self): return self.temperature*9/5+32
    def fahrenheit_to_celsius(self): return (self.temperature-32)*5/9
