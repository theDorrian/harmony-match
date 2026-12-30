# Application architecture

The Next.js App Router renders a bilingual client workspace. React Hook Form and Zod check credentials before submission. Pydantic validates the complete payload on the API. The browser only has access to the five selected introductions and its own conversations. There is no profile directory.

FastAPI uses one SQLAlchemy Core transaction per request. A mutual interest atomically creates a match and a conversation. Row locks serialize actions on both profiles in ID order. Blocking removes the connection and conversation and prevents either direction from rediscovering it. The client refreshes manually for incoming messages.

PostgreSQL holds questionnaire definitions, encrypted responses and versioned scoring configuration. Alembic runs before the deterministic seed transaction. The seed runs only on a fresh catalog. Configured parameters are read from the database. The engine is pure Python and has no HTTP, SQL or model dependencies.

For localization add the locale to languages, extend the bilingual strings and migrate catalog labels in all three definition tables. Keep option positions stable. User-written biographies and messages retain their source language.

The local Compose network exposes only the web and API ports on loopback. The key volume and database volume must be retained together. The browser uses localhost explicitly. A hosted deployment needs a configurable browser origin and API URL, HTTPS, distributed abuse controls and managed secrets.
