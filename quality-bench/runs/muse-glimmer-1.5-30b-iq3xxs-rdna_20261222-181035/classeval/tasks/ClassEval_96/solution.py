
class WeatherSystem:
    def __init__(self, city): self.city=city; self.temperature=None; self.weather=None; self.weather_list={}
    def query(self, weather_list, tmp_units='celsius'):
        info=weather_list.get(self.city)
        if not info: return (None,None)
        temp=info['temperature']
        if info.get('temperature units','celsius')!=tmp_units:
            temp= temp*9/5+32 if tmp_units=='fahrenheit' else (temp-32)*5/9
        self.temperature=temp; self.weather=info['weather']; return (temp, self.weather)
    def set_city(self, city): self.city=city
    def celsius_to_fahrenheit(self): self.temperature=self.temperature*9/5+32; return self.temperature
    def fahrenheit_to_celsius(self): self.temperature=(self.temperature-32)*5/9; return self.temperature
