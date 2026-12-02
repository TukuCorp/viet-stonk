(function () {
  if (!window.Chart) return;
  const css = () => getComputedStyle(document.documentElement);
  const tok = (n) => css().getPropertyValue(n).trim();
  const charts = [];
  function base() {
    Chart.defaults.color = tok('--muted');
    Chart.defaults.font.family = 'Inter, "Segoe UI", system-ui, sans-serif';
    Chart.defaults.font.size = 11.5;
    Chart.defaults.borderColor = tok('--grid');
  }
  const grid = () => ({ color: tok('--grid') });
  const narrow = () => window.innerWidth < 520;

  function build() {
    charts.forEach((c) => c.destroy());
    charts.length = 0;
    base();
    const acc = tok('--accent'), bad = tok('--bad'), warn = tok('--warn'), ok = tok('--ok'), s2 = tok('--s2'), s3 = tok('--s3'), muted = tok('--muted');

    // Act I: drawdown depth, horizontal bars
    charts.push(new Chart(document.getElementById('ddChart'), {
      type: 'bar',
      data: { labels: D.ep.labels, datasets: [{ label: 'Peak-to-trough %', data: D.ep.dd, backgroundColor: bad, borderRadius: 5 }] },
      options: { indexAxis: 'y', responsive: true, maintainAspectRatio: false, plugins: { legend: { display: false },
        tooltip: { callbacks: { label: (c) => c.raw + '%' } } },
        scales: { x: { max: 0, grid: grid(), title: { display: true, text: 'VN-Index drawdown, %' } }, y: { grid: { display: false } } } }
    }));

    // Act I: months to trough vs months to regain peak
    charts.push(new Chart(document.getElementById('recChart'), {
      type: 'bar',
      data: { labels: D.ep.labels, datasets: [
        { label: 'Months peak to trough', data: D.ep.ttt, backgroundColor: warn, borderRadius: 5 },
        { label: 'Months trough to prior peak', data: D.ep.rec, backgroundColor: acc, borderRadius: 5 }] },
      options: { indexAxis: 'y', responsive: true, maintainAspectRatio: false,
        plugins: { legend: { position: 'top', labels: { boxWidth: 10 } } },
        scales: { x: { stacked: true, grid: grid(), title: { display: true, text: 'months' } }, y: { stacked: true, grid: { display: false } } } }
    }));

    // Act II: macro, credit growth bars + VN-Index year-end line
    const m = D.macro;
    charts.push(new Chart(document.getElementById('macroChart'), {
      data: { labels: m.years, datasets: [
        { type: 'bar', label: m.bar.label, data: m.bar.data, backgroundColor: s2, borderRadius: 3, yAxisID: 'y' },
        { type: 'line', label: m.line.label, data: m.line.data, borderColor: acc, backgroundColor: acc, pointRadius: narrow() ? 1.5 : 2.5, tension: 0.2, yAxisID: 'y1', spanGaps: true }] },
      options: { responsive: true, maintainAspectRatio: false, interaction: { mode: 'index', intersect: false },
        plugins: { legend: { position: 'top', labels: { boxWidth: 10 } } },
        scales: { y: { position: 'left', grid: grid(), title: { display: true, text: m.bar.unit } },
                  y1: { position: 'right', grid: { display: false }, title: { display: true, text: m.line.unit } },
                  x: { grid: { display: false }, ticks: { autoSkip: true, maxRotation: 0 } } } }
    }));

    // Act II: broker scoreboard (optional)
    const sbEl = document.getElementById('sbChart');
    if (sbEl && D.sb.length) {
      const desks = [...new Set(D.sb.map((r) => r.desk))];
      const pal = [acc, s2, s3, warn, ok, bad, muted];
      charts.push(new Chart(sbEl, {
        type: 'scatter',
        data: { datasets: desks.map((d, i) => ({ label: d, data: D.sb.filter((r) => r.desk === d).map((r) => ({ x: r.year + (i - desks.length / 2) * 0.06, y: r.err, t: r.target, a: r.actual })), backgroundColor: pal[i % pal.length], pointRadius: 5 })) },
        options: { responsive: true, maintainAspectRatio: false,
          plugins: { legend: { position: 'top', labels: { boxWidth: 8 } },
            tooltip: { callbacks: { label: (c) => c.dataset.label + ': target ' + c.raw.t + ' vs close ' + c.raw.a + ' (' + c.raw.y + '%)' } } },
          scales: { x: { grid: { display: false }, ticks: { stepSize: 1, callback: (v) => Number.isInteger(v) ? v : '' }, title: { display: true, text: 'outlook year' } },
                    y: { grid: grid(), title: { display: true, text: 'target vs actual close, %' } } } },
        plugins: [{ id: 'zero', afterDraw(ch) { const y = ch.scales.y.getPixelForValue(0), c = ch.ctx; c.save(); c.strokeStyle = muted; c.setLineDash([4, 4]); c.beginPath(); c.moveTo(ch.chartArea.left, y); c.lineTo(ch.chartArea.right, y); c.stroke(); c.restore(); } }]
      }));
    }

    // Act III: house forecasts, floating range bars + point
    const v = D.views, close = D.close;
    charts.push(new Chart(document.getElementById('viewsChart'), {
      type: 'bar',
      data: { labels: v.map((r) => r.who + ' ' + (r.low === r.high ? r.base : r.low + '-' + r.high) + ' (' + r.date + ')'), datasets: [
        { label: 'Upside to target from ' + close.toLocaleString('en-US'), data: v.map((r) => [close, r.base]), backgroundColor: tok('--accent-soft'), borderColor: acc, borderWidth: 1.5, borderRadius: 4, barPercentage: 0.6 }] },
      options: { indexAxis: 'y', responsive: true, maintainAspectRatio: false,
        plugins: { legend: { position: 'top', labels: { boxWidth: 10 } },
          tooltip: { callbacks: { label: (c) => { const r = v[c.dataIndex]; return r.metric + ': ' + (r.low === r.high ? r.base : r.low + '-' + r.high) + ' (+' + Math.round((r.base / close - 1) * 100) + '%, ' + r.date + ')'; } } } },
        scales: { x: { min: 1500, grid: grid(), title: { display: true, text: v.length ? v[0].unit : '' } }, y: { grid: { display: false } } } }
    }));
  }
  build();
  // Rebuild charts with the right token colors when the theme flips.
  new MutationObserver(build).observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme'] });
  matchMedia('(prefers-color-scheme: dark)').addEventListener('change', build);

  // Rulebook filter
  const btns = document.querySelectorAll('.filters button');
  btns.forEach((b) => b.addEventListener('click', () => {
    btns.forEach((x) => x.setAttribute('aria-pressed', String(x === b)));
    document.querySelectorAll('#rulebook tr[data-layer]').forEach((tr) => { tr.hidden = !(b.dataset.f === 'all' || tr.dataset.layer === b.dataset.f); });
  }));
})();
