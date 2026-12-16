# Database Schema (Initial)

Use UUID primary keys, UTC timestamps, foreign keys, indexes, and explicit ownership. Store money as integer minor units (paise) plus currency; never use floating point for billing.

## Core tables
- users: id, email (unique), password_hash, display_name, timezone, is_active, created_at, updated_at.
- refresh_tokens: id, user_id, token_hash, expires_at, revoked_at, created_at.
- conversations: id, user_id, title, created_at, updated_at, archived_at.
- messages: id, conversation_id, user_id, role, content, provider, model, input_tokens, output_tokens, created_at. Add constraints for allowed roles.
- documents: id, user_id, filename, mime_type, size_bytes, storage_key, status, page_count, checksum, created_at, processed_at.
- document_chunks: id, document_id, user_id, chunk_index, page_start, page_end, content, token_count, embedding (pgvector), created_at.
- notes: id, user_id, document_id nullable, title, note_type, source_text_hash, content_json, created_at.
- generated_images: id, user_id, prompt, style, aspect_ratio, provider, model, storage_key, status, created_at.
- plans: id, code, name, price_minor, currency, billing_period, is_active, features_json.
- subscriptions: id, user_id, plan_id, provider, provider_subscription_id, status, current_period_start, current_period_end, cancel_at_period_end, created_at.
- payments: id, user_id, subscription_id nullable, provider_payment_id, amount_minor, currency, status, verified_at, created_at.
- usage_records: id, user_id, feature, quantity, credits, provider, model, estimated_cost_minor nullable, idempotency_key, created_at.
- credit_transactions: id, user_id, amount, reason, reference_type, reference_id, created_at.
- webhook_events: id, provider, event_id, event_type, processed_at, status; unique(provider, event_id).
- audit_logs: id, actor_user_id nullable, action, resource_type, resource_id, metadata_json, created_at.

## Important relationships and indexes
- Every user-owned resource includes user_id directly or has a guaranteed ownership path.
- Index user_id + created_at for conversations, documents, notes, images, and usage.
- Index document_id + chunk_index; add a vector index after selecting embedding dimensions and distance metric.
- Unique email; unique provider identifiers; unique webhook event key; unique idempotency keys in the appropriate scope.
- Deleting a user must follow a documented retention/deletion policy and remove or anonymize dependent data safely.

## Migration rules
Use Alembic migrations. Never edit production schema manually. Test both fresh database creation and upgrade from the previous migration.
