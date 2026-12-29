class ContactAlreadyExistsException(Exception):
    def __init__(self, message: str):
        self.message: str = message
        super().__init__(self.message)

    def __str__(self) -> str:
        return self.message


class ContactNotFoundException(Exception):
    def __init__(self, message: str):
        self.message: str = message
        super().__init__(self.message)

    def __str__(self) -> str:
        return self.message


class UserAlreadyExistsException(Exception):
    def __init__(self, message: str):
        self.message: str = message
        super().__init__(self.message)

    def __str__(self) -> str:
        return self.message


class InvalidCredentialsException(Exception):
    def __init__(self, message: str):
        self.message: str = message
        super().__init__(self.message)

    def __str__(self) -> str:
        return self.message


class GoBackException(Exception):
    def __init__(self, message: str):
        self.message: str = message
        super().__init__(self.message)

    def __str__(self) -> str:
        return self.message


class TooManyLoginAttemptsException(Exception):
    def __init__(self, message: str):
        self.message: str = message
        super().__init__(self.message)

    def __str__(self) -> str:
        return self.message