import re


class PersonRequest:
    """Validate and normalize a person's contact request fields."""

    def __init__(self, name: str, sex: str, phoneNumber: str):
        self.name = self._validate_name(name)
        self.sex = self._validate_sex(sex)
        self.phoneNumber = self._validate_phoneNumber(phoneNumber)

    def _validate_name(self, name: str) -> str:
        name = str(name).strip()
        if not name or not re.fullmatch(r"[A-Za-z]+(?:[ '-][A-Za-z]+)*", name):
            raise ValueError("Invalid name")
        return name

    def _validate_sex(self, sex: str) -> str:
        sex = str(sex).strip().lower()
        if sex not in {"male", "female", "m", "f"}:
            raise ValueError("Invalid sex")
        return sex

    def _validate_phoneNumber(self, phoneNumber: str) -> str:
        phoneNumber = str(phoneNumber).strip()
        digits = re.sub(r"[\s()-]", "", phoneNumber)
        if not re.fullmatch(r"\+?\d{7,15}", digits):
            raise ValueError("Invalid phone number")
        return phoneNumber
