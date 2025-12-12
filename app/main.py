import uvicorn

from .api import create_app
from .config import AppConfig


def build_app():
    config = AppConfig.from_env()
    return create_app(config)


def run() -> None:
    uvicorn.run(
        "app.main:build_app",
        factory=True,
        host="0.0.0.0",
        port=8000,
        reload=True,
    )


if __name__ == "__main__":
    run()

