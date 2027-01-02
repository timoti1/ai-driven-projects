class PersonRequest:
    def __init__(self, name: str, sex: str, phoneNumber: str):
        self.name=self._validate_name(name); self.sex=self._validate_sex(sex); self.phoneNumber=self._validate_phoneNumber(phoneNumber)
    def _validate_name(self, name: str) -> str:
        if not isinstance(name,str) or not name.strip(): raise ValueError('invalid name')
        return name
    def _validate_sex(self, sex: str) -> str:
        if sex not in ('male','female','Male','Female','M','F'): raise ValueError('invalid sex')
        return sex
    def _validate_phoneNumber(self, phoneNumber: str) -> str:
        if not isinstance(phoneNumber,str) or not phoneNumber.isdigit() or len(phoneNumber)<7: raise ValueError('invalid phone')
        return phoneNumber
