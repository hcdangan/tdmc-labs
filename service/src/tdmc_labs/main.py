"""Console entry point: run the service with uvicorn."""

from __future__ import annotations

import uvicorn

from tdmc_labs.config import get_settings


def main() -> None:
    settings = get_settings()
    uvicorn.run(
        "tdmc_labs.api.app:app",
        host=settings.api_host,
        port=settings.api_port,
        log_level=settings.log_level.lower(),
        reload=False,
    )


if __name__ == "__main__":
    main()
