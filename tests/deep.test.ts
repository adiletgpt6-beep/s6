import { existsSync, readFileSync, statSync } from "node:fs";
import { gunzipSync } from "node:zlib";
import * as T from "three";
import { describe, expect, it } from "vitest";
import { at, basis, heading, R, ROUND } from "../src/deep/globe";
import { from, MOODS } from "../src/deep/mood";
import { peaks } from "../src/deep/peaks";
import { CUT, KEYS, leg, LEGS, line, ORDER, script } from "../src/deep/story";

const file = (name: string) => new URL(`../public/deep/${name}`, import.meta.url), book = (name: string) => { const b = gunzipSync(readFileSync(file(name))); return JSON.parse(b.subarray(4, 4 + b.readUInt32LE(0)).toString()) as Record<string, Record<string, unknown>>; };

describe("планета", () => {
  it("дорога замыкается в круг, вверх — от центра", () => {
    expect(at(0, 0, 0).distanceTo(at(ROUND, 0, 0))).toBeLessThan(1e-6); expect(at(120, 7, 3).length()).toBeCloseTo(R + 3, 6);
    const m = basis(90, 5, 0.4, new T.Matrix4()); expect(m.determinant()).toBeCloseTo(1, 6); expect(new T.Vector3().setFromMatrixColumn(m, 1).distanceTo(at(90, 5, 0).normalize())).toBeLessThan(1e-6);
  });
  it("солнце по азимуту 0 — впереди, по 90 — справа", () => { const m = basis(50, 0, 0, new T.Matrix4()).invert(); expect(heading(50, 0, 0).transformDirection(m).z).toBeCloseTo(-1, 6); expect(heading(50, 90, 0).transformDirection(m).x).toBeCloseTo(1, 6); });
  it("горы стоят лицом к дороге и видны только в Кыргызстане", () => {
    const p = peaks(false), n = p.mesh.geometry.attributes.normal, eye = new T.Vector3(0, R + 3, 0); let low = 1; for (let i = 0; i < n.count; i++) low = Math.min(low, n.getY(i)); expect(low).toBeGreaterThan(0);
    for (const [s, seen] of [[90, false], [from("kg") + 15, true], [from("kz"), false]] as const) { p.update(s, eye, 0); expect(p.mesh.visible, String(s)).toBe(seen); }
  });
  it("участки идут без пропусков вокруг всей планеты", () => { MOODS.forEach((m, i) => expect(m.from).toBeCloseTo(i ? MOODS[i - 1].to : 0, 3)); expect(MOODS[MOODS.length - 1].to).toBeCloseTo(ROUND, 2); expect(MOODS[MOODS.length - 1].night).toBe(1); });
});

describe("рассказ", () => {
  const x = KEYS.map((k) => k.t), pose = script(), end = leg("finale") + 1;
  it("точки стоят по порядку, главы длиннее экрана", () => { for (let i = 1; i < x.length; i++) expect(x[i], `точка ${i}`).toBeGreaterThan(x[i - 1]); for (const [name, n] of LEGS) if (name !== "plan") expect(n, name).toBeGreaterThan(1); expect(LEGS.reduce((a, l) => a + l[1], 0), "весь путь").toBeLessThan(16); expect(ORDER.slice(-2)).toEqual(["rsvp", "finale"]); });
  it("машина не катится назад, камера не скачет", () => {
    let was = pose(0); const step = 0.01;
    for (let t = step; t <= end; t += step) { const p = pose(t); expect(p.s, `место ${t.toFixed(2)}`).toBeGreaterThanOrEqual(was.s - 1e-9); if (p.space < 0.05) { expect(Math.hypot(...p.eye.map((v, i) => v - was.eye[i])), `камера ${t.toFixed(2)}`).toBeLessThan(0.9); expect(p.eye[1], `высота ${t.toFixed(2)}`).toBeGreaterThan(1.2); } was = p; }
  });
  it("камера проходит под воротами и мимо фонарей, а не сквозь столбы", () => {
    // Отметка вдоль дороги и радиус столба; все стоят в 2,95 м от оси (scripts/planet: s_start.py, s_kg.py).
    const posts = [[24, 0.36], [13.4, 0.12], [17.6, 0.12], [21.6, 0.12], [132.4, 0.25]];
    for (let t = 0; t < leg("ru"); t += 0.004) { const p = pose(t), s = p.s + p.eye[2]; for (const [y, r] of posts) expect(Math.hypot(s - y, Math.abs(p.eye[0]) - 2.95), `столб ${y}, место ${t.toFixed(2)}`).toBeGreaterThan(r + 0.4); }
  });
  it("каждая страна встречает гостя на своём участке", () => { for (const name of ["kg", "ru", "kz", "uz", "tr", "en"] as const) { const m = MOODS.find((q) => q.name === name)!, s = pose(leg(name) + 0.55).s; expect(s, name).toBeGreaterThan(m.from); expect(s, name).toBeLessThan(m.to); } expect(pose(leg("dress") + 0.5).s).toBeGreaterThan(from("atelier")); expect(pose(leg("place") + 0.5).s).toBeGreaterThan(from("palace")); });
  it("пока гость читает, машина почти стоит", () => { for (const name of ["date", "count", "dress", "place", "uz", "en"] as const) expect(pose(leg(name) + 0.7).s - pose(leg(name) + 0.4).s, name).toBeLessThan(9); });
  it("в финале видна вся планета", () => { const p = pose(leg("finale") + 0.5); expect(p.space).toBe(1); expect(p.eye[1]).toBeGreaterThan(300); });
  it("кривая не перелетает точки", () => { const f = line([0, 1, 2, 3], [0, 5, 5, 9]); for (let v = 0; v <= 3; v += 0.05) { expect(f(v)).toBeGreaterThanOrEqual(-1e-9); expect(f(v)).toBeLessThanOrEqual(9 + 1e-9); if (v >= 1 && v <= 2) expect(f(v)).toBeCloseTo(5, 6); } });
  it("фильм идёт только вперёд и доходит до финала", () => { const t = CUT.map(([n, u]) => leg(n) + u); for (let i = 1; i < t.length; i++) expect(t[i], `кадр ${i}`).toBeGreaterThan(t[i - 1]); expect(CUT[CUT.length - 1][0]).toBe("finale"); });
});

describe("файлы сцены", () => {
  it("у каждого участка есть модель и карты света для полного и среднего качества", () => { for (const m of MOODS) for (const end of [".bin", "-s.webp", "-g.webp", "-s-m.webp", "-g-m.webp"]) expect(existsSync(file(m.name + end)), m.name + end).toBe(true); });
  it("общие файлы на месте", () => { for (const f of ["cover.webp", "charm.webp", "relief.webp", "reel.mp4", "reel-m.mp4", "car.bin", "props.bin", "clouds.bin", "flora.bin", "globe.bin", "tiles.webp", "tiles-m.webp", "detail.webp"]) expect(existsSync(file(f)), f).toBe(true); });
  it("вступление весит немного: обложка и фильм успевают скачаться, пока гость читает открытку", () => { const kb = (f: string) => statSync(file(f)).size / 1024; expect(kb("cover.webp")).toBeLessThan(330); expect(kb("relief.webp") + kb("charm.webp")).toBeLessThan(140); expect(kb("reel.mp4")).toBeLessThan(2300); expect(kb("reel-m.mp4")).toBeLessThan(1100); });
  it("вся планета собрана: земля каждого участка с ночным и дневным цветом", () => { const b = book("globe.bin"); for (const m of MOODS) for (const k of ["c", "d", "n"]) expect(b[`earth-${m.name}`]?.[k], `${m.name}.${k}`).toBeTruthy(); expect(b.cap0 && b.cap1 && b.trees && b.glows).toBeTruthy(); });
});
