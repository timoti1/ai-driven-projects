class BinaryDataProcessor:
    def __init__(self, binary_string):
        self.binary_string = binary_string
        self.clean_non_binary_chars()

    def clean_non_binary_chars(self):
        self.binary_string = "".join(
            char for char in str(self.binary_string) if char in "01"
        )
        return self.binary_string

    def calculate_binary_info(self):
        return {
            "length": len(self.binary_string),
            "ones": self.binary_string.count("1"),
            "zeros": self.binary_string.count("0"),
        }

    def convert_to_ascii(self):
        chars = []
        for index in range(0, len(self.binary_string), 8):
            chunk = self.binary_string[index:index + 8]
            if len(chunk) == 8:
                chars.append(chr(int(chunk, 2)))
        return "".join(chars)

    def convert_to_utf8(self):
        text = self.convert_to_ascii()
        return text.encode("utf-8")
