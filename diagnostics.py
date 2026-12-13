"""Source diagnostics shared by the compiler stages."""


class TinyError(Exception):
    def __init__(self, stage, line, message):
        super().__init__(f"{stage} error on line {line}: {message}")
