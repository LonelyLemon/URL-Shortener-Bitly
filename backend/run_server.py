import uvicorn
from src.core.config import settings


def main():
    uvicorn.run(
        app="src.main:app",
        host="0.0.0.0",
        port=9000,
        reload=settings.ENVIRONMENT.is_debug,
        workers=1,
    )


if __name__ == "__main__":
    main()
