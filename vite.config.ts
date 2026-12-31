import { createHash } from "node:crypto";
import { readdirSync, readFileSync } from "node:fs";
import { defineConfig } from "vite";
import { wedding } from "./src/config";
import { INVITATION_ADMIN_ENDPOINT, INVITATION_SITE_ID, SITE_URL } from "./src/config/invitation-site";
import { t } from "./src/i18n";
// По этому файлу кабинет владельца сверяет, что сайт подключён к своей карточке.
const card = { name: "sakinah-card", generateBundle(this: { emitFile(f: object): string }) { this.emitFile({ type: "asset", fileName: "sakinah-invitation.json", source: JSON.stringify({ format: "sakinah-invitation/1", siteId: INVITATION_SITE_ID, adminEndpoint: INVITATION_ADMIN_ENDPOINT }) + "\n" }); } };
// Что мессенджер показывает вместо голой ссылки: имена, дата, место и кадр из 3D-сцены.
const share = {
  name: "sakinah-share",
  transformIndexHtml(_: string, page: { path: string }) {
    if (page.path !== "/index.html") return;
    const [y, m, d] = wedding.date.slice(0, 10).split("-"), title = `${wedding.names.ky.join(" & ")} — ${t("ky", "title")}`, description = `${t("ky", "coverLine")} ${d}.${m}.${y}, ${wedding.date.slice(11, 16)} · ${wedding.venue}, ${t("ky", "address")}`;
    const og = { "og:type": "website", "og:title": title, "og:description": description, "og:image": `${SITE_URL}/share.jpg`, "og:image:type": "image/jpeg", "og:image:width": "1200", "og:image:height": "630" };
    return [{ name: "description", content: description }, ...Object.entries(og).map(([property, content]) => ({ property, content })), { name: "twitter:card", content: "summary_large_image" }].map((attrs) => ({ tag: "meta", attrs, injectTo: "head" as const }));
  },
};
const print = createHash("sha256"); for (const f of readdirSync("public/deep").sort()) print.update(f).update(readFileSync("public/deep/" + f));
export default defineConfig({ define: { __DEEP__: JSON.stringify(print.digest("hex").slice(0, 10)) }, plugins: [card, share], build: { target: "es2020", assetsInlineLimit: 0, rollupOptions: { input: { main: "index.html", links: "links/index.html" } } } });
