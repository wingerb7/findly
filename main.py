import logging
import os
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from sqlalchemy import text
from fastapi import APIRouter
from ai_shopify_search.core.database import engine
from ai_shopify_search.core.models import Base as ModelsBase
from ai_shopify_search.core.config import DATABASE_URL
from ai_shopify_search.api.error_handlers import error_handler_middleware

# Initialize Sentry
import sentry_sdk
from sentry_sdk.integrations.fastapi import FastApiIntegration
from ai_shopify_search.core.config import SENTRY_DSN, SENTRY_ENVIRONMENT, SENTRY_TRACES_SAMPLE_RATE

if SENTRY_DSN:
    sentry_sdk.init(
        dsn=SENTRY_DSN,  # Haal uit je .env
        integrations=[FastApiIntegration()],
        traces_sample_rate=1.0,  # Zet lager (0.1) in productie
        send_default_pii=True,   # Verstuur ook user info & headers
        environment=SENTRY_ENVIRONMENT,
        release=os.getenv("VERSION", "1.0.0"),
    )
    logger = logging.getLogger(__name__)
    logger.info("Sentry initialized for error monitoring")
else:
    logger = logging.getLogger(__name__)
    logger.info("Sentry not configured - skipping error monitoring")

# Import routers
from ai_shopify_search.api.products_router import router as products_router
from ai_shopify_search.api.ai_learning_router import router as ai_learning_router
from ai_shopify_search.api.feedback_router import router as feedback_router
from ai_shopify_search.api.benchmark_router import router as benchmark_router
from ai_shopify_search.api.conversational_router import router as conversational_router
from ai_shopify_search.api.analytics_router import router as analytics_router

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Database setup - only for PostgreSQL with pgvector
if DATABASE_URL.startswith("postgresql"):
    try:
        with engine.connect() as conn:
            # Ensure vector extension exists (for future use)
            conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector;"))
            conn.commit()
            logger.info("PostgreSQL vector extension setup completed")
    except Exception as e:
        logger.warning(f"PostgreSQL setup warning (this is normal for SQLite or new installations): {e}")
else:
    logger.info("Using SQLite database - skipping PostgreSQL-specific setup")

# Ensure required tables exist (use models.Base)
try:
    ModelsBase.metadata.create_all(bind=engine)
    logger.info("Database tables ensured via models.Base (create_all)")
except Exception as e:
    logger.warning(f"Could not ensure database tables (models.Base): {e}")

# FastAPI app
app = FastAPI(
    title="Findly - AI-Powered Shopify Search",
    description="Advanced AI-powered search platform for Shopify stores",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files (if directory exists)
import os
if os.path.exists("static"):
    app.mount("/static", StaticFiles(directory="static"), name="static")
else:
    logger.info("Static directory not found - skipping static file mounting")

# Mount demo files (if directory exists)
if os.path.exists("demo"):
    app.mount("/demo", StaticFiles(directory="demo"), name="demo")
    logger.info("Demo directory mounted at /demo")
else:
    logger.info("Demo directory not found - skipping demo mounting")

# Add error handling middleware with Sentry breadcrumbs
@app.middleware("http")
async def error_handling_middleware(request: Request, call_next):
    # Add Sentry breadcrumbs for request tracking
    if SENTRY_DSN:
        import sentry_sdk
        
        # Add request breadcrumb
        sentry_sdk.add_breadcrumb(
            category="http",
            message=f"{request.method} {request.url.path}",
            level="info",
            data={
                "method": request.method,
                "url": str(request.url),
                "headers": dict(request.headers),
                "query_params": dict(request.query_params),
            }
        )
    
    response = await error_handler_middleware(request, call_next)
    
    # Add response breadcrumb
    if SENTRY_DSN:
        import sentry_sdk
        
        sentry_sdk.add_breadcrumb(
            category="http",
            message=f"Response: {response.status_code}",
            level="info",
            data={
                "status_code": response.status_code,
                "headers": dict(response.headers),
            }
        )
    
    return response

# Routers
app.include_router(products_router, prefix="/api/products", tags=["products"])
app.include_router(feedback_router, prefix="/api/feedback", tags=["feedback"])
app.include_router(ai_learning_router, prefix="/api/ai-learning", tags=["ai-learning"])
app.include_router(benchmark_router, prefix="/api/benchmark", tags=["benchmark"])
app.include_router(conversational_router, tags=["conversational"])
app.include_router(analytics_router, tags=["analytics"])

@app.get("/")
async def root():
    return {
        "message": "Findly - AI-Powered Shopify Search API",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/health"
    }

@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "service": "Findly Search API",
        "version": "1.0.0"
    }

if __name__ == "__main__":
    import uvicorn
    logger.info("Starting Findly AI Search API server...")
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)