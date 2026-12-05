import io

from dotenv import load_dotenv
load_dotenv()

from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from PIL import Image, UnidentifiedImageError

# Market prices and dropdown options
from app.market_prices import (
    fetch_market_prices,
    fetch_market_filter_options
)

# Disease detection recommendations
from app.recommendations import get_recommendations

# Crop recommendation
from crop_predict import predict_crop, get_feature_importance

# Agricultural advisory
from app.advisory import get_crop_advisory

# Soil analysis
from soil_analysis import analyze_soil

# Labour Marketplace, Authentication and SQLite
from app.database import Base, engine
from app import (
    labour_models,
    auth_models,
    equipment_models,
    crop_market_models,
    order_models,
    payment_models
)

from app.labour_routes import router as labour_router
from app.auth_routes import router as auth_router
from app.equipment_routes import router as equipment_router
from app.crop_market_routes import router as crop_market_router
from app.order_routes import router as order_router
from app.payment_routes import router as payment_router


# ==========================================
# CONFIGURATION
# ==========================================

MAX_FILE_SIZE = 5 * 1024 * 1024

ALLOWED_TYPES = [
    "image/jpeg",
    "image/png",
    "image/webp"
]


# ==========================================
# REQUEST MODELS
# ==========================================

class CropRequest(BaseModel):

    state: str = Field(min_length=2, max_length=80)
    district: str = Field(min_length=2, max_length=80)

    season: str = Field(
        pattern="^(Kharif|Rabi|Zaid)$"
    )

    nitrogen: float = Field(ge=0, le=200)
    phosphorus: float = Field(ge=0, le=200)
    potassium: float = Field(ge=0, le=250)

    temperature: float = Field(ge=-10, le=60)
    humidity: float = Field(ge=0, le=100)

    ph: float = Field(ge=0, le=14)
    rainfall: float = Field(ge=0, le=1000)


class SoilAnalysisRequest(BaseModel):

    ph: float = Field(ge=0, le=14)
    nitrogen: float = Field(ge=0, le=10000)
    phosphorus: float = Field(ge=0, le=10000)
    potassium: float = Field(ge=0, le=10000)
    organic_carbon: float = Field(ge=0, le=100)


# ==========================================
# FASTAPI APPLICATION
# ==========================================

app = FastAPI(
    title="Smart Agriculture AI",
    description=(
        "AI-powered crop recommendation, soil screening, "
        "agricultural advisory, disease detection, "
        "market price intelligence, labour marketplace "
        "and farmer-buyer marketplace."
    ),
    version="2.5.0"
)


# ==========================================
# DATABASE INITIALIZATION
# ==========================================

Base.metadata.create_all(bind=engine)


# ==========================================
# CORS CONFIGURATION
# ==========================================

# ==========================================
# CORS CONFIGURATION
# ==========================================

ALLOWED_ORIGINS = [
    "https://smartagri-2-q2mw.onrender.com",
    "http://localhost:5173",
    "http://127.0.0.1:5173",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["*"],
)


# ==========================================
# REGISTER API ROUTERS
# ==========================================

app.include_router(auth_router)
app.include_router(labour_router)
app.include_router(equipment_router)
app.include_router(crop_market_router)
app.include_router(order_router)
app.include_router(payment_router)


# ==========================================
# HOME
# ==========================================

@app.get("/")
async def home():

    return {
        "success": True,
        "message": "Smart Agriculture AI Backend",
        "status": "running",

        "services": [
            "Plant Disease Detection",
            "Crop Recommendation",
            "Regional Agricultural Advisory",
            "Soil Analysis",
            "Market Price Intelligence",
            "Labour Marketplace"
        ]
    }


# ==========================================
# HEALTH CHECK
# ==========================================

@app.get("/health")
async def health():

    return {
        "success": True,
        "status": "healthy",

        "services": {
            "disease_detection": "available",
            "crop_recommendation": "available",
            "agricultural_advisory": "available",
            "soil_analysis": "available",
            "market_prices": "available",
            "market_options": "available",
            "labour_marketplace": "available",
            "database": "connected"
        }
    }


# ==========================================
# SOIL ANALYSIS
# ==========================================

@app.post("/api/soil-analysis")
async def soil_analysis(data: SoilAnalysisRequest):

    try:

        result = analyze_soil(
            ph=data.ph,
            nitrogen=data.nitrogen,
            phosphorus=data.phosphorus,
            potassium=data.potassium,
            organic_carbon=data.organic_carbon
        )

        return result

    except ValueError as error:

        raise HTTPException(
            status_code=422,
            detail=str(error)
        )

    except Exception as error:

        print("Soil analysis error:", str(error))

        raise HTTPException(
            status_code=500,
            detail="Soil analysis failed."
        )


# ==========================================
# PLANT DISEASE DETECTION
# ==========================================

@app.post("/api/disease-detection")
async def disease_detection(file: UploadFile = File(...)):

    # --------------------------------------
    # VALIDATE IMAGE TYPE
    # --------------------------------------

    if file.content_type not in ALLOWED_TYPES:

        raise HTTPException(
            status_code=400,
            detail="Only JPG, PNG and WEBP images are supported."
        )

    # --------------------------------------
    # READ IMAGE
    # --------------------------------------

    contents = await file.read()

    if not contents:

        raise HTTPException(
            status_code=400,
            detail="Uploaded image is empty."
        )

    # --------------------------------------
    # VALIDATE FILE SIZE
    # --------------------------------------

    if len(contents) > MAX_FILE_SIZE:

        raise HTTPException(
            status_code=413,
            detail="Image size must not exceed 5 MB."
        )

    # --------------------------------------
    # VALIDATE IMAGE
    # --------------------------------------

    try:

        image = Image.open(
            io.BytesIO(contents)
        )

        image.verify()

        image = Image.open(
            io.BytesIO(contents)
        ).convert("RGB")

    except (
        UnidentifiedImageError,
        OSError,
        ValueError
    ):

        raise HTTPException(
            status_code=400,
            detail="Invalid or corrupted image."
        )

    # --------------------------------------
    # LAZY LOAD DISEASE MODEL
    # --------------------------------------

    try:

        # Import only when disease detection is requested
        from predict import predict_disease

        result = predict_disease(image)

        recommendations = get_recommendations(
            result["prediction"]
        )

    except Exception as error:

        print("Disease prediction error:", str(error))

        raise HTTPException(
            status_code=500,
            detail="Disease prediction failed."
        )

    # --------------------------------------
    # RESPONSE
    # --------------------------------------

    return {

        "success": True,

        "filename": file.filename,

        "image_dimensions": {
            "width": image.width,
            "height": image.height
        },

        "prediction": result["prediction"],

        "top_predictions": result["top_predictions"],

        "recommendations": recommendations

    }


# ==========================================
# CROP RECOMMENDATION
# ==========================================

@app.post("/api/crop-recommendation")
async def crop_recommendation(data: CropRequest):

    try:

        result = predict_crop(
            nitrogen=data.nitrogen,
            phosphorus=data.phosphorus,
            potassium=data.potassium,
            temperature=data.temperature,
            humidity=data.humidity,
            ph=data.ph,
            rainfall=data.rainfall
        )

        predicted_crop = result["recommended_crop"]

        # ----------------------------------
        # REGIONAL AGRICULTURAL ADVISORY
        # ----------------------------------

        try:

            regional_advisory = get_crop_advisory(
                state=data.state,
                district=data.district,
                crop=predicted_crop,
                season=data.season
            )

        except Exception as advisory_error:

            print(
                "Advisory lookup error:",
                str(advisory_error)
            )

            regional_advisory = {
                "available": False,
                "message": (
                    "Agricultural advisory is temporarily unavailable."
                )
            }

        # ----------------------------------
        # RESPONSE
        # ----------------------------------

        return {

            "success": True,

            "message": "Crop recommendation generated successfully",

            "location": {
                "state": data.state,
                "district": data.district,
                "season": data.season
            },

            "recommended_crop": predicted_crop,

            "prediction_score": result["prediction_score"],

            "top_recommendations": result["top_recommendations"],

            "regional_advisory": regional_advisory,

            "feature_importance": get_feature_importance()

        }

    except Exception as error:

        print("Crop recommendation error:", str(error))

        raise HTTPException(
            status_code=500,
            detail="Crop recommendation failed."
        )


# ==========================================
# MARKET PRICE INTELLIGENCE
# ==========================================

@app.get("/api/market-prices")
def market_prices(
    state: str | None = None,
    district: str | None = None,
    market: str | None = None,
    commodity: str | None = None,
    offset: int = 0,
    limit: int = 10
):

    if offset < 0:

        raise HTTPException(
            status_code=400,
            detail="Offset cannot be negative."
        )

    if limit < 1 or limit > 100:

        raise HTTPException(
            status_code=400,
            detail="Limit must be between 1 and 100."
        )

    try:

        result = fetch_market_prices(
            state=state,
            district=district,
            market=market,
            commodity=commodity,
            offset=offset,
            limit=limit
        )

        return result

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception as error:

        print("Market price error:", str(error))

        raise HTTPException(
            status_code=502,
            detail="Unable to retrieve market prices."
        )


# ==========================================
# MARKET FILTER OPTIONS
# ==========================================

@app.get("/api/market-options")
def market_options(
    state: str | None = None,
    district: str | None = None,
    market: str | None = None
):

    try:

        result = fetch_market_filter_options(
            state=state,
            district=district,
            market=market
        )

        return result

    except Exception as error:

        print("Market options error:", str(error))

        raise HTTPException(
            status_code=502,
            detail="Unable to retrieve market filter options."
        )