from setuptools import find_packages, setup

setup(
    name="ai_shopify_search",
    version="1.0.0",
    packages=find_packages(),
    install_requires=[
        "fastapi>=0.104.0",
        "uvicorn[standard]>=0.24.0",
        "sqlalchemy>=2.0.0",
        "aiosqlite>=0.19.0",
        "redis>=5.0.0",
        "openai>=1.3.0",
        "python-dotenv>=1.0.0",
        "pydantic>=2.5.0",
        "prometheus-client>=0.19.0",
        "requests>=2.31.0",
        "aiohttp>=3.9.0",
        "pandas>=2.0.0",
        "sentry-sdk[fastapi]>=1.38.0",
    ],
    python_requires=">=3.9",
)
