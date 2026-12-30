from collections import defaultdict, deque
from typing import Literal
from hashlib import sha256
from fastapi import FastAPI, Request, Response, Depends, HTTPException
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, EmailStr, Field, ConfigDict
from argon2.exceptions import VerificationError
from .db import *
from .matching import compare, rank, eligible, VERSION
from .seed import ph, save

app = FastAPI(title="Harmony")
origin = os.getenv("WEB_ORIGIN", "http://localhost:3000")
hits = defaultdict(deque)


@app.exception_handler(RequestValidationError)
async def invalid(*args):
    return JSONResponse({"detail": "Invalid input"}, 422)


@app.middleware("http")
async def guard(req: Request, call_next):
    if req.method == "POST":
        if req.headers.get("origin") != origin or req.headers.get("x-harmony") != "1":
            return Response(status_code=403)
        h = hits[req.client.host, req.url.path in ("/register", "/login")]
        while h and h[0] < now() - 60:
            h.popleft()
        if len(h) >= (20 if req.url.path in ("/register", "/login") else 150):
            return Response(status_code=429)
        h.append(now())
    res = await call_next(req)
    res.headers.update(
        {
            "cache-control": "no-store",
            "x-robots-tag": "noindex",
            "x-content-type-options": "nosniff",
        }
    )
    return res


app.add_middleware(
    CORSMiddleware,
    allow_origins=[origin],
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["content-type", "x-harmony"],
)


def connection():
    with engine.begin() as c:
        yield c


DB = Depends(connection)


def check(cond, status=403):
    if not cond:
        raise HTTPException(status)


def one(c, t, **kw):
    return c.execute(s.select(t).filter_by(**kw)).mappings().first()


def drop(c, t, **kw):
    c.execute(t.delete().filter_by(**kw))


def put(c, t, **kw):
    c.execute(t.insert().values(**kw))


def digest(token):
    return sha256(token.encode()).hexdigest()


def start(c, res, uid):
    token = secrets.token_urlsafe(32)
    put(c, sessions, id=digest(token), uid=uid, expires=now() + 86400)
    res.set_cookie(
        "harmony", token, max_age=86400, httponly=True, secure=True, samesite="strict"
    )
    put(c, audit, uid=uid, event="login")
    return True


def current(req: Request, c=DB):
    session = one(c, sessions, id=digest(req.cookies.get("harmony", "")))
    check(session and session.expires > now(), 401)
    user = one(c, users, id=session.uid)
    check(user and user.active, 401)
    return user


User = Depends(current)


class Login(BaseModel):
    email: EmailStr
    password: str = Field(min_length=10, max_length=128)


class Profile(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    name: str = Field(min_length=2, max_length=45)
    age: int = Field(ge=18, le=110)
    city: str = Field(min_length=2, max_length=60)
    gender: Literal["Woman", "Man", "Other"]
    seek: Literal["Woman", "Man", "Other", "Any"]
    goal: Literal["Long-term", "Marriage"]
    bio: str = Field(max_length=380)
    local: bool
    paused: bool
    lo: int = Field(ge=18, le=110)
    hi: int = Field(ge=18, le=110)


class Signup(Login):
    adult: Literal[True]
    terms: Literal[True]
    verify: Literal[True]
    profile: Profile


@app.post("/register")
def register(data: Signup, res: Response, c=DB):
    check(data.profile.lo <= data.profile.hi, 422)
    check(not one(c, identity, email=data.email.lower()), 409)
    uid = c.scalar(
        users.insert().values(password=ph.hash(data.password)).returning(users.c.id)
    )
    put(c, identity, email=data.email.lower(), uid=uid)
    put(c, profiles, uid=uid, **data.profile.model_dump())
    put(c, verified, uid=uid)
    for scope in ["adult", "terms-privacy-v1", "simulation"]:
        put(c, consent, uid=uid, scope=scope)
    return start(c, res, uid)


@app.post("/login")
def login(data: Login, res: Response, c=DB):
    ident = one(c, identity, email=data.email.lower())
    check(ident, 401)
    user = one(c, users, id=ident.uid)
    try:
        ph.verify(user.password, data.password)
    except VerificationError:
        raise HTTPException(401)
    check(user.active)
    return start(c, res, user.id)


@app.post("/logout")
def logout(res: Response, c=DB, u=User):
    drop(c, sessions, uid=u.id)
    res.delete_cookie("harmony", secure=True, httponly=True, samesite="strict")
    return True


@app.post("/delete")
def delete(res: Response, c=DB, u=User):
    drop(c, users, id=u.id)
    res.delete_cookie("harmony", secure=True, httponly=True, samesite="strict")
    return True


def mine(c, u):
    return one(c, profiles, uid=u.id)


def catalog(c):
    opts = defaultdict(list)
    for row in c.execute(s.select(options).order_by(options.c.pos)):
        opts[row.qid].append(row.label)
    return [
        dict(**r, options=opts[r.id])
        for r in c.execute(
            s.select(
                questions, categories.c.label, categories.c.group_id.label("group")
            )
            .join(categories)
            .order_by(questions.c.id)
        ).mappings()
    ]


def load(c, ids):
    out = defaultdict(dict)
    for row in c.execute(
        s.select(answers, prefs.c.cipher.label("pref"))
        .join(prefs, s.and_(answers.c.pid == prefs.c.pid, answers.c.qid == prefs.c.qid))
        .where(answers.c.pid.in_(ids))
    ):
        out[row.pid][row.qid] = dict(value=read(row.cipher), **read(row.pref))
    return out


class Answer(BaseModel):
    value: list[int] | str
    accept: list[int]
    importance: int = Field(ge=1, le=5)
    mode: Literal["NICE_TO_HAVE", "MUST_HAVE", "DEAL_BREAKER", "FLEXIBLE"]
    visible: bool


class Update(BaseModel):
    profile: Profile
    sensitive: bool
    data: dict[str, Answer]


def validate(q, v):
    k = q["kind"]
    x = v.value
    y = v.accept
    if k == "text":
        check(
            isinstance(x, str)
            and 0 < len(x) <= 500
            and not y
            and v.mode == "NICE_TO_HAVE",
            422,
        )
        return
    check(isinstance(x, list) and x, 422)
    if k in ("number", "scale"):
        check(
            len(x) == 1
            and len(y) in (0, 2)
            and sorted(y) == y
            and min(x + y) >= (k == "scale")
            and max(x + y) <= 7,
            422,
        )
    else:
        allowed = set(range(len(q["options"])))
        check(all(set(z) <= allowed and len(set(z)) == len(z) for z in [x, y]), 422)
        if k == "rank":
            check(set(x) == allowed and (not y or set(y) == allowed), 422)
        elif k != "multi":
            check(len(x) == 1, 422)


@app.post("/save")
def update(d: Update, c=DB, u=User):
    check(d.profile.lo <= d.profile.hi, 422)
    c.execute(s.select(profiles.c.id).filter_by(uid=u.id).with_for_update()).all()
    qs = {q["id"]: q for q in catalog(c)}
    for key, v in d.data.items():
        check(key in qs and (d.sensitive or not qs[key]["sensitive"]), 422)
        validate(qs[key], v)
    p = mine(c, u)
    c.execute(profiles.update().filter_by(uid=u.id).values(**d.profile.model_dump()))
    drop(c, consent, uid=u.id, scope="sensitive")
    if d.sensitive:
        put(c, consent, uid=u.id, scope="sensitive")
    for t in (answers, prefs):
        drop(c, t, pid=p.id)
    save(c, p.id, d.model_dump()["data"])
    c.execute(scores.delete().where((scores.c.a == p.id) | (scores.c.b == p.id)))
    put(c, audit, uid=u.id, event="saved")
    return True


def people(c):
    return (
        c.execute(
            s.select(profiles, users.c.demo, users.c.active)
            .join(users)
            .join(verified, verified.c.uid == users.c.id)
        )
        .mappings()
        .all()
    )


def related(c, t, a):
    return {
        r.b if r.a == a else r.a: r
        for r in c.execute(s.select(t).where((t.c.a == a) | (t.c.b == a))).mappings()
    }


def public(p):
    return {k: p[k] for k in ("id", "name", "age", "city", "bio", "demo")}


def settings(c):
    return list(
        c.scalars(
            s.select(weights.c.weight)
            .filter_by(version=VERSION)
            .order_by(weights.c.group_id)
        )
    ), one(c, versions, id=VERSION).config


def recommendations(c, p, qs, data, persons):
    a = p.id
    excluded = set(related(c, blocks, a)) | set(related(c, matches, a)) | {a}
    excluded.update(
        r.b if r.a == a else r.a
        for r in c.execute(
            s.select(recs).where(
                ((recs.c.a == a) & (recs.c.status != "shown"))
                | ((recs.c.b == a) & (recs.c.status == "skip"))
            )
        )
    )
    candidates = {
        b: x for b, x in persons.items() if b not in excluded and eligible(p, x)
    }
    w, config = settings(c)
    if compare(data, data, qs, w, config)["status"] == "insufficient":
        return [], "insufficient"
    others = load(c, list(candidates))
    result = []
    for b, x in candidates.items():
        score = compare(data, others[b], qs, w, config)
        if score["status"] == "ok":
            shared = [
                v
                for v in data.get("32", {}).get("value", [])
                if others[b].get("32", {}).get("visible")
                and v in others[b]["32"]["value"]
            ]
            result.append(dict(**public(x), **score, shared=shared))
    return rank(result)[:5], "ready"


@app.get("/state")
def state(c=DB, u=User):
    p = mine(c, u)
    a = p.id
    qs = catalog(c)
    data = load(c, [a])[a]
    persons = {x.id: x for x in people(c)}
    matched = related(c, matches, a)
    cards = []
    for b, m in matched.items():
        own = one(c, interests, a=a, b=b)
        other = one(c, interests, a=b, b=a)
        their = load(c, [b])[b]
        exposed = (
            {k: v["value"] for k, v in their.items() if v["visible"]}
            if own.share and other.share
            else {}
        )
        chat = [
            dict(me=r.sender == a, text=read(r.body))
            for r in c.execute(
                s.select(messages)
                .filter_by(thread=m.thread)
                .order_by(messages.c.created)
            )
        ]
        cards.append(
            dict(
                **public(persons[b]),
                share=own.share,
                exposed=exposed,
                chat=chat,
                alignment=compare(data, their, qs, *settings(c)),
            )
        )
    return dict(
        profile=p,
        data=data,
        qs=qs,
        sensitive=bool(one(c, consent, uid=u.id, scope="sensitive")),
        admin=u.admin,
        matches=cards,
        pending=sum(
            r.a == a and b not in matched for b, r in related(c, interests, a).items()
        ),
        activity=list(
            c.scalars(
                s.select(audit.c.event)
                .filter_by(uid=u.id)
                .order_by(audit.c.created.desc())
                .limit(4)
            )
        ),
        rating=c.scalar(s.select(feedback.c.rating).filter_by(pid=a)),
    )


@app.post("/discover")
def discover(c=DB, u=User):
    p = mine(c, u)
    c.execute(users.update().filter_by(id=u.id).values(seen=now()))
    if p.paused:
        return dict(cards=[], status="paused")
    cards, status = recommendations(
        c, p, catalog(c), load(c, [p.id])[p.id], {x.id: x for x in people(c)}
    )
    for card in cards:
        pair = dict(a=p.id, b=card["id"])
        if not one(c, recs, **pair):
            put(c, recs, **pair)
        drop(c, scores, **pair)
        put(
            c, scores, **pair, version=VERSION, value=card["score"], snapshot=seal(card)
        )
    return dict(cards=cards, status=status)


class Action(BaseModel):
    id: str = ""
    type: Literal[
        "like", "skip", "message", "share", "report", "block", "unmatch", "rate"
    ]
    text: str = Field(default="", max_length=1000)


@app.post("/action")
def act(d: Action, c=DB, u=User):
    p = mine(c, u)
    a = p.id
    b = d.id
    k = d.type
    if k == "rate":
        check(d.text in list("12345"), 422)
        drop(c, feedback, pid=a)
        put(c, feedback, pid=a, rating=int(d.text))
        return True
    check(a != b)
    c.execute(
        s.select(profiles.c.id)
        .where(profiles.c.id.in_([a, b]))
        .order_by(profiles.c.id)
        .with_for_update()
    ).all()
    pair = dict(a=a, b=b)
    rev = dict(a=b, b=a)
    check(b not in related(c, blocks, a))
    m = related(c, matches, a).get(b)
    rec = one(c, recs, **pair)
    check(m or rec and rec.status == "shown")
    put(c, audit, uid=u.id, event=k)
    if k in ("like", "skip"):
        check(not m and one(c, scores, **pair))
        if k == "like":
            target = one(c, profiles, id=b)
            person = one(c, users, id=target.uid)
            check(eligible(mine(c, u), target) and person.active)
            check(not one(c, recs, **rev, status="skip"))
            put(c, interests, **pair)
            if person.demo and not person.password and not one(c, interests, **rev):
                put(c, interests, **rev, share=True)
            if one(c, interests, **rev):
                thread = c.scalar(
                    matches.insert().values(**pair).returning(matches.c.thread)
                )
                put(c, threads, id=thread)
        c.execute(recs.update().filter_by(**pair).values(status=k))
        if k == "skip":
            drop(c, interests, **rev)
    elif k in ("block", "unmatch"):
        if k == "block":
            put(c, blocks, **pair)
        else:
            check(m)
        for direction in (pair, rev):
            for t in (matches, interests, recs, scores):
                drop(c, t, **direction)
        put(c, recs, **pair, status="skip")
    elif k == "report":
        check(d.text.strip(), 422)
        drop(c, reports, **pair)
        put(c, reports, **pair, reason=seal(d.text))
    else:
        check(m)
        if k == "message":
            check(d.text.strip(), 422)
            put(c, messages, thread=m.thread, sender=a, body=seal(d.text))
        if k == "share":
            c.execute(
                interests.update().filter_by(**pair).values(share=~interests.c.share)
            )
    return True


@app.get("/export")
def export(c=DB, u=User):
    p = mine(c, u)
    out = dict(
        email=one(c, identity, uid=u.id).email,
        profile=p,
        data=load(c, [p.id])[p.id],
        verification=one(c, verified, uid=u.id),
        rating=one(c, feedback, pid=p.id),
    )
    for t in (consent, audit, interests, recs, blocks, reports, messages):
        records = [
            dict(r)
            for r in c.execute(
                s.select(t).filter_by(
                    **(
                        {"uid": u.id}
                        if t in (consent, audit)
                        else {"sender": p.id}
                        if t is messages
                        else {"a": p.id}
                    )
                )
            ).mappings()
        ]
        for row in records:
            for k in ("body", "reason"):
                if k in row:
                    row[k] = read(row[k])
        out[t.name] = records
    return out


@app.get("/analytics")
def analytics(c=DB, u=User):
    check(u.admin)
    import numpy as np

    persons = people(c)
    n = len(persons)

    def count(t, *conditions):
        return c.scalar(s.select(s.func.count()).select_from(t).where(*conditions))

    required = list(
        c.scalars(
            s.select(questions.c.id).where(
                ~questions.c.sensitive, questions.c.kind != "text"
            )
        )
    )
    complete = len(
        c.execute(
            s.select(answers.c.pid)
            .where(answers.c.qid.in_(required))
            .group_by(answers.c.pid)
            .having(s.func.count() == len(required))
        ).all()
    )
    rated = count(recs, recs.c.status == "like")
    total = count(recs)
    values = list(c.scalars(s.select(scores.c.value)))
    eligible_count = sum(
        2 for i, p in enumerate(persons) for x in persons[i + 1 :] if eligible(p, x)
    )
    return dict(
        users=n,
        active=count(users, users.c.active, users.c.seen > now() - 2592000),
        completion=round(100 * complete / max(n, 1)),
        acceptance=round(100 * rated / total) if total else None,
        mutual=round(100 * count(matches) / rated) if rated else None,
        eligible=round(eligible_count / max(n, 1), 1),
        satisfaction=c.scalar(s.select(s.func.avg(feedback.c.rating)))
        if count(feedback) >= 5
        else None,
        distribution=np.histogram(values, bins=[0, 60, 70, 80, 90, 101])[0].tolist(),
    )
