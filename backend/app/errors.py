class InvalidQueryError(ValueError):
    """The user aksed for something invalid. Maps to 400"""

    def __init__(self, code: str, field: str, message: str) -> None:
        super().__init__(message)
        self.code = code
        self.field = field
        self.message = message
