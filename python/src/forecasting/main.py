"""ASGI entry point: `uvicorn forecasting.main:app`."""

from forecasting.adapters.api.app import create_app

app = create_app()
