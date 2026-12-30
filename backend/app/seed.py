import random
from argon2 import PasswordHasher
from .db import *
from .catalog import catalog
from .matching import CONFIG, VERSION

ph = PasswordHasher()
cities = "Dushanbe Khujand Tashkent Almaty Astana Bishkek Berlin Munich Zurich".split()


def rows(c, t, items):
    if not items:
        return
    if c.dialect.name == "postgresql" and t in (answers, prefs):
        with c.connection.driver_connection.cursor().copy(
            f"COPY {t.name} (pid,qid,cipher) FROM STDIN"
        ) as stream:
            for item in items:
                stream.write_row(tuple(item.values()))
    else:
        c.execute(t.insert(), items)


def save(c, pid, data):
    for t, key in [(answers, True), (prefs, False)]:
        rows(
            c,
            t,
            [
                dict(
                    pid=pid,
                    qid=k,
                    cipher=seal(
                        v["value"]
                        if key
                        else {i: j for i, j in v.items() if i != "value"}
                    ),
                )
                for k, v in data.items()
            ],
        )


def generate(seed, count, qs):
    r = random.Random(seed)
    for i in range(count):
        close = i < 9
        female = 0 < i < 11 or i >= 11 and r.random() < 0.5
        name = r.choice(
            (
                "Mira Lina Sara Zara Yasmin Ava Nora Dana Laila Sofia Maya"
                if female
                else "Omar Timur Daniel Leon Adam Ali Amir Max"
            ).split()
        )
        if close:
            name = "Amir Mira Lina Sara Zara Yasmin Ava Nora Dana".split()[i]
        role = r.choice(
            [
                "Architect",
                "Teacher",
                "Designer",
                "Photographer",
                "Engineer",
                "Editor",
                "Researcher",
            ]
        )
        edu = r.choice(["college", "university", "vocational school"])
        social = r.randint(1, 7)
        bio = f"{role} · {edu}. I enjoy " + (
            "busy cafés and weekend trips."
            if social > 4
            else "slow mornings and quiet walks."
        )
        if close:
            bio = [
                "Machine learning engineer. A quiet, ambitious homebody into technology, gaming, anime and science.",
                "Architect and amateur stargazer. I love thoughtful conversations and quiet evenings.",
                "Illustrator, science reader and enthusiastic home cook.",
                "Software developer. Exploring new cities, one museum at a time.",
                "Researcher who loves strategy games and long walks.",
                "Teacher, painter and occasional gamer.",
                "Editor with a soft spot for science fiction.",
                "Designer interested in sustainable living.",
                "Engineer, reader and weekend hiker.",
            ][i]
        p = dict(
            name=name,
            age=28 if i == 0 else r.randint(24, 33) if close else r.randint(19, 58),
            city="Dushanbe" if i < 11 else r.choice(cities),
            bio=bio,
            gender="Woman" if female else "Man",
            seek="Man" if female else "Woman",
            goal="Long-term"
            if close
            else "Marriage"
            if i < 11
            else r.choice(["Long-term", "Marriage"]),
            local=False if close else r.random() < 0.25,
            lo=20 if close else 18,
            hi=39 if close else 60,
            paused=False,
        )
        data = {}
        for j, q in enumerate(qs):
            k = q["kind"]
            n = len(q["options"])
            if k == "text":
                continue
            if k == "multi":
                x = [0, 1, 2, 3] if close else r.sample(range(n), 3)
            elif k == "rank":
                x = [0, 1, 2] if close else r.sample(range(n), n)
            elif n:
                x = [
                    {28: 1, 39: 1, 44: 2, 65: 1}.get(j, 0) if close else r.randrange(n)
                ]
            else:
                v = (
                    {
                        1: 2,
                        2: 6,
                        5: 7,
                        7: 5,
                        8: 7,
                        9: 7,
                        36: 7,
                        37: 1,
                        38: 2,
                        57: 7,
                        60: 7,
                        69: 7,
                        76: 7,
                    }.get(j, 5)
                    if close
                    else {1: social, 36: 8 - social, 37: social}.get(j, r.randint(1, 7))
                )
                x = [
                    max(
                        1,
                        min(
                            7,
                            v
                            + (
                                r.randint(-2, 2)
                                if close and i and r.random() < 0.15 + i * 0.08
                                else 0
                            ),
                        ),
                    )
                ]
            data[q["id"]] = dict(
                value=x,
                accept=[],
                importance=r.randint(1, 5),
                mode="NICE_TO_HAVE",
                visible=j in (32, 36, 44),
            )
        yield p, data


def seed(c, count=1000):
    if c.scalar(s.select(forms.c.id)):
        return
    qs = catalog()
    c.execute(forms.insert().values(id="v1", version="1"))
    c.execute(versions.insert().values(id=VERSION, config=CONFIG))
    rows(c, weights, [dict(version=VERSION, group_id=i, weight=1.0) for i in range(10)])
    for i, q in enumerate(qs):
        if not i % 4:
            c.execute(
                categories.insert().values(
                    id=q["category"], form="v1", label=q["label"], group_id=q["group"]
                )
            )
        c.execute(
            questions.insert().values(
                **{k: q[k] for k in ("id", "category", "kind", "prompt", "sensitive")}
            )
        )
        rows(
            c,
            options,
            [dict(qid=q["id"], pos=j, label=o) for j, o in enumerate(q["options"])],
        )
    for i, (p, data) in enumerate(generate(int(os.getenv("SEED", "42")), count, qs)):
        uid = c.scalar(
            users.insert()
            .values(
                admin=i == 0,
                demo=True,
                password=None
                if i
                else ph.hash(
                    secret("DEMO_PASSWORD", lambda: secrets.token_urlsafe(18))
                ),
            )
            .returning(users.c.id)
        )
        if not i:
            c.execute(
                identity.insert().values(uid=uid, email="harmony.demo@example.com")
            )
        c.execute(verified.insert().values(uid=uid))
        pid = c.scalar(profiles.insert().values(uid=uid, **p).returning(profiles.c.id))
        save(c, pid, data)


if __name__ == "__main__":
    with engine.begin() as c:
        seed(c)
