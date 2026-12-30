"use client";
import { useEffect, useState } from "react";
import {
  ArrowRight,
  Globe2,
  Moon,
  Sun,
  ShieldCheck,
  SlidersHorizontal,
  MessagesSquare,
  LockKeyhole,
  ChevronDown,
} from "lucide-react";
import { z } from "zod";
import { zodResolver } from "@hookform/resolvers/zod";
import { useForm } from "react-hook-form";
import {
  Language,
  languages,
  useT,
  defaults,
  ProfileFields,
  request,
  State,
  Go,
} from "./shared";
import { Button } from "./ui/button";
import Workspace from "./workspace";
const schema = z.object({
  email: z.email(),
  password: z.string().min(10).max(128),
});
export default function Page() {
  const [lang, L] = useState(0);
  const [dark, D] = useState(false);
  useEffect(() => {
    const id = setTimeout(() => {
      L(Number(localStorage.lang) || 0);
      document.documentElement.lang =
        languages[Number(localStorage.lang) || 0].toLowerCase();
      D(localStorage.dark === "true");
    }, 0);
    return () => clearTimeout(id);
  }, []);
  return (
    <Language.Provider value={lang}>
      <main className={dark ? "dark" : ""}>
        <Home
          controls={
            <>
              <button
                onClick={() => {
                  const n = 1 - lang;
                  L(n);
                  localStorage.lang = n;
                  document.documentElement.lang = languages[n].toLowerCase();
                }}
              >
                <Globe2 size={17} />
                {languages[lang]}
                <ChevronDown size={13} />
              </button>
              <button
                aria-label={lang ? "Тема" : "Theme"}
                onClick={() => {
                  D(!dark);
                  localStorage.dark = !dark;
                }}
              >
                {dark ? <Sun size={18} /> : <Moon size={18} />}
              </button>
            </>
          }
        />
      </main>
    </Language.Provider>
  );
}
function Home({ controls }: { controls: React.ReactNode }) {
  const t = useT();
  const [s, S] = useState<State>(),
    [mode, M] = useState(""),
    [p, P] = useState(defaults),
    [busy, B] = useState(false),
    [err, E] = useState(""),
    [fresh, F] = useState(false);
  const {
    register,
    handleSubmit,
    reset,
    formState: { errors },
  } = useForm({ resolver: zodResolver(schema) });
  useEffect(() => {
    request("state")
      .then(S)
      .catch(() => {});
  }, []);
  const go: Go = async (fn) => {
    E("");
    B(true);
    try {
      await fn();
    } catch (e) {
      const code = (e as Error).message;
      E(
        (
          {
            "401":
              "Check your login or sign in again.|Проверьте данные и войдите снова.",
            "409": "Email already registered.|Этот адрес уже зарегистрирован.",
            "429": "Please wait a minute.|Пожалуйста, подождите минуту.",
          } as Record<string, string>
        )[code] ||
          "Could not save. Check your entries and connection.|Проверьте данные и соединение.",
      );
    } finally {
      B(false);
    }
  };
  const signup = mode === "register";
  const open = (m: string) => {
    M(m);
    reset();
    E("");
    window.scrollTo(0, 0);
  };
  const login = "Log in|Войти",
    start = "Get started|Начать",
    how = "How it works|Как это работает",
    privacy = "Privacy|Приватность",
    faq = "FAQ|Вопросы";
  const policy =
    "Only consenting adults may participate. Use a pseudonym and keep identifying details out of your bio. Your name, age, city, bio and alignment summary appear to selected candidates. Optional answers require consent. Only responses marked for sharing can be revealed after both people agree. You can withdraw, block, export or delete in Profile. Verification is simulated. Use fictional data here.|Только для совершеннолетних и с их согласия. Используйте псевдоним и не указывайте личные данные в описании. Избранные кандидаты видят имя, возраст, город, описание и сводку совместимости. Необязательные ответы требуют согласия. Только отмеченные ответы открываются по взаимному согласию. Доступны блокировка, экспорт и удаление. Проверка имитируется. Используйте вымышленные данные.";
  const steps = [
    [
      SlidersHorizontal,
      "Define what matters|Определите главное",
      "Choose your priorities, preferences and boundaries across 20 areas of life.|Выберите приоритеты, пожелания и границы в 20 сферах жизни.",
    ],
    [
      ShieldCheck,
      "Explore compatibility|Изучите совместимость",
      "See how your preferences align in both directions, including where you differ.|Узнайте, в чём совпадают ваши ожидания и что стоит обсудить.",
    ],
    [
      MessagesSquare,
      "Connect by choice|Начните общение",
      "Start a private conversation only when interest is mutual.|Начните личную переписку только при взаимном интересе.",
    ],
  ] as const;
  return (
    <>
      <header>
        <div className="wrap bar">
          <button
            className="logo"
            onClick={() => (s ? location.reload() : open(""))}
          >
            <span />
            Harmony
          </button>
          {!s && !mode && (
            <nav>
              <a href="#how">{t(how)}</a>
              <a href="#privacy">{t(privacy)}</a>
              <a href="#faq">{t(faq)}</a>
            </nav>
          )}
          <div className="row">
            {controls}
            {s ? (
              <button
                onClick={() =>
                  go(async () => {
                    await request("logout", {});
                    location.reload();
                  })
                }
              >
                {t("Log out|Выйти")}
              </button>
            ) : (
              <>
                <button onClick={() => open("login")}>{t(login)}</button>
                <Button className="join" onClick={() => open("register")}>
                  {t(start)}
                </Button>
              </>
            )}
          </div>
        </div>
      </header>
      {busy && (
        <div role="status" className="busy">
          {t("Working…|Загрузка…")}
        </div>
      )}
      {err && (
        <button role="alert" className="toast" onClick={() => E("")}>
          {t(err)} ×
        </button>
      )}
      {s ? (
        <Workspace
          s={s}
          refresh={async () => S(await request("state"))}
          go={go}
          fresh={fresh}
        />
      ) : mode ? (
        <form
          className="panel auth"
          onSubmit={handleSubmit((d) =>
            go(async () => {
              await request(mode, {
                ...d,
                ...(signup
                  ? { profile: p, adult: true, verify: true, terms: true }
                  : {}),
              });
              F(signup);
              S(await request("state"));
              reset();
              window.scrollTo(0, 0);
            }),
          )}
        >
          <h2>
            {t(
              signup
                ? "Create your profile|Создать профиль"
                : "Welcome back|С возвращением",
            )}
          </h2>
          <label>
            {t("Email|Почта")}
            <input type="email" required {...register("email")} />
          </label>
          <label>
            {t("Password · 10+ characters|Пароль · от 10 символов")}
            <input
              type="password"
              required
              minLength={10}
              {...register("password")}
            />
          </label>
          {Object.keys(errors).length > 0 && (
            <p>{t("Check email and password|Проверьте почту и пароль")}</p>
          )}
          {signup && (
            <>
              <ProfileFields p={p} change={P} />
              <details>
                <summary>
                  {t("Terms and privacy|Условия и приватность")}
                </summary>
                <p>{t(policy)}</p>
              </details>
              {[
                "I confirm I am 18 or older|Мне исполнилось 18 лет",
                "I agree to the terms and privacy notice|Я принимаю условия и политику приватности",
                "Run simulated identity verification|Пройти имитацию проверки личности",
              ].map((x) => (
                <label key={x}>
                  <input type="checkbox" required />
                  {t(x)}
                </label>
              ))}
            </>
          )}
          <Button disabled={busy}>
            {t(signup ? "Create account|Создать аккаунт" : login)}{" "}
            <ArrowRight />
          </Button>{" "}
          <button type="button" onClick={() => open("")}>
            {t("Cancel|Отмена")}
          </button>
        </form>
      ) : (
        <>
          <div className="hero">
            <div className="art" />
            <div className="wrap">
              <div className="copy">
                <small>
                  {t(
                    "Compatibility-first matchmaking|Знакомства по совместимости",
                  )}
                </small>
                <h1>
                  {t("A deeper way|Новый способ")}
                  <br />
                  {t("to |найти ")}
                  <em>{t("connect.|близкого.")}</em>
                </h1>
                <p>
                  {t(
                    "Meet people who share your values, lifestyle and vision for the future. Built for lasting relationships.|Знакомьтесь с теми, кто разделяет ваши ценности, образ жизни и планы на будущее. Для серьёзных отношений.",
                  )}
                </p>
                <div className="row">
                  <Button onClick={() => open("register")}>
                    {t("Create your profile|Создать профиль")}{" "}
                    <ArrowRight size={18} />
                  </Button>
                  <Button variant="outline" asChild>
                    <a href="#how">{t(how)}</a>
                  </Button>
                </div>
                <div className="trust">
                  <LockKeyhole size={15} />
                  {t("Private by design|Защита данных")} <i />{" "}
                  {t("Adults 18+|Только 18+")} <i />{" "}
                  {t("Free to join|Бесплатно")}
                </div>
              </div>
            </div>
          </div>
          <section id="how" className="wrap">
            <small>Harmony</small>
            <h2>{t(how)}</h2>
            <div className="grid3">
              {steps.map(([Icon, a, b], i) => (
                <article key={a}>
                  <div className="row">
                    <Icon />
                    <small>0{i + 1}</small>
                  </div>
                  <h3>{t(a)}</h3>
                  <p>{t(b)}</p>
                </article>
              ))}
            </div>
          </section>
          <section id="privacy" className="wrap">
            <h2>{t(privacy)}</h2>
            <p>{t(policy)}</p>
          </section>
          <section id="faq" className="wrap">
            <h2>{t(faq)}</h2>
            {[
              [
                "What does the index mean?|Что означает индекс?",
                "It measures two-way preference alignment out of 100. It cannot predict relationship success.|Он измеряет взаимное соответствие предпочтениям по шкале до 100 и не предсказывает успех отношений.",
              ],
              [
                "Can I skip questions?|Можно пропустить вопросы?",
                "Yes. Limited coverage may prevent introductions.|Да. При нехватке ответов подбор может быть недоступен.",
              ],
              [
                "Are the profiles real?|Анкеты настоящие?",
                "Demo profiles are fictional and automatically return interest. They do not send replies.|Демоанкеты вымышлены и автоматически отвечают взаимностью, но не пишут сообщений.",
              ],
            ].map(([q, a]) => (
              <details key={q}>
                <summary>{t(q)}</summary>
                <p>{t(a)}</p>
              </details>
            ))}
          </section>
          <footer className="wrap bar">
            © Harmony · 18+ <a href="#privacy">{t(privacy)}</a>
            <a href="#faq">{t(faq)}</a>
          </footer>
        </>
      )}
    </>
  );
}
