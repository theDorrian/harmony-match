import { createContext, useContext } from "react";
export const languages = ["EN", "RU"];
export const Language = createContext(0);
export function useT() {
  const lang = useContext(Language);
  return (key: string) => key.split("|")[lang] ?? key.split("|")[0];
}
export const groups = [
  "Core values|Ценности",
  "Expectations|Ожидания",
  "Emotions|Эмоции",
  "Lifestyle|Быт",
  "Finances|Финансы",
  "Family|Семья",
  "Communication|Общение",
  "Boundaries|Границы",
  "Future|Будущее",
  "Interests|Интересы",
];
export const tabs = [
  "Overview|Обзор",
  "Discover|Знакомства",
  "Matches|Пары",
  "Questionnaire|Анкета",
  "Profile|Профиль",
  "Analytics|Аналитика",
];
export const api = "http://localhost:8000";
export async function request(path: string, body?: unknown) {
  const r = await fetch(api + "/" + path, {
    credentials: "include",
    ...(body === undefined
      ? {}
      : {
          method: "POST",
          headers: { "Content-Type": "application/json", "X-Harmony": "1" },
          body: JSON.stringify(body),
        }),
  });
  if (!r.ok) throw new Error(String(r.status));
  return r.json();
}
export type Question = {
  id: string;
  group: number;
  category: string;
  kind: string;
  prompt: string;
  options: string[];
  label: string;
  sensitive: boolean;
};
export type Answer = {
  value: number[] | string;
  accept: number[];
  importance: number;
  mode: string;
  visible: boolean;
};
export const defaults = {
  name: "",
  city: "",
  bio: "",
  age: 25,
  gender: "Man",
  seek: "Woman",
  goal: "Long-term",
  lo: 18,
  hi: 45,
  local: false,
  paused: false,
};
export type Profile = typeof defaults;
export type Pair = {
  id: string;
  name: string;
  age: number;
  city: string;
  bio: string;
  demo: boolean;
};
export type Score = {
  status: string;
  score: number;
  coverage: number;
  categories: (number | null)[];
  topics: number[];
  strengths: number[];
  differences: number[];
  version: string;
};
export type Card = Pair & Score & { shared: number[] };
export type Match = Pair & {
  alignment: Score;
  chat: { me: boolean; text: string }[];
  share: boolean;
  exposed: Record<string, Answer["value"]>;
};
export type State = {
  profile: Profile;
  qs: Question[];
  sensitive: boolean;
  data: Record<string, Answer>;
  admin: boolean;
  matches: Match[];
  pending: number;
  activity: string[];
  rating: number;
};
export type Go = (fn: () => Promise<void>) => void;
export function ProfileFields({
  p,
  change,
}: {
  p: Profile;
  change: (v: Profile) => void;
}) {
  const t = useT();
  function field(key: keyof Profile, label: string, options?: string[]) {
    const val = p[key];
    const update = (x: string | number | boolean) => change({ ...p, [key]: x });
    return typeof val === "boolean" ? (
      <label>
        <input
          type="checkbox"
          checked={val}
          onChange={(e) => update(e.target.checked)}
        />
        {t(label)}
      </label>
    ) : (
      <label>
        {t(label)}
        {options ? (
          <select value={val} onChange={(e) => update(e.target.value)}>
            {options.map((x) => (
              <option key={x} value={x.split("|")[0]}>
                {t(x)}
              </option>
            ))}
          </select>
        ) : (
          <input
            required={key !== "bio"}
            minLength={key === "bio" ? 0 : 2}
            maxLength={key === "bio" ? 380 : key === "city" ? 60 : 45}
            type={typeof val === "number" ? "number" : "text"}
            min={key === "hi" ? p.lo : 18}
            max={110}
            value={val || ""}
            onChange={(e) =>
              update(
                typeof val === "number"
                  ? Number(e.target.value)
                  : e.target.value,
              )
            }
          />
        )}
      </label>
    );
  }
  const gender = ["Man|Мужчина", "Woman|Женщина", "Other|Другое"];
  return (
    <>
      <div className="grid2">
        {field("name", "Display name|Псевдоним")}
        {field("age", "Age|Возраст")}
        {field("city", "City|Город")}
        {field("goal", "Looking for|Цель", [
          "Long-term|Долгие отношения",
          "Marriage|Брак",
        ])}
        {field("gender", "I am|Я", gender)}
        {field("seek", "Partner|Партнёр", [...gender, "Any|Любой"])}
        {field("lo", "Minimum age|Возраст от")}
        {field("hi", "Maximum age|Возраст до")}
      </div>
      {field("bio", "Short public bio|Коротко о себе")}
      {field("local", "Only my city|Только мой город")}
      {field("paused", "Pause recommendations|Приостановить подбор")}
    </>
  );
}
