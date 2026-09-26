from fastapi import APIRouter, Depends, HTTPException

from backend.src.application.dtos.auth_dtos import LoginRequestDTO, LoginResponseDTO
from backend.src.domain.entities.security import SecurityPrincipal
from backend.src.infrastructure.security.supabase_auth import SupabaseAuthService
from backend.src.presentation.api.dependencies import (
    get_auth_service,
    get_current_principal,
)

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/login", response_model=LoginResponseDTO)
async def login(
    body: LoginRequestDTO,
    auth_service: SupabaseAuthService = Depends(get_auth_service),
):
    try:
        result = auth_service.sign_in(body.email, body.password)
        principal = auth_service.from_access_token(result["access_token"])
        auth_service.audit(principal, "auth.login")
        return result
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=401, detail="Invalid email or password") from exc


@router.get("/me")
async def me(principal: SecurityPrincipal = Depends(get_current_principal)):
    return SupabaseAuthService.serialize(principal)
