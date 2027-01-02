class PersonRequest:

    def __init__(self, name: str, sex: str, phoneNumber: str):
        self.name = self._validate_name(name)
        self.sex = self._validate_sex(sex)
        self.phoneNumber = self._validate_phoneNumber(phoneNumber)

    def _validate_name(self, name: str) -> str:
        """
        Validate the name: it must be a non-empty string.
        """
        if not isinstance(name, str) or not name.strip():
            raise ValueError('Invalid name')
        return name

    def _validate_sex(self, sex: str) -> str:
        """
        Validate the sex: it must be 'male' or 'female'.
        """
        if not isinstance(sex, str) or sex.lower() not in ('male', 'female'):
            raise ValueError('Invalid sex')
        return sex

    def _validate_phoneNumber(self, phoneNumber: str) -> str:
        """
        Validate the phone number: it must be an 11-digit string.
        """
        if not isinstance(phoneNumber, str) or not phoneNumber.isdigit() or len(phoneNumber) != 11:
            raise ValueError('Invalid phone number')
        return phoneNumber