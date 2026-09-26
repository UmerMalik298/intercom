# app/main.py
# Backward-compatibility facade pointing to Clean Architecture presentation app
from backend.src.presentation.app import app

__all__ = ["app"]