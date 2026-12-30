import { test, expect } from "@playwright/test";
import { randomUUID } from "node:crypto";
test.use({ viewport: { width: 1440, height: 960 } });
test("adult onboarding, matching and deletion", async ({ page: p }) => {
  test.setTimeout(120000);
  p.on("pageerror", (e) => console.log(e.message));
  p.on("response", (r) => {
    if (r.status() >= 400 && r.status() !== 401)
      console.log(r.status(), r.url());
  });
  const button = (name: string) =>
    p.getByRole("button", { name, exact: true }).first();
  const click = (name: string) => button(name).click();
  const fill = (name: string, v: string) =>
    p.getByLabel(name, { exact: name === "City" }).fill(v);
  await p.goto("http://localhost:3000");
  p.setDefaultTimeout(15000);
  await p.waitForTimeout(800);
  const snap = async (name: string) => {
    if (process.env.CAPTURE)
      await p.screenshot({ path: "../docs/" + name + ".png" });
  };
  await snap("landing");
  await p.setViewportSize({ width: 390, height: 840 });
  await snap("mobile");
  await click("EN");
  await expect(p.locator("h1")).toContainText("Новый");
  await click("RU");
  await p.setViewportSize({ width: 1440, height: 960 });
  await click("Create your profile");
  const email = randomUUID() + "@example.com",
    password = randomUUID();
  await fill("Email", email);
  await fill("Password", password);
  await fill("Display name", "River");
  await fill("City", "Dushanbe");
  for (const el of await p.getByRole("checkbox").all())
    if (
      (await el.isVisible()) &&
      !["Only my city", "Pause recommendations"].includes(
        (await el.locator("..").innerText()).trim(),
      )
    )
      await el.check();
  await click("Create account");
  await expect(p.locator("h2")).toHaveText("Background");
  for (let i = 0; i < 20; i++) {
    await expect(p.locator("progress")).toHaveAttribute("value", String(i + 1));
    if (await p.getByRole("checkbox", { name: /I consent/ }).count())
      await p.getByRole("checkbox", { name: /I consent/ }).check();
    for (const choices of await p.locator("article > .choices").all()) {
      const opts = choices.locator("button");
      const n = await opts.count();
      if (i === 2 && n === 3) {
        for (const el of await opts.all()) await el.click();
      } else await opts.nth(n === 7 ? 4 : 0).click();
    }
    if (i === 0) {
      await click("Save & next");
      await expect(p.locator("h2")).toHaveText("Education & career");
      await click("Log out");
      await expect(p.locator("h1")).toBeVisible();
      await click("Log in");
      await fill("Email", email);
      await fill("Password", password);
      await p.locator("form .primary").click();
      await click("Questionnaire");
      await expect(p.locator("h2")).toHaveText("Education & career");
      continue;
    }
    await click(i === 19 ? "Finish" : "Save & next");
  }
  await expect(button("Express interest")).toBeVisible({ timeout: 12000 });
  await p.waitForTimeout(1700);
  await snap("overview");
  await click("Discover");
  await p.locator("summary").first().click();
  await p.waitForTimeout(1600);
  await snap("discovery");
  await click("Express interest");
  await p.getByPlaceholder("Private message").fill("Hello there");
  await click("Send");
  await expect(p.getByText("Hello there")).toBeVisible();
  p.on("dialog", (d) => d.accept());
  await click("Block");
  await expect(p.getByPlaceholder("Private message")).toHaveCount(0);
  await click("Profile");
  await click("Delete account");
  await expect(p.locator("h1")).toBeVisible();
});
