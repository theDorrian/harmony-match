import { useState } from "react";
import { Answer, Question, State, useT, groups, Go, request } from "./shared";
import { Button } from "./ui/button";
function Item({
  q,
  v,
  set,
}: {
  q: Question;
  v?: Answer;
  set: (v?: Answer) => void;
}) {
  const t = useT(),
    kind = q.kind;
  const numeric = ["scale", "number"].includes(kind);
  const options = numeric
    ? Array.from({ length: 8 }, (_, i) => String(i))
    : q.options;
  const answer = v ?? {
    importance: 3,
    mode: "NICE_TO_HAVE",
    accept: [],
    value: [],
    visible: false,
  };
  function select(partner: boolean) {
    const val = (partner ? answer.accept : answer.value) as number[];
    function change(x: number[]) {
      if (!partner && !x.length) set();
      else set({ ...answer, [partner ? "accept" : "value"]: x });
    }
    if (numeric && partner)
      return (
        <div className="row">
          {[0, 1].map((i) => (
            <label key={i}>
              {t(i ? "Maximum|Максимум" : "Minimum|Минимум")}
              <input
                type="number"
                min={+(kind === "scale")}
                max={7}
                value={val[i] ?? Number(answer.value[0])}
                onChange={(e) => {
                  const next = val.length
                    ? [...val]
                    : [Number(answer.value[0]), Number(answer.value[0])];
                  next[i] = +e.target.value;
                  change(next);
                }}
              />
            </label>
          ))}
          <button onClick={() => change([])}>↺</button>
        </div>
      );
    return (
      <div className="row choices">
        {options.map((x, i) =>
          kind === "scale" && !i ? null : (
            <button
              key={x}
              aria-pressed={val.includes(i)}
              onClick={() =>
                change(
                  kind === "multi" || partner || kind === "rank"
                    ? val.includes(i)
                      ? val.filter((j) => j !== i)
                      : [...val, i]
                    : [i],
                )
              }
            >
              {kind === "rank" && val.includes(i)
                ? val.indexOf(i) + 1 + ". "
                : ""}
              {t(x)}
            </button>
          ),
        )}
      </div>
    );
  }
  return (
    <article>
      <h3>{t(q.prompt)}</h3>
      {kind === "scale" && (
        <p>
          {t(
            "1 · Low / disagree → 7 · High / agree|1 · Мало / не согласен → 7 · Много / согласен",
          )}
        </p>
      )}
      {kind === "rank" && (
        <p>{t("Choose all in priority order|Выберите все по приоритету")}</p>
      )}
      {kind === "text" ? (
        <textarea
          maxLength={500}
          value={String(answer.value)}
          onChange={(e) =>
            e.target.value ? set({ ...answer, value: e.target.value }) : set()
          }
        />
      ) : (
        select(false)
      )}
      {v && (
        <details>
          <summary>
            {t("Partner preferences & visibility|Пожелания и видимость")}
          </summary>
          {kind !== "text" && (
            <>
              <p>
                {t(
                  "Choose acceptable options, or prohibited ones for a deal breaker. Empty uses your answer.|Выберите подходящие варианты или запрещённые для исключения. По умолчанию используется ваш ответ.",
                )}
              </p>
              {select(true)}
              <div className="grid2">
                <label>
                  {t("Preference|Пожелание")}
                  <select
                    value={v.mode}
                    onChange={(e) => set({ ...v, mode: e.target.value })}
                  >
                    {[
                      "Nice to have|Желательно",
                      "Must have|Обязательно",
                      "Deal breaker|Исключить",
                      "Flexible|Гибко",
                    ].map((m, i) => (
                      <option
                        key={m}
                        value={
                          [
                            "NICE_TO_HAVE",
                            "MUST_HAVE",
                            "DEAL_BREAKER",
                            "FLEXIBLE",
                          ][i]
                        }
                      >
                        {t(m)}
                      </option>
                    ))}
                  </select>
                </label>
                <label>
                  {t("Importance|Важность")}
                  <select
                    value={v.importance}
                    onChange={(e) => set({ ...v, importance: +e.target.value })}
                  >
                    {[1, 2, 3, 4, 5].map((x) => (
                      <option key={x}>{x}</option>
                    ))}
                  </select>
                </label>
              </div>
            </>
          )}
          <label>
            <input
              type="checkbox"
              checked={v.visible}
              onChange={() => set({ ...v, visible: !v.visible })}
            />
            {t(
              q.id === "32"
                ? "Show shared hobbies in recommendations and after mutual disclosure|Показывать общие хобби в подборе и при взаимном раскрытии"
                : "Allow sharing after mutual disclosure|Разрешить показ по взаимному согласию",
            )}
          </label>
          <button onClick={() => set()}>
            {t("Clear answer|Удалить ответ")}
          </button>
        </details>
      )}
    </article>
  );
}
const why = [
  "how principles guide decisions|как принципы влияют на решения",
  "what commitment means to you|как вы понимаете обязательства",
  "how you give and receive support|как вы поддерживаете друг друга",
  "how you spend ordinary days|как вы проводите будни",
  "how you plan a shared budget|как вы планируете бюджет",
  "how you imagine family life|как вы представляете семью",
  "how you handle disagreements|как вы решаете споры",
  "how you protect personal space|как вы защищаете личное пространство",
  "whether your plans fit together|совместимы ли ваши планы",
  "what you could enjoy together|что можно делать вместе",
];
export default function Questions({
  s,
  go,
  refresh,
  done,
}: {
  s: State;
  go: Go;
  refresh: () => Promise<void>;
  done: () => Promise<void>;
}) {
  const t = useT();
  const [data, D] = useState(s.data),
    [sensitive, C] = useState(s.sensitive);
  const sections = Array.from(new Set(s.qs.map((q) => q.category)));
  const [step, N] = useState(() =>
    Math.max(
      0,
      sections.indexOf(
        s.qs.find((q) => !q.sensitive && q.kind !== "text" && !data[q.id])
          ?.category ?? "00",
      ),
    ),
  );
  const qs = s.qs.filter((q) => q.category === sections[step]);
  const [error, E] = useState(false);
  function move(n: number) {
    go(async () => {
      if (
        s.qs.some((q) => {
          const v = data[q.id];
          return (
            v &&
            ((q.kind === "rank" &&
              (v.value.length !== q.options.length ||
                (v.accept.length > 0 &&
                  v.accept.length !== q.options.length))) ||
              (["scale", "number"].includes(q.kind) &&
                v.accept[0] > v.accept[1]))
          );
        })
      ) {
        E(true);
        return;
      }
      E(false);
      await request("save", { profile: s.profile, sensitive, data });
      if (n >= sections.length) await done();
      else {
        await refresh();
        N(n);
      }
      window.scrollTo(0, 0);
    });
  }
  return (
    <div className="narrow">
      <small>
        {step + 1} / {sections.length} ·{" "}
        {t("About 15 min total|Около 15 минут")}
      </small>
      <progress max={sections.length} value={step + 1} />
      <select
        aria-label={t("Section|Раздел")}
        value={step}
        onChange={(e) => move(+e.target.value)}
      >
        {sections.map((id, i) => (
          <option key={id} value={i}>
            {i + 1}. {t(s.qs.find((q) => q.category === id)!.label)}
          </option>
        ))}
      </select>
      <h2>{t(qs[0].label)}</h2>
      <p>
        {t("This helps compare |Сравним, ")}
        {t(why[qs[0].group])}.
      </p>
      {qs.some((q) => q.sensitive) && (
        <label>
          <input
            type="checkbox"
            checked={sensitive}
            onChange={() => {
              if (sensitive)
                D(
                  Object.fromEntries(
                    Object.entries(data).filter(
                      ([id]) => !s.qs.find((q) => q.id === id)?.sensitive,
                    ),
                  ),
                );
              C(!sensitive);
            }}
          />
          {t(
            "I consent to storing and matching optional sensitive answers. Turning this off clears them all on save.|Согласен на хранение и подбор по необязательным личным ответам. Отмена удалит их все при сохранении.",
          )}
        </label>
      )}
      {qs
        .filter((q) => !q.sensitive || sensitive)
        .map((q) => (
          <Item
            key={q.id}
            q={q}
            v={data[q.id]}
            set={(v) => {
              const next = { ...data };
              if (v) next[q.id] = v;
              else delete next[q.id];
              D(next);
            }}
          />
        ))}
      {error && (
        <p role="alert">
          {t(
            "Complete rankings and check range order.|Завершите рейтинг и проверьте границы диапазона.",
          )}
        </p>
      )}
      <div className="row bottom">
        <Button
          variant="outline"
          disabled={!step}
          onClick={() => move(step - 1)}
        >
          {t("Back|Назад")}
        </Button>
        <button onClick={() => move(sections.length)}>
          {t("Save & exit|Сохранить и выйти")}
        </button>
        <Button onClick={() => move(step + 1)}>
          {t(
            step === sections.length - 1
              ? "Finish|Готово"
              : "Save & next|Далее",
          )}
        </Button>
      </div>
    </div>
  );
}
