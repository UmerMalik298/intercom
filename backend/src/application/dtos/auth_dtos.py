from pydantic import BaseModel
from typing import List


class LoginRequestDTO(BaseModel):
    email: str
    password: str


class AuthenticatedUserDTO(BaseModel):
    id: str
    display_name: str
    role: str
    assigned_rooms: List[str] = []


class LoginResponseDTO(BaseModel):
    access_token: str
    refresh_token: str
    expires_in: int
    user: AuthenticatedUserDTO
