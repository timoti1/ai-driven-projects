import re


class RegexUtils:

    def match(self, pattern, text):
        """Match a pattern against the beginning of the text."""
        return re.match(pattern, text)

    def findall(self, pattern, text):
        """Return all non-overlapping matches of the pattern."""
        return re.findall(pattern, text)

    def split(self, pattern, text):
        """Split the text by the pattern."""
        return re.split(pattern, text)

    def sub(self, pattern, replacement, text):
        """Replace occurrences of the pattern with the replacement."""
        return re.sub(pattern, replacement, text)

    def generate_email_pattern(self):
        """Return a regex pattern that matches email addresses."""
        return r'[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}'

    def generate_phone_number_pattern(self):
        """Return a regex pattern that matches phone numbers."""
        return r'\d{3}-\d{4}-\d{4}'

    def generate_split_sentences_pattern(self):
        """Return a regex pattern that splits sentences."""
        return r'[.!?]+\s+'

    def split_sentences(self, text):
        """Split the text into sentences."""
        pattern = self.generate_split_sentences_pattern()
        sentences = [s for s in re.split(pattern, text) if s.strip()]
        return sentences

    def validate_phone_number(self, phone_number):
        """Check whether the phone number matches the phone pattern."""
        pattern = self.generate_phone_number_pattern()
        return re.fullmatch(pattern, phone_number) is not None

    def extract_email(self, text):
        """Extract all email addresses from the text."""
        pattern = self.generate_email_pattern()
        return re.findall(pattern, text)