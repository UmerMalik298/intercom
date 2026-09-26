class DomainException(Exception):
    """Base domain exception."""
    pass

class RoomNotFoundException(DomainException):
    def __init__(self, room_name: str):
        super().__init__(f"Room '{room_name}' does not exist.")
        self.room_name = room_name

class RoomAlreadyExistsException(DomainException):
    def __init__(self, room_name: str):
        super().__init__(f"Room '{room_name}' already exists.")
        self.room_name = room_name

class MediaGatewayException(DomainException):
    def __init__(self, message: str):
        super().__init__(f"Media Server Gateway Error: {message}")
