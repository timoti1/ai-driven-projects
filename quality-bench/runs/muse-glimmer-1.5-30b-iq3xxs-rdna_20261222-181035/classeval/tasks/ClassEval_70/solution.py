
class PersonRequest:
    def __init__(self, name: str, sex: str, phoneNumber: str):
        self.name=self._validate_name(name); self.sex=self._validate_sex(sex); self.phoneNumber=self._validate_phoneNumber(phoneNumber)
    def _validate_name(self, name: str) -> str:
        if not isinstance(name,str) or not name.strip(): raise ValueError("Invalid name")
        return name
    def _validate_sex(self, sex: str) -> str:
        if sex not in ('male','female','M','F','Male','Female'): raise ValueError("Invalid sex")
        return sex
    def _validate_phoneNumber(self, phoneNumber: str) -> str:
        if not isinstance(phoneNumber,str) or not phoneNumber.isdigit(): raise ValueError("Invalid phone number")
        return phoneNumber
