import re


class PersonRequest:
    """A person request whose fields are validated on construction."""

    def __init__(self, name: str, sex: str, phoneNumber: str):
        self.name = self._validate_name(name)
        self.sex = self._validate_sex(sex)
        self.phoneNumber = self._validate_phoneNumber(phoneNumber)

    def _validate_name(self, name: str) -> str:
        """Check that the name only contains letters (plus spaces/-/') and is not empty."""
        if not isinstance(name, str):
            raise ValueError('name must be a string')
        stripped = name.strip()
        if not stripped:
            raise ValueError('name must not be empty')
        if not re.fullmatch(r"[A-Za-z][A-Za-z '\-]*", stripped):
            raise ValueError('invalid name: %s' % name)
        return name

    def _validate_sex(self, sex: str) -> str:
        """Check that the sex is one of the accepted values."""
        if not isinstance(sex, str):
            raise ValueError('sex must be a string')
        accepted = {
            'm': 'M', 'male': 'M',
            'f': 'F', 'female': 'F',
        }
        key = sex.strip().lower()
        if key not in accepted:
            raise ValueError('invalid sex: %s' % sex)
        return sex

    def _validate_phoneNumber(self, phoneNumber: str) -> str:
        """Check that the phone number consists of digits, optionally prefixed by '+'."""
        if not isinstance(phoneNumber, str):
            raise ValueError('phoneNumber must be a string')
        stripped = phoneNumber.strip()
        digits = re.sub(r'[\s\-().]', '', stripped)
        if not re.fullmatch(r'\+?\d{7,15}', digits):
            raise ValueError('invalid phoneNumber: %s' % phoneNumber)
        return phoneNumber

    def __repr__(self):
        return 'PersonRequest(name=%r, sex=%r, phoneNumber=%r)' % (
            self.name, self.sex, self.phoneNumber
        )
