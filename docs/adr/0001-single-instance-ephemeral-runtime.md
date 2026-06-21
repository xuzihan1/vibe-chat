# Use SQLite as the P0 ephemeral transaction authority

Status: Accepted — confirmed by user on 2026-06-21

VibeChat P0 has a one-day delivery constraint, no durable accounts or history, strict deletion semantics, and real-time matching/chat that require transactional capacity and ordering rules. Use one FastAPI instance with SQLite as the source of truth for active participant projections, waiting entries, rooms, conversations, messages, and presence leases; keep only live WebSocket handles in process memory. This is simpler than Redis-backed distributed coordination while making state, uniqueness, capacity, ordering, and deletion explicit and testable.

SQLite must never store API Keys or raw emotion/pre-chat text, and active message rows must be deleted by the Product Spec lifecycle rules. P0 does not recover conversations after process restart: startup clears stale runtime rows because WebSocket connections cannot be resumed. The accepted consequence is that P0 still cannot horizontally scale; if multi-instance availability becomes a requirement, this decision must be superseded with an architecture covering cross-instance event delivery, atomic matching, room capacity, message ordering, presence leases, deletion, and deployment migration.
