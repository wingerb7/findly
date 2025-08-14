# Database Structuur - Findly AI Search

## Hoofdtabellen

### 1. `store_registry` - Centrale store registratie
```sql
- id (INTEGER, PRIMARY KEY)
- store_id (STRING, UNIQUE, NOT NULL) - Unieke store identifier
- store_name (STRING, NOT NULL) - Display naam
- shopify_domain (STRING, UNIQUE) - Shopify domain
- shopify_access_token (STRING) - Versleutelde access token
- shopify_webhook_secret (STRING) - Webhook verificatie secret
- is_active (BOOLEAN, DEFAULT TRUE)
- store_type (STRING, DEFAULT 'demo') - demo, production, trial
- plan_type (STRING, DEFAULT 'basic') - basic, pro, enterprise
- database_url (STRING) - Store-specifieke database URL
- redis_prefix (STRING) - Redis key prefix
- created_at (TIMESTAMP, DEFAULT NOW())
- updated_at (TIMESTAMP, DEFAULT NOW())
- last_sync_at (TIMESTAMP) - Laatste succesvolle sync
```

### 2. `store_settings` - Store-specifieke configuratie
```sql
- id (INTEGER, PRIMARY KEY)
- store_id (STRING, FOREIGN KEY, UNIQUE, NOT NULL)
- description (TEXT) - Store beschrijving
- logo_url (STRING) - Store logo URL
- primary_color (STRING, DEFAULT '#000000') - Brand kleur
- style_preferences (JSONB) - Store stijl voorkeuren
- price_range (JSONB) - Min/max prijs range
- tone_of_voice (STRING, DEFAULT 'professional')
- default_search_limit (INTEGER, DEFAULT 25)
- enable_fuzzy_search (BOOLEAN, DEFAULT TRUE)
- enable_ai_search (BOOLEAN, DEFAULT TRUE)
- enable_refinements (BOOLEAN, DEFAULT TRUE)
- enable_autocomplete (BOOLEAN, DEFAULT TRUE)
- refinement_templates (JSONB) - Store-specifieke templates
- category_mappings (JSONB) - Custom category mappings
- brand_priorities (JSONB) - Priority brands
- color_preferences (JSONB) - Preferred colors
- is_active (BOOLEAN, DEFAULT TRUE)
- created_at (TIMESTAMP, DEFAULT NOW())
- updated_at (TIMESTAMP, DEFAULT NOW())
```

### 3. `products` - Producten (hoofddatabase)
```sql
- id (INTEGER, PRIMARY KEY)
- store_id (STRING, FOREIGN KEY, NOT NULL) - Store identifier
- shopify_id (STRING, NOT NULL) - Shopify product ID
- title (STRING, NOT NULL) - Product titel
- description (TEXT) - Product beschrijving
- vendor (STRING) - Product vendor/brand
- product_type (STRING) - Product type/category
- seo_title (STRING) - SEO geoptimaliseerde titel
- seo_description (TEXT) - SEO geoptimaliseerde beschrijving
- product_attributes (JSONB) - Rijke product attributen
- stock_status (STRING) - in_stock, out_of_stock, etc.
- sku (STRING) - Stock keeping unit
- barcode (STRING) - Product barcode
- status (STRING) - active, draft, archived
- tags (JSONB) - Product tags
- price (FLOAT) - Product prijs
- image_url (STRING) - Product afbeelding URL
- embedding (JSONB) - AI embedding voor semantische search
- image_embedding (JSONB) - Afbeelding embedding voor visuele search
- text_embedding (JSONB) - Text-only embedding
- combined_embedding (JSONB) - Gecombineerde text + image embedding
- combined_embedding_vector (VECTOR(1536)) - Vector voor AI search
- created_at (TIMESTAMP, DEFAULT NOW())
- updated_at (TIMESTAMP, DEFAULT NOW())
```

## Analytics & Tracking Tabellen

### 4. `search_analytics` - Zoek analytics
```sql
- id (INTEGER, PRIMARY KEY)
- query (STRING, NOT NULL)
- search_type (STRING, DEFAULT 'ai')
- filters (JSON)
- result_count (INTEGER)
- page (INTEGER, DEFAULT 1)
- limit (INTEGER, DEFAULT 25)
- response_time_ms (FLOAT)
- cache_hit (BOOLEAN, DEFAULT FALSE)
- user_agent (STRING)
- ip_address (STRING)
- timestamp (TIMESTAMP, DEFAULT NOW())
```

### 5. `query_suggestions` - Query suggesties
```sql
- id (INTEGER, PRIMARY KEY)
- query (STRING, NOT NULL)
- suggestion (STRING, NOT NULL)
- frequency (INTEGER, DEFAULT 1)
- last_used (TIMESTAMP, DEFAULT NOW())
- created_at (TIMESTAMP, DEFAULT NOW())
```

### 6. `popular_searches` - Populaire zoekopdrachten
```sql
- id (INTEGER, PRIMARY KEY)
- query (STRING, NOT NULL, UNIQUE)
- search_count (INTEGER, DEFAULT 1)
- last_searched (TIMESTAMP, DEFAULT NOW())
- created_at (TIMESTAMP, DEFAULT NOW())
```

### 7. `search_corrections` - Zoek correcties
```sql
- id (INTEGER, PRIMARY KEY)
- original_query (STRING, NOT NULL)
- corrected_query (STRING, NOT NULL)
- confidence (FLOAT)
- frequency (INTEGER, DEFAULT 1)
- last_used (TIMESTAMP, DEFAULT NOW())
- created_at (TIMESTAMP, DEFAULT NOW())
```

### 8. `search_clicks` - Zoek klikken tracking
```sql
- id (INTEGER, PRIMARY KEY)
- search_analytics_id (INTEGER, FOREIGN KEY)
- product_id (INTEGER, FOREIGN KEY)
- position (INTEGER)
- click_time_ms (FLOAT)
- timestamp (TIMESTAMP, DEFAULT NOW())
```

### 9. `facet_usage` - Facet gebruik tracking
```sql
- id (INTEGER, PRIMARY KEY)
- facet_name (STRING, NOT NULL)
- facet_value (STRING, NOT NULL)
- usage_count (INTEGER, DEFAULT 1)
- last_used (TIMESTAMP, DEFAULT NOW())
- created_at (TIMESTAMP, DEFAULT NOW())
```

### 10. `search_performance` - Zoek performance tracking
```sql
- id (INTEGER, PRIMARY KEY)
- query (STRING, NOT NULL)
- response_time_ms (FLOAT)
- result_count (INTEGER)
- cache_hit (BOOLEAN, DEFAULT FALSE)
- search_type (STRING, DEFAULT 'ai')
- timestamp (TIMESTAMP, DEFAULT NOW())
```

## AI & Machine Learning Tabellen

### 11. `store_profiles` - Store profielen
```sql
- id (INTEGER, PRIMARY KEY)
- store_id (STRING, UNIQUE)
- product_count (INTEGER)
- price_range_min (FLOAT)
- price_range_max (FLOAT)
- category_distribution (JSON)
- brand_distribution (JSON)
- material_distribution (JSON)
- color_distribution (JSON)
- avg_response_time_baseline (FLOAT)
- avg_relevance_score_baseline (FLOAT)
- price_filter_usage_rate (FLOAT)
- fallback_usage_rate (FLOAT)
- cache_hit_rate (FLOAT)
- successful_query_patterns (JSON)
- problematic_query_patterns (JSON)
- recommended_improvements (JSON)
- avg_price_coherence (FLOAT)
- avg_diversity_score (FLOAT)
- avg_conversion_potential (FLOAT)
- created_at (TIMESTAMP, DEFAULT NOW())
- last_updated (TIMESTAMP, DEFAULT NOW())
```

### 12. `query_patterns` - Query patronen
```sql
- id (INTEGER, PRIMARY KEY)
- pattern_type (STRING)
- pattern_text (STRING)
- success_rate (FLOAT)
- avg_relevance_score (FLOAT)
- total_usage (INTEGER)
- avg_response_time (FLOAT)
- price_filter_usage_rate (FLOAT)
- fallback_usage_rate (FLOAT)
- complexity_score (FLOAT)
- last_updated (TIMESTAMP, DEFAULT NOW())
```

### 13. `intent_matrix` - Intent matrix
```sql
- id (INTEGER, PRIMARY KEY)
- intent_type (STRING)
- query_template (STRING)
- success_score (FLOAT)
- recommended_filters (JSON)
- fallback_strategies (JSON)
- avg_response_time (FLOAT)
- usage_count (INTEGER)
- last_updated (TIMESTAMP, DEFAULT NOW())
```

### 14. `benchmark_history` - Benchmark geschiedenis
```sql
- id (INTEGER, PRIMARY KEY)
- store_id (STRING)
- query (STRING)
- score (FLOAT)
- response_time (FLOAT)
- result_count (INTEGER)
- detected_intents (JSON)
- complexity_score (FLOAT)
- cache_hit (BOOLEAN)
- price_filter_applied (BOOLEAN)
- fallback_used (BOOLEAN)
- avg_price_top5 (FLOAT)
- price_coherence (FLOAT)
- diversity_score (FLOAT)
- category_coverage (FLOAT)
- conversion_potential (FLOAT)
- timestamp (TIMESTAMP)
- last_updated (TIMESTAMP, DEFAULT NOW())
```

## Belangrijke Features

1. **Multi-store support** - Elke store heeft eigen configuratie en producten
2. **AI embeddings** - Vector search met pgvector voor semantische zoekopdrachten
3. **Analytics tracking** - Uitgebreide tracking van zoekgedrag en performance
4. **Machine learning** - Patroonherkenning en intent detection
5. **Performance monitoring** - Response times, cache hits, etc.
6. **Flexibele configuratie** - Store-specifieke instellingen en voorkeuren

## Indexen

- Alle primary keys hebben automatische indexen
- `store_id` kolommen hebben indexen voor snelle filtering
- `shopify_id` heeft index voor product lookup
- `query` kolommen hebben indexen voor analytics queries
- `timestamp` kolommen hebben indexen voor time-based queries
