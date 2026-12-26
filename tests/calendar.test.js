const test = require("node:test");
const assert = require("node:assert/strict");
const { build, shiftDay, today } = require("../static/calendar.js");

const rows = ["2027-01-01", "2026-12-28", "2026-12-28", "2027-03-22"]
  .map(event_date => ({ event_date }));

test("select earliest upcoming date, group notices, exclude adjacent months from counts", () => {
  const cal = build(rows, null, "2026-12-26");
  assert.equal(cal.day, "2026-12-28");
  assert.deepEqual(cal.groups.get(cal.day), rows.slice(1, 3));
  assert.equal(cal.count, 2);
  assert.equal(cal.cells[0], "2026-11-29");
  assert.equal(cal.cells.at(-1), "2027-01-02");
  assert.equal(cal.previous, undefined);
  assert.equal(cal.next, "2027-01-01");
  assert.equal(cal.firstInMonth(1), cal.next);
});

test("skip empty months only when jumping between scheduled days", () => {
  const cal = build(rows, "2027-01-31");
  assert.equal(cal.cells.length, 42);
  assert.equal(cal.previous, "2027-01-01");
  assert.equal(cal.next, "2027-03-22");
  assert.equal(cal.firstInMonth(-1), "2026-12-28");
  assert.equal(cal.firstInMonth(1), "2027-02-01");
  assert.equal(build(rows, cal.next).next, undefined);
});

test("empty schedule falls back to today, full weeks include leap day", () => {
  const cal = build([], null, "2028-02-29");
  assert.equal(cal.day, "2028-02-29");
  assert.equal(cal.count, 0);
  assert.equal(cal.cells.length, 35);
  assert.ok(cal.cells.includes(cal.day));
  assert.equal(shiftDay("2028-03-01", -1), cal.day);
  assert.equal(shiftDay("2027-03-14", 7), "2027-03-21");
  assert.equal(build([], "2026-02-01").cells.length, 28);
});

test("today advances at midnight in Japan regardless of browser time zone", t => {
  const now = t.mock.method(Date, "now", () => Date.parse("2026-12-31T14:59:59Z"));
  assert.equal(today(), "2026-12-31");
  now.mock.mockImplementation(() => Date.parse("2026-12-31T15:00:00Z"));
  assert.equal(today(), "2027-01-01");
});
