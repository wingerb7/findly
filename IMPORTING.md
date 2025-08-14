Bulk importing products

Overview
- Supports multi-store via `store_id`.
- Two ingestion paths:
  1) JSON importer (local/bulk)
  2) Shopify importer (API-based)

1) JSON importer
- Script: `scripts/import_products_json.py`
- Run:
```
python3 scripts/import_products_json.py /absolute/path/to/your.json
```
- JSON format: list of product records. Required: `store_id`, `shopify_id`, `title`.
- Optional fields: `description`, `vendor`, `product_type`, `price`, `image_url`, `tags`, `status`.
- Rich attributes under `product_attributes`:
  - `dimensions`: object with any of `height|width|depth|length|diameter` (e.g., "75 cm")
  - `specs`: object for free-form specs (e.g., `{ "cpu": "Intel i7", "ram": "16GB" }`)
- On import: products are upserted and embeddings generated automatically.

Examples
- See `sample_data/bulk_import_template.json`

Multi-store
- Each record must include `store_id`. New stores are created automatically.

Re-embedding
- If embedding logic changes, re-run imports or use a re-embed utility to refresh vectors.

2) Shopify importer
- Code in `ai_shopify_search/services/Shopify import/`.
- Configure credentials per store; run orchestrator to sync products and generate embeddings.

Notes
- Do not commit secrets.
- Ensure the API is running for quick testing:
```
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

