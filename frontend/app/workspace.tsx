import { useEffect, useState } from "react";
import {
  PolarAngleAxis,
  PolarGrid,
  Radar,
  RadarChart,
  ResponsiveContainer,
  PolarRadiusAxis,
} from "recharts";
import { MapPin, ArrowRight, ShieldCheck } from "lucide-react";
import {
  api,
  useT,
  request,
  ProfileFields,
  State,
  Go,
  groups,
  tabs,
  Pair,
  Card,
  Score,
} from "./shared";
import Questions from "./questions";
import { Button } from "./ui/button";
function Chart({ values }: { values: (number | null)[] }) {
  const t = useT();
  return (
    <ResponsiveContainer width="100%" height={310}>
      <RadarChart
        outerRadius="60%"
        data={values.map((n, i) => ({ label: t(groups[i]), value: n }))}
      >
        <PolarGrid />
        <PolarAngleAxis
          dataKey="label"
          tick={{ fontSize: 11, fill: "currentColor" }}
        />
        <PolarRadiusAxis domain={[0, 100]} axisLine={false} tick={false} />
        <Radar
          isAnimationActive={false}
          dataKey="value"
          stroke="#991b35"
          fill="#b65167"
          fillOpacity={0.32}
        />
      </RadarChart>
    </ResponsiveContainer>
  );
}
function Details({ card }: { card: Score }) {
  const t = useT();
  const list = (arr: number[]) =>
    arr.map((i) => t(groups[i])).join(" · ") || "—";
  return card.status !== "ok" ? (
    <p>{t("Alignment unavailable|Индекс недоступен")}</p>
  ) : (
    <details>
      <summary>
        {t("Compatibility details|Подробнее")} · {card.score}/100
      </summary>
      <p>
        {t(
          "Both sets of requirements passed. The index combines preference fit in each direction. It does not predict success.|Требования обоих выполнены. Индекс учитывает ожидания с обеих сторон и не предсказывает успех.",
        )}
      </p>
      <Chart values={card.categories} />
      {card.categories.map((n, i) => (
        <div className="bar" key={i}>
          {t(groups[i])}
          <b>{n ?? "—"}</b>
        </div>
      ))}
      <p>
        <b>{t("Strongest areas|Сильные стороны")}</b> · {list(card.strengths)}
      </p>
      <p>
        <b>{t("Potential differences|Различия")}</b> · {list(card.differences)}
      </p>
      <p>
        {t("Consider discussing|Темы для обсуждения")} · {list(card.topics)}
      </p>
      <p>
        {t("Coverage|Покрытие")} {card.coverage}% · v{card.version}
      </p>
    </details>
  );
}
function Person({ p }: { p: Pair }) {
  const t = useT();
  return (
    <>
      <div className="row">
        <svg width="56" height="56" viewBox="0 0 60 60" aria-hidden>
          <circle
            cx="30"
            cy="30"
            r="30"
            fill={
              ["#854051", "#3e625d", "#805636", "#354662"][
                p.name.charCodeAt(0) % 4
              ]
            }
          />
          <text x="30" y="39" textAnchor="middle" fontSize="26" fill="white">
            {p.name[0]}
          </text>
        </svg>
        <div>
          <h3>
            {p.name}, {p.age}
          </h3>
          <div className="row">
            <MapPin size={14} />
            {p.city}
            {p.demo && <b>{t("Fictional|Демо")}</b>}
          </div>
        </div>
      </div>
      <p>{p.bio}</p>
    </>
  );
}
const metrics = [
  "Users|Пользователи",
  "Active · 30d|Активны · 30 дн.",
  "Completion %|Заполнение %",
  "Acceptance %|Интерес %",
  "Mutual %|Взаимность %",
  "Eligible pool · profile filters|Выборка по профилю",
  "Satisfaction / 5 · min 5|Оценка / 5 · от 5",
];
function Analytics() {
  const t = useT();
  const [stats, set] = useState<
    Record<string, number> & { distribution: number[] }
  >();
  useEffect(() => {
    request("analytics").then(set);
  }, []);
  return (
    <>
      <h2>{t("Demo analytics|Демоаналитика")}</h2>
      {stats && (
        <>
          <div className="grid3">
            {Object.entries(stats)
              .slice(0, 7)
              .map(([key, n], i) => (
                <article key={key}>
                  {t(metrics[i])}
                  <h2>{typeof n === "number" ? +n.toFixed(2) : "—"}</h2>
                </article>
              ))}
          </div>
          <article>
            <h3>{t("Alignment distribution|Распределение индекса")}</h3>
            {stats.distribution.map((n, i) => (
              <div key={i}>
                {["0–59", "60–69", "70–79", "80–89", "90–100"][i]} · {n}
                <progress max={Math.max(1, ...stats.distribution)} value={n} />
              </div>
            ))}
          </article>
        </>
      )}
    </>
  );
}
export default function Workspace({
  s,
  refresh,
  go,
  fresh,
}: {
  s: State;
  refresh: () => Promise<void>;
  go: Go;
  fresh: boolean;
}) {
  const t = useT();
  const [tab, T] = useState(fresh ? 3 : 0),
    [p, P] = useState(s.profile),
    [cards, C] = useState<Card[]>(),
    [status, A] = useState("");
  const required = s.qs.filter((q) => !q.sensitive && q.kind !== "text");
  const progress = Math.round(
    (100 * required.filter((q) => s.data[q.id]).length) / required.length,
  );
  const radar = groups.map((_, i) => {
    const arr = s.qs.filter(
      (q) => q.group === i && s.data[q.id] && q.kind !== "text",
    );
    return arr.length
      ? (20 * arr.reduce((sum, q) => sum + s.data[q.id].importance, 0)) /
          arr.length
      : null;
  });
  useEffect(() => {
    if (tab > 1) return;
    let live = true;
    request("discover", {})
      .then((r) => {
        if (live) {
          C(r.cards);
          A(r.status);
        }
      })
      .catch(() => {
        if (live) A("error");
      });
    return () => {
      live = false;
    };
  }, [tab, s]);
  const nav = (i: number) => {
    if (i > 1) C(undefined);
    T(i);
    window.scrollTo(0, 0);
  };
  const act = (type: string, id: string, text = "", after?: () => void) =>
    go(async () => {
      if (
        ["block", "unmatch"].includes(type) &&
        !confirm(
          t("Remove this connection and chat?|Удалить пару и переписку?"),
        )
      )
        return;
      if (type === "report") {
        text = prompt(t("Report reason|Причина жалобы")) || "";
        if (!text) return;
      }
      await request("action", { type, id, text });
      after?.();
      await refresh();
      if (type === "like") nav(2);
      if (type === "report") alert(t("Report recorded|Жалоба сохранена"));
    });
  const safety = (id: string) => (
    <>
      <button onClick={() => act("report", id)}>
        {t("Report|Пожаловаться")}
      </button>
      <button onClick={() => act("block", id)}>
        {t("Block|Заблокировать")}
      </button>
    </>
  );
  const events: Record<string, string> = {
    login: "Signed in|Вход",
    saved: "Profile saved|Анкета сохранена",
    like: "Interest sent|Интерес отправлен",
    skip: "Skipped|Пропущено",
    message: "Message sent|Сообщение отправлено",
    share: "Disclosure changed|Доступ изменён",
    block: "Blocked|Блокировка",
    report: "Reported|Жалоба",
    unmatch: "Unmatched|Пара удалена",
  };
  return (
    <div className="wrap workspace">
      <div className="tabs">
        {tabs.slice(0, s.admin ? 6 : 5).map((x, i) => (
          <button key={x} aria-pressed={tab === i} onClick={() => nav(i)}>
            {t(x)}
          </button>
        ))}
      </div>
      {tab === 0 && (
        <>
          <small>
            <ShieldCheck size={16} />
            {t("Simulated verification|Имитация проверки")}
          </small>
          <h2>
            {t("Welcome, |Здравствуйте, ")}
            {s.profile.name}
          </h2>
          <div className="grid3">
            {[progress + "%", s.matches.length, s.pending].map((n, i) => (
              <article key={i}>
                <button onClick={() => nav(i ? 2 : 3)}>
                  {t(
                    [
                      "Profile completion|Заполнение",
                      "Mutual matches|Взаимность",
                      "Pending interests|Ожидают ответа",
                    ][i],
                  )}
                  <ArrowRight size={16} />
                </button>
                <h2>{n}</h2>
              </article>
            ))}
          </div>
          <div className="grid2">
            <article>
              <h3>{t("Your priorities|Ваши приоритеты")}</h3>
              <p>
                {t("Average importance by area|Средняя важность по сферам")}
              </p>
              <Chart values={radar} />
            </article>
            <article>
              <h3>{t("Recent activity|Последние действия")}</h3>
              {Array.from(new Set(s.activity)).map((x, i) => (
                <p key={i}>{t(events[x] || x)}</p>
              ))}
              <hr />
              <p>
                {t(
                  progress === 100
                    ? "Review your boundaries as your plans change.|Пересматривайте границы при смене планов."
                    : "Complete more sections for better coverage.|Заполните больше разделов для лучшего покрытия.",
                )}
              </p>
              <Button onClick={() => nav(3)}>
                {t("Review answers|К анкете")}
              </Button>
            </article>
          </div>
        </>
      )}
      {tab <= 1 && (
        <>
          <h2>{t("Recommended for you|Рекомендации")}</h2>
          <p>
            {t(
              "Preference alignment · out of 100. Fictional profiles automatically return interest.|Индекс совпадения из 100. Демоанкеты автоматически отвечают взаимностью.",
            )}
          </p>
          {!cards?.length && (
            <article>
              {t(
                s.profile.paused
                  ? "Discovery paused|Подбор приостановлен"
                  : status === "insufficient"
                    ? "More answers needed|Нужно больше ответов"
                    : status === "error"
                      ? "Reload to retry|Обновите страницу"
                      : cards
                        ? "No eligible profiles right now|Пока нет подходящих анкет"
                        : "Loading…|Загрузка…",
              )}
            </article>
          )}
          <div className="grid2">
            {cards?.map((x) => (
              <article key={x.id}>
                <Person p={x} />
                <small>
                  {x.score}/100 · {t("Alignment|Совместимость")}
                </small>
                <p>
                  {t("Aligned on|Сходство")} ·{" "}
                  {x.strengths.map((i) => t(groups[i])).join(", ")}
                </p>
                <p>
                  {t("Shared hobbies|Общие хобби")} ·{" "}
                  {x.shared
                    .map((i) => t(s.qs.find((q) => q.id === "32")!.options[i]))
                    .join(", ") || "—"}
                </p>
                <Details card={x} />
                <div className="row">
                  <Button onClick={() => act("like", x.id)}>
                    {t("Express interest|Проявить интерес")}
                  </Button>
                  <button onClick={() => act("skip", x.id)}>
                    {t("Skip|Пропустить")}
                  </button>
                </div>
                <div className="row safety">{safety(x.id)}</div>
              </article>
            ))}
          </div>
        </>
      )}
      {tab === 2 && (
        <div className="narrow">
          <div className="bar">
            <h2>{t(tabs[2])}</h2>
            <button onClick={() => go(refresh)}>{t("Refresh|Обновить")}</button>
          </div>
          <p>
            {t("Pending interests|Ожидают ответа")} · {s.pending}
          </p>
          {!s.matches.length && (
            <Button onClick={() => nav(1)}>{t(tabs[1])}</Button>
          )}
          {s.matches.map((m) => (
            <article key={m.id}>
              <Person p={m} />
              <Details card={m.alignment} />
              <button onClick={() => act("share", m.id)}>
                {t(
                  m.share
                    ? "Withdraw sharing|Отозвать доступ"
                    : "Share marked answers if mutual|Открыть отмеченные ответы взаимно",
                )}
              </button>
              {Object.entries(m.exposed).map(([id, val]) => {
                const q = s.qs.find((q) => q.id === id)!;
                return (
                  <p key={id}>
                    {t(q.prompt)} ·{" "}
                    {typeof val === "string"
                      ? val
                      : val.map((i) => t(q.options[i] ?? String(i))).join(", ")}
                  </p>
                );
              })}
              <hr />
              {m.chat.map((msg, i) => (
                <p className={msg.me ? "mine" : "theirs"} key={i}>
                  {msg.text}
                </p>
              ))}
              <form
                className="row"
                onSubmit={(e) => {
                  e.preventDefault();
                  const form = e.currentTarget;
                  act(
                    "message",
                    m.id,
                    String(new FormData(form).get("text")),
                    () => form.reset(),
                  );
                }}
              >
                <input
                  required
                  name="text"
                  maxLength={1000}
                  placeholder={t("Private message|Личное сообщение")}
                />
                <Button>{t("Send|Отправить")}</Button>
              </form>
              <div className="row safety">
                <button onClick={() => act("unmatch", m.id)}>
                  {t("Unmatch|Удалить пару")}
                </button>
                {safety(m.id)}
              </div>
            </article>
          ))}
        </div>
      )}
      {tab === 3 && (
        <Questions
          refresh={refresh}
          s={s}
          go={go}
          done={async () => {
            await refresh();
            nav(0);
          }}
        />
      )}
      {tab === 4 && (
        <div className="narrow">
          <form
            className="panel"
            onSubmit={(e) => {
              e.preventDefault();
              go(async () => {
                await request("save", {
                  data: s.data,
                  sensitive: s.sensitive,
                  profile: p,
                });
                await refresh();
                nav(0);
              });
            }}
          >
            <h2>{t(tabs[4])}</h2>
            <ProfileFields p={p} change={P} />
            <Button>{t("Save changes|Сохранить")}</Button>
          </form>
          <article>
            <button onClick={() => nav(3)}>
              {t("Edit answers & disclosure|Ответы и видимость")} →
            </button>
            <p>
              {t("Optional satisfaction rating|Добровольная оценка сервиса")}
            </p>
            <div className="row choices">
              {[1, 2, 3, 4, 5].map((n) => (
                <button
                  key={n}
                  aria-pressed={s.rating === n}
                  onClick={() => act("rate", "", String(n))}
                >
                  {n}
                </button>
              ))}
            </div>
            <hr />
            <div className="bar">
              <a href={api + "/export"} target="_blank">
                {t("Export data|Экспорт данных")}
              </a>
              <button
                onClick={() => {
                  if (
                    confirm(
                      t(
                        "Permanently delete account and messages?|Удалить аккаунт и сообщения навсегда?",
                      ),
                    )
                  )
                    go(async () => {
                      await request("delete", {});
                      location.reload();
                    });
                }}
              >
                {t("Delete account|Удалить аккаунт")}
              </button>
            </div>
          </article>
        </div>
      )}
      {tab === 5 && s.admin && <Analytics />}
    </div>
  );
}
