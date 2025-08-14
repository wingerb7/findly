#!/usr/bin/env python3
"""
Database setup script - creates all tables directly from models.
"""

import os
import sys
import logging
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

# Add the ai_shopify_search directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__), 'ai_shopify_search'))

from ai_shopify_search.core.database import engine
from ai_shopify_search.core.models import (
    Base, StoreBase, StoreRegistry, StoreSettings, Product, SearchAnalytics, 
    QuerySuggestion, PopularSearch, SearchCorrection, SearchClick,
    FacetUsage, SearchPerformance, StoreProfileModel, QueryPatternModel,
    IntentMatrixModel, BenchmarkHistoryModel
)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def setup_database():
    """Set up the database with all tables."""
    try:
        # Create all tables for the main Base
        logger.info("Creating database tables...")
        Base.metadata.create_all(bind=engine)
        logger.info("✅ Database tables created successfully!")
        
        # Test the connection
        with engine.connect() as conn:
            # Check if vector extension exists (for PostgreSQL)
            if engine.url.drivername == 'postgresql':
                try:
                    conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector;"))
                    conn.commit()
                    logger.info("✅ PostgreSQL vector extension setup completed")
                except Exception as e:
                    logger.warning(f"⚠️ Vector extension setup warning: {e}")
            
            # Test query to verify tables exist
            result = conn.execute(text("SELECT table_name FROM information_schema.tables WHERE table_schema = 'public' ORDER BY table_name"))
            tables = [row[0] for row in result]
            logger.info(f"✅ Found {len(tables)} tables:")
            for table in tables:
                logger.info(f"  - {table}")
            
    except Exception as e:
        logger.error(f"❌ Error setting up database: {e}")
        raise

if __name__ == "__main__":
    setup_database()
