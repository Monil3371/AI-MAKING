# Database schema

The backend uses SQLAlchemy models and Alembic migrations. SQLite is the local development default; PostgreSQL is supported by the configured driver and is the intended production database.

## Entity relationship

```text
users (1) -------- (many) usage_records
  |
  +-------------- (many) documents
```

## Tables

### users
| Column | Meaning |
|---|---|
| id | Primary key |
| email | Unique, indexed login email |
| hashed_password | Argon2 password hash; never plaintext |
| is_active | Account active flag |
| created_at | UTC creation timestamp |

### usage_records
| Column | Meaning |
|---|---|
| id | Primary key |
| user_id | Foreign key to users, cascade delete |
| operation | chat, document_analysis or image_generation |
| credits_used | Credits charged |
| created_at | UTC timestamp; indexed |

A composite index supports per-user chronological usage queries. Daily usage is calculated using the UTC calendar day.

### documents
| Column | Meaning |
|---|---|
| id | Internal primary key |
| public_id | UUID exposed to clients; unique and indexed |
| user_id | Owner foreign key; indexed |
| filename | Sanitized display filename |
| storage_key | Server-generated storage filename |
| size_bytes | Original file size |
| status | Current processing status |
| page_count | Number of extracted pages |
| extracted_pages | JSON array containing page number and extracted text |
| created_at | UTC creation timestamp |

The actual PDF bytes are stored outside the relational database in the configured private storage directory.

## Migration history
- `ca0b1da2ec85`: users table.
- `1ccdba99f8c8`: usage records table.
- `b2c4d6e8f012`: documents table.

Always run `alembic upgrade head` after syncing a branch that adds migrations. Back up persistent production data before schema changes.
