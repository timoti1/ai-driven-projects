import re


class RegexUtils:
    """A small collection of regular expression helpers."""

    EMAIL_PATTERN = r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'
    PHONE_PATTERN = r'^\+?\d[\d\s\-().]{7,17}\d$'
    SENTENCE_PATTERN = r'(?<=[.!?])\s+'

    def match(self, pattern, text):
        """Return the match object of `pattern` at the start of `text` (or None)."""
        return re.match(pattern, text)

    def findall(self, pattern, text):
        """Return all non overlapping matches of `pattern` in `text`."""
        return re.findall(pattern, text)

    def split(self, pattern, text):
        """Split `text` by the given `pattern`."""
        return re.split(pattern, text)

    def sub(self, pattern, replacement, text):
        """Replace every match of `pattern` in `text` by `replacement`."""
        return re.sub(pattern, replacement, text)

    def generate_email_pattern(self):
        """Return a regular expression matching a full e-mail address."""
        return '^' + self.EMAIL_PATTERN + '$'

    def generate_phone_number_pattern(self):
        """Return a regular expression matching a phone number."""
        return self.PHONE_PATTERN

    def generate_split_sentences_pattern(self):
        """Return a regular expression used to split text into sentences."""
        return self.SENTENCE_PATTERN

    def split_sentences(self, text):
        """Split the given text into a list of sentences."""
        if text is None:
            return []
        sentences = re.split(self.generate_split_sentences_pattern(), text.strip())
        return [sentence for sentence in sentences if sentence.strip() != '']

    def validate_phone_number(self, phone_number):
        """Return True when the given phone number is valid."""
        if phone_number is None:
            return False
        return bool(re.match(self.generate_phone_number_pattern(), str(phone_number)))

    def validate_email(self, email):
        """Return True when the given e-mail address is valid."""
        if email is None:
            return False
        return bool(re.match(self.generate_email_pattern(), str(email)))

    def extract_email(self, text):
        """Return all e-mail addresses found in the given text."""
        if text is None:
            return []
        return re.findall(self.EMAIL_PATTERN, text)
