"""Command-line entry point."""

import uvicorn

from .config import settings


def main() -> None:
    uvicorn.run(
        "bruno_jarvis.app:app",
        host=settings.host,
        port=settings.port,
        reload=False,
        log_level="warning",
        access_log=False,
    )


if __name__ == "__main__":
    main()
