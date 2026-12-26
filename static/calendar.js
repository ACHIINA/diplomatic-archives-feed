// Calendar dates are civil dates. Use UTC for arithmetic to avoid DST shifts.
const ReleaseCalendar = (() => {
  const iso = date => date.toISOString().slice(0, 10);
  const parse = day => new Date(day + "T00:00:00Z");
  const today = () => iso(new Date(Date.now() + 9 * 3600000));
  function shiftDay(day, offset) {
    const date = parse(day);
    date.setUTCDate(date.getUTCDate() + offset);
    return iso(date);
  }

  function shiftMonth(day, offset) {
    const date = parse(day);
    date.setUTCMonth(date.getUTCMonth() + offset, 1);
    return iso(date);
  }

  function daysOfMonth(day) {
    const first = shiftMonth(day, 0);
    const last = shiftDay(shiftMonth(day, 1), -1);
    const start = shiftDay(first, -parse(first).getUTCDay());
    const end = shiftDay(last, 6 - parse(last).getUTCDay());
    const dates = [];
    for (let d = start; d <= end; d = shiftDay(d, 1)) dates.push(d);
    return dates;
  }

  function build(scheduled, selected, now) {
    const groups = new Map();
    for (const row of scheduled) {
      const date = row.event_date;
      if (!groups.has(date)) groups.set(date, []);
      groups.get(date).push(row);
    }
    const dates = [...groups.keys()].sort();
    const day = selected || dates[0] || now;
    const month = day.slice(0, 7);
    const monthDates = dates.filter(d => d.startsWith(month));
    return {
      day, month, groups,
      cells: daysOfMonth(day),
      count: monthDates.reduce((sum, d) => sum + groups.get(d).length, 0),
      previous: dates.filter(d => d < day).pop(),
      next: dates.find(d => d > day),
      firstInMonth(offset) {
        const target = shiftMonth(day, offset);
        return dates.find(d => d.startsWith(target.slice(0, 7))) || target;
      },
    };
  }
  return { build, parse, shiftDay, today };
})();
if (typeof module !== "undefined") module.exports = ReleaseCalendar;
