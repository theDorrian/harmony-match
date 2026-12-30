import os, secrets
from datetime import datetime, timezone
import sqlalchemy as s
from sqlalchemy import (
    Column as C,
    String as T,
    Integer as I,
    Boolean as B,
    ForeignKey as FK,
)
from cryptography.fernet import Fernet
import json
from pathlib import Path

engine = s.create_engine(
    os.getenv("DATABASE_URL", "sqlite:///local.db"), hide_parameters=True
)
meta = s.MetaData()


def now():
    return datetime.now(timezone.utc).timestamp()


def table(name, *cols):
    return s.Table(name, meta, *cols)


def idcol():
    return C("id", T, primary_key=True, default=lambda: secrets.token_hex(12))


def ref(name, target="profiles", pk=True):
    return C(
        name,
        T,
        FK(target + ".id", ondelete="CASCADE"),
        primary_key=pk,
        index=True,
        nullable=False,
    )


def stamp():
    return C("created", s.Float, default=now)


users = table(
    "users",
    idcol(),
    C("password", T),
    C("admin", B, default=False),
    C("demo", B, default=False),
    C("active", B, default=True),
    C("seen", s.Float, default=now),
)
identity = table(
    "identity_records", ref("uid", "users"), C("email", T, unique=True, nullable=False)
)
sessions = table("sessions", idcol(), ref("uid", "users", False), C("expires", s.Float))
verified = table(
    "verification_records",
    ref("uid", "users"),
    C("provider", T, default="simulation"),
    stamp(),
)
profiles = table(
    "profiles",
    idcol(),
    ref("uid", "users", False),
    C("name", T),
    C("age", I, s.CheckConstraint("age between 18 and 110")),
    C("city", T),
    C("bio", T),
    C("gender", T),
    C("seek", T),
    C("goal", T),
    C("local", B),
    C("lo", I),
    C("hi", I),
    C("paused", B, default=False),
    s.UniqueConstraint("uid"),
)
forms = table("questionnaires", idcol(), C("version", T))
categories = table(
    "question_categories",
    idcol(),
    ref("form", "questionnaires", False),
    C("label", T),
    C("group_id", I),
)
questions = table(
    "questions",
    idcol(),
    ref("category", "question_categories", False),
    C("prompt", T),
    C("kind", T),
    C("sensitive", B),
)
options = table(
    "question_options",
    ref("qid", "questions"),
    C("pos", I, primary_key=True),
    C("label", T),
)


def response(name):
    return table(
        name, ref("pid"), ref("qid", "questions"), C("cipher", T, nullable=False)
    )


answers = response("user_answers")
prefs = response("partner_preferences")
versions = table("algorithm_versions", idcol(), C("config", s.JSON))
weights = table(
    "matching_weights",
    ref("version", "algorithm_versions"),
    C("group_id", I, primary_key=True),
    C("weight", s.Float),
)


def pair(name, *cols):
    return table(name, ref("a"), ref("b"), s.CheckConstraint("a <> b"), stamp(), *cols)


scores = pair(
    "compatibility_scores",
    ref("version", "algorithm_versions", False),
    C("value", s.Float),
    C("snapshot", T),
)
recs = pair("recommendations", C("status", T, default="shown"))
interests = pair("interests", C("share", B, default=False))
matches = pair(
    "matches", C("thread", T, unique=True, default=lambda: secrets.token_hex(12))
)
threads = table(
    "conversations",
    C("id", T, FK("matches.thread", ondelete="CASCADE"), primary_key=True),
)
messages = table(
    "messages",
    idcol(),
    ref("thread", "conversations", False),
    ref("sender", "profiles", False),
    C("body", T),
    stamp(),
)
blocks = pair("blocks")
reports = pair("reports", C("reason", T))
consent = table(
    "consent_records", ref("uid", "users"), C("scope", T, primary_key=True), stamp()
)
feedback = table(
    "feedback", ref("pid"), C("rating", I, s.CheckConstraint("rating between 1 and 5"))
)
audit = table("audit_logs", idcol(), ref("uid", "users", False), C("event", T), stamp())


def secret(name, generate):
    if os.getenv(name):
        return os.environ[name]
    path = Path(os.getenv("SECRET_DIR", ".")) / (name + ".key")
    if not path.exists():
        with os.fdopen(
            os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "w"
        ) as f:
            f.write(generate())
    return path.read_text()


box = Fernet(secret("FERNET_KEY", lambda: Fernet.generate_key().decode()))


def seal(data):
    return box.encrypt(json.dumps(data, ensure_ascii=False).encode()).decode()


def read(data):
    return json.loads(box.decrypt(data.encode()))
