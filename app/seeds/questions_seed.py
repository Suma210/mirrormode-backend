from __future__ import annotations

from typing import Dict, List

from sqlalchemy.orm import Session

from app.models.question import Question
from app.database import SessionLocal


QUESTIONS: List[Dict[str, str]] = [
    # Behavioral (10)
    {"category": "behavioral", "difficulty": "easy", "text": "Tell me about yourself.", "tips": "Keep it role-relevant. Present: what you do now, Past: 1 key win, Future: what you want next. 60–90 seconds."},
    {"category": "behavioral", "difficulty": "easy", "text": "Describe a time you worked well on a team.", "tips": "STAR: clarify your role, show collaboration behaviors (alignment, communication), end with measurable outcome."},
    {"category": "behavioral", "difficulty": "medium", "text": "Tell me about a time you had a conflict with a teammate.", "tips": "STAR: focus on understanding perspectives, aligning on goals, and the resolution. Avoid blame; show learning."},
    {"category": "behavioral", "difficulty": "medium", "text": "Describe a time you failed and what you learned.", "tips": "STAR: share a real mistake, explain what you changed (process/checklist/monitoring) and how it prevented repeats."},
    {"category": "behavioral", "difficulty": "hard", "text": "Tell me about a time you led without formal authority.", "tips": "STAR: show influence—stakeholder mapping, consensus building, and removing blockers. Quantify impact."},
    {"category": "behavioral", "difficulty": "easy", "text": "Why do you want to work here?", "tips": "Mention 1–2 specific product/mission reasons plus how your experience helps solve their current challenges."},
    {"category": "behavioral", "difficulty": "medium", "text": "Describe a time you had to learn something quickly.", "tips": "STAR: show how you structured learning (docs, small spike), validated, and delivered under time constraints."},
    {"category": "behavioral", "difficulty": "hard", "text": "Tell me about a time you received tough feedback.", "tips": "STAR: show maturity—ask clarifying questions, agree on expectations, take action, track improvement."},
    {"category": "behavioral", "difficulty": "medium", "text": "Describe a time you improved a process.", "tips": "STAR: explain the pain, your change, adoption strategy, and outcome (speed/quality/reliability metrics)."},
    {"category": "behavioral", "difficulty": "hard", "text": "Tell me about a decision you made with incomplete information.", "tips": "STAR: talk assumptions, risk mitigation, small bets, monitoring, rollback plan, and how you updated as data arrived."},
    # Technical (10)
    {"category": "technical", "difficulty": "easy", "text": "What is the difference between REST and RPC?", "tips": "REST is resource-centric with HTTP semantics; RPC is action-centric. Compare caching, evolvability, and observability."},
    {"category": "technical", "difficulty": "easy", "text": "Explain what a database index does.", "tips": "Indexes speed up reads by trading storage and slower writes. Mention B-trees, selectivity, and query plans."},
    {"category": "technical", "difficulty": "medium", "text": "How would you design an API rate limiter?", "tips": "Discuss token bucket/leaky bucket, per-user keys, distributed store (Redis), burst handling, retries, and headers."},
    {"category": "technical", "difficulty": "medium", "text": "What causes N+1 queries and how do you fix it?", "tips": "N+1 happens with lazy loading per row. Fix via eager loading, batching, joins, and measuring with profiling tools."},
    {"category": "technical", "difficulty": "hard", "text": "How would you build async processing for large video uploads?", "tips": "Use object storage + background workers, idempotency keys, retries, job status tracking, and scalable queue-based processing."},
    {"category": "technical", "difficulty": "easy", "text": "What is a JWT and what are common pitfalls?", "tips": "JWT is signed claims; pitfalls include long TTLs, storing insecurely, no rotation, and confusing signing with encryption."},
    {"category": "technical", "difficulty": "medium", "text": "How do PostgreSQL transactions work?", "tips": "Cover ACID, MVCC snapshots, isolation levels, and when to retry on serialization failures."},
    {"category": "technical", "difficulty": "hard", "text": "How would you debug high latency in production?", "tips": "Use p95/p99 metrics, tracing, slow query logs. Separate network/app/DB bottlenecks; validate via controlled experiments."},
    {"category": "technical", "difficulty": "medium", "text": "How would you secure file uploads?", "tips": "Validate MIME/type/size, authz, store privately, scan, use signed URLs, avoid trusting file names, and limit content exposure."},
    {"category": "technical", "difficulty": "hard", "text": "How do you run schema migrations with minimal downtime?", "tips": "Use expand/contract, backward-compatible changes, dual reads/writes, backfills, and careful index creation."},
    # Situational (5)
    {"category": "situational", "difficulty": "medium", "text": "A critical endpoint is intermittently returning 500s. What do you do in the first 30 minutes?", "tips": "Mitigate first (rollback, reduce blast radius), then collect evidence (logs/traces), correlate with deploys, and communicate status."},
    {"category": "situational", "difficulty": "hard", "text": "A stakeholder wants speed but you see a security risk. How do you respond?", "tips": "Explain impact clearly, propose safer alternatives, time-box mitigations, and align on acceptable risk with owners/leadership."},
    {"category": "situational", "difficulty": "medium", "text": "You need to estimate work with unclear requirements. What’s your approach?", "tips": "Slice the scope, identify unknowns, define assumptions, run a small spike, and provide ranges with confidence levels."},
    {"category": "situational", "difficulty": "hard", "text": "Bug reports spike after a refactor. What steps do you take?", "tips": "Triage by severity, rollback if needed, reproduce, add monitoring, and improve regression tests for the failing areas."},
    {"category": "situational", "difficulty": "hard", "text": "The database is approaching storage limits. What do you do?", "tips": "Find top tables, apply retention/archival, consider partitioning, clean up safely in batches, and add alerts/capacity planning."},
]


def seed_questions(db: Session) -> int:
    """
    Seed the questions table if it's empty.
    Returns number of inserted questions.
    """
    if db.query(Question).count() > 0:
        return 0
    rows = [Question(**q) for q in QUESTIONS]
    db.add_all(rows)
    db.commit()
    return len(rows)


def main() -> None:
    """CLI entrypoint: seed questions into the database."""
    db = SessionLocal()
    try:
        inserted = seed_questions(db)
        print(f"Seed complete. Inserted {inserted} questions.")
    finally:
        db.close()


if __name__ == "__main__":
    main()

