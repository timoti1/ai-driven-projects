import re


class RegexUtils:
    """Regular-expression helpers and common validators/extractors."""

    def match(self, pattern, text):
        return re.match(pattern, text)

    def findall(self, pattern, text):
        return re.findall(pattern, text)

    def split(self, pattern, text):
        return re.split(pattern, text)

    def sub(self, pattern, replacement, text):
        return re.sub(pattern, replacement, text)

    def generate_email_pattern(self):
        return r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"

    def generate_phone_number_pattern(self):
        return r"^1[3-9]\d{9}$"

    def generate_split_sentences_pattern(self):
        return r"(?<=[.!?])\s+"

    def split_sentences(self, text):
        return [sentence for sentence in self.split(self.generate_split_sentences_pattern(), text) if sentence]

    def validate_phone_number(self, phone_number):
        return re.fullmatch(self.generate_phone_number_pattern(), str(phone_number)) is not None

    def extract_email(self, text):
        return self.findall(self.generate_email_pattern(), text)
