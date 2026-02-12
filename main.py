from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
import httpx
import os
import logging
from dotenv import load_dotenv

# -------------------------------------------------
# Load env
# -------------------------------------------------
load_dotenv()

# -------------------------------------------------
# Logging setup
# -------------------------------------------------
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger("eps-proxy")



# -------------------------------------------------
# Startup check
# -------------------------------------------------
@asynccontextmanager
async def lifespan(app: FastAPI):

    # ---- STARTUP ----
    missing = []
    for key in ["TOKEN", "USER_ID", "PASSWORD"]:
        if not os.getenv(key):
            missing.append(key)

    if missing:
        logger.critical(f"Missing ENV variables: {missing}")
    else:
        logger.info("All EPS env variables loaded successfully")

    yield

    # ---- SHUTDOWN ----
    logger.info("Shutting down EPS proxy service")

# -------------------------------------------------
# App
# -------------------------------------------------
app = FastAPI(lifespan=lifespan)

# -------------------------------------------------
# CORS
# -------------------------------------------------
origins = [
    "https://deepikachadha.com",
    "https://kapdadori.com",
    "https://www.deepikachadhaofficial.com",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)





# -------------------------------------------------
# Global error handler
# -------------------------------------------------
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.exception(f"Unhandled exception on {request.url}")
    return JSONResponse(
        status_code=500,
        content={"error": "Internal server error"},
    )


# -------------------------------------------------
# API Route
# -------------------------------------------------
@app.get("/track/{awb}")
async def get_eps_tracking(awb: str):

    logger.info(f"Tracking request for AWB={awb}")

    eps_url = "http://api.epspl.co.in/api/Client/TrackingDetail"

    params = {
        "Token": os.getenv("TOKEN"),
        "UserID": os.getenv("USER_ID"),
        "Password": os.getenv("PASSWORD"),
        "AwbNo": awb,
        "Type": "json",
    }

    try:
        async with httpx.AsyncClient(timeout=20) as client:
            response = await client.get(eps_url, params=params)

        logger.info(
            f"EPS responded {response.status_code} for AWB={awb}"
        )

        response.raise_for_status()

        data = response.json()

        if not data.get("TrackDetail"):
            logger.warning(f"No tracking found for AWB={awb}")
            raise HTTPException(status_code=404, detail="Tracking not found")

        return data

    except httpx.TimeoutException:
        logger.error(f"Timeout calling EPS for AWB={awb}")
        raise HTTPException(status_code=504, detail="EPS timeout")

    except httpx.HTTPStatusError as e:
        logger.error(
            f"EPS HTTP error status={e.response.status_code} AWB={awb}"
        )
        raise HTTPException(status_code=502, detail="EPS service error")

    except Exception as e:
        logger.exception(f"Unexpected error for AWB={awb}")
        raise HTTPException(status_code=500, detail="Internal server error")
