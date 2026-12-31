from concurrent.futures import ThreadPoolExecutor
from dashboardHelper.economySection import generate_html as economy_html
from dashboardHelper.futureSection import generate_html as future_html

_CSS = '''
*, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }
body {
    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Helvetica Neue', Arial, sans-serif;
    background: #F8FAFC;
    color: #0F172A;
    font-size: 14px;
    line-height: 1.5;
}
.tabs {
    display: flex;
    background: #fff;
    border-bottom: 1px solid #E2E8F0;
    position: sticky;
    top: 0;
    z-index: 100;
    box-shadow: 0 1px 4px rgba(0,0,0,0.06);
}
.tab-btn {
    flex: 1;
    padding: 14px 4px;
    border: none;
    background: transparent;
    cursor: pointer;
    font-size: 13px;
    font-weight: 500;
    color: #94A3B8;
    border-bottom: 2px solid transparent;
    transition: color 0.15s, border-color 0.15s;
    font-family: inherit;
}
.tab-btn.active { color: #2563EB; border-bottom-color: #2563EB; font-weight: 600; }
.tab-btn:hover:not(.active) { color: #475569; background: #F8FAFC; }
.container { max-width: 640px; margin: 0 auto; padding: 16px; }
.section { margin-bottom: 20px; }
.section-title { font-size: 15px; font-weight: 600; color: #1E293B; margin-bottom: 12px; }

/* Summary cards */
.summary-cards { display: flex; gap: 10px; align-items: stretch; }
.summary-card-main {
    flex: 1.1; min-width: 0;
    background: #fff; border-radius: 12px; padding: 18px 14px;
    box-shadow: 0 1px 3px rgba(0,0,0,0.07), 0 0 0 1px rgba(0,0,0,0.04);
    display: flex; flex-direction: column; justify-content: center;
}
.summary-cards-right {
    flex: 1; display: grid;
    grid-template-columns: 1fr 1fr; gap: 8px;
}
.summary-card-small {
    background: #fff; border-radius: 10px; padding: 10px 8px;
    box-shadow: 0 1px 3px rgba(0,0,0,0.07), 0 0 0 1px rgba(0,0,0,0.04);
    min-width: 0;
}
.card-label {
    font-size: 10px; font-weight: 600; color: #94A3B8;
    letter-spacing: 0.04em; margin-bottom: 6px;
    white-space: normal; overflow: hidden;
}
.summary-card-main .card-value {
    font-size: 22px; font-weight: 700; color: #0F172A;
    white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
}
.summary-card-small .card-value {
    font-size: 14px; font-weight: 700; color: #0F172A;
    white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
}

/* Budget list */
.budget-list {
    background: #fff;
    border-radius: 12px;
    box-shadow: 0 1px 3px rgba(0,0,0,0.07), 0 0 0 1px rgba(0,0,0,0.04);
    overflow: hidden;
}
.budget-row { padding: 12px 16px; border-bottom: 1px solid #F1F5F9; }
.budget-row:last-child { border-bottom: none; }
.budget-row.overspent { background: #FEF2F2; }
.row-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 3px; }
.cat-name { font-size: 14px; font-weight: 500; color: #1E293B; }
.cat-diff { font-size: 13px; font-weight: 600; }
.row-meta { font-size: 11px; color: #94A3B8; margin-bottom: 7px; }
.progress-bar { height: 5px; background: #E2E8F0; border-radius: 3px; overflow: hidden; }
.progress-fill { height: 100%; border-radius: 3px; }
.progress-normal { background: #2563EB; }
.progress-warn { background: #D97706; }
.progress-over { background: #DC2626; }

/* Budget detail expand */
.row-header-right { display: flex; align-items: center; gap: 8px; }
.detail-toggle {
    background: none; border: none; cursor: pointer;
    color: #94A3B8; font-size: 11px; padding: 2px 2px;
    transition: transform 0.2s ease; line-height: 1;
    font-family: inherit; flex-shrink: 0;
}
.detail-toggle:hover { color: #64748B; }
.detail-toggle.open { transform: rotate(90deg); }
.budget-details { display: none; border-top: 1px dashed #E2E8F0; margin-top: 8px; padding-top: 4px; }
.budget-details.open { display: block; }
.budget-detail-row {
    display: flex; align-items: center; gap: 8px;
    font-size: 12px; padding: 4px 0;
    border-bottom: 1px solid #F8FAFC; color: #475569;
}
.budget-detail-row:last-child { border-bottom: none; }
.detail-rank { font-size: 10px; font-weight: 700; color: #CBD5E1; min-width: 14px; text-align: center; flex-shrink: 0; }
.detail-content { flex: 1; min-width: 0; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.detail-amount { font-weight: 600; color: #1E293B; flex-shrink: 0; }

/* Flow card */
.flow-card {
    background: #fff;
    border-radius: 12px;
    padding: 16px;
    box-shadow: 0 1px 3px rgba(0,0,0,0.07), 0 0 0 1px rgba(0,0,0,0.04);
}
.flow-header { font-size: 15px; font-weight: 700; color: #1E293B; margin-bottom: 10px; }
.flow-subheader { font-size: 12px; font-weight: 600; color: #64748B; margin: 2px 0 8px; }
.flow-row {
    display: flex; justify-content: space-between; align-items: center;
    padding: 5px 0; font-size: 14px; gap: 8px;
}
.flow-row.total-row {
    font-weight: 700;
    border-top: 1px solid #E2E8F0;
    padding-top: 8px; margin-top: 4px;
}
.month-tag {
    font-size: 11px; font-weight: 600; color: #64748B;
    background: #F1F5F9; padding: 2px 7px;
    border-radius: 4px; min-width: 32px; text-align: center;
    flex-shrink: 0;
}
.flow-divider { height: 1px; background: #E2E8F0; margin: 12px 0; }
.flow-cat-group { display: flex; flex-direction: column; flex: 1; min-width: 0; }
.flow-item-desc { font-size: 11px; color: #94A3B8; padding-top: 2px; }
.empty-msg { font-size: 13px; color: #94A3B8; padding: 6px 0; }
.pending-row { opacity: 0.65; font-style: italic; }
.pending-tag { background: #FEF3C7; color: #92400E; }

/* Colors */
.positive { color: #059669; }
.negative { color: #DC2626; }
.dim { color: #64748B; }
.card-value.positive { color: #059669; }
.card-value.negative { color: #DC2626; }

/* Income tooltip */
.income-card { position: relative; }
.info-btn {
    display: inline-flex; align-items: center; justify-content: center;
    width: 13px; height: 13px; border-radius: 50%;
    background: #CBD5E1; color: #64748B;
    border: none; cursor: pointer; font-size: 9px; font-weight: 700;
    margin-left: 4px; vertical-align: middle;
    font-family: inherit; padding: 0; line-height: 1; flex-shrink: 0;
}
.info-btn:hover { background: #94A3B8; color: #fff; }
.income-tooltip {
    display: none; position: absolute;
    top: calc(100% + 6px); left: 0;
    background: #1E293B; color: #F1F5F9;
    border-radius: 8px; padding: 10px 12px;
    font-size: 12px; min-width: 160px;
    box-shadow: 0 4px 16px rgba(0,0,0,0.25);
    z-index: 200; white-space: nowrap;
}
.income-tooltip.show { display: block; }
.tooltip-row {
    display: flex; justify-content: space-between;
    gap: 16px; padding: 2px 0; color: #CBD5E1;
}
.tooltip-special {
    padding-left: 10px; font-size: 11px; color: #94A3B8;
}
.tooltip-plus { color: #34D399; }
.tooltip-total {
    display: flex; justify-content: space-between; gap: 16px;
    border-top: 1px solid #334155; margin-top: 6px; padding-top: 6px;
    font-weight: 600; color: #F1F5F9;
}

/* Responsive: stack summary cards vertically on narrow screens */
@media (max-width: 480px) {
    .summary-cards { flex-direction: column; }
    .summary-card-small .card-value { font-size: 16px; }
}

/* Update time */
.update-time { font-size: 11px; color: #94A3B8; text-align: right; margin-top: 4px; }

/* Weather forecast */
.weather-list {
    display: flex; flex-direction: column; gap: 10px;
}
.weather-card {
    background: #fff; border-radius: 12px; overflow: hidden;
    box-shadow: 0 1px 3px rgba(0,0,0,0.07), 0 0 0 1px rgba(0,0,0,0.04);
}
.weather-card-today { background: #EFF6FF; }
.weather-card-today .weather-card-header { background: #DBEAFE; }
.weather-card-header {
    display: flex; align-items: baseline; gap: 8px;
    padding: 10px 14px 8px; background: #F8FAFC;
    border-bottom: 1px solid #E2E8F0;
}
.weather-day-main { font-size: 15px; font-weight: 700; color: #1E293B; }
.weather-day-sub { font-size: 12px; color: #64748B; }
.weather-slots {
    display: flex;
}
.weather-slot {
    flex: 1; padding: 10px 12px; text-align: center;
    border-right: 1px solid #F1F5F9;
}
.weather-slot:last-child { border-right: none; }
.slot-period { font-size: 12px; font-weight: 600; color: #475569; }
.slot-time { font-size: 10px; color: #94A3B8; margin-top: 1px; }
.slot-temp { font-size: 18px; font-weight: 700; color: #1E293B; margin-top: 6px; }
.slot-rain { font-size: 12px; color: #3B82F6; margin-top: 3px; }
.weather-summary {
    padding: 8px 14px 7px;
    border-top: 1px solid #E2E8F0;
    background: #F8FAFC;
}
.weather-card-today .weather-summary { background: #EBF3FF; }
.weather-summary-item {
    font-size: 11px; color: #475569; line-height: 1.6;
}
.weather-summary-item::before { content: '· '; color: #94A3B8; }

/* Memo group labels */
.memo-group-label {
    font-size: 11px; font-weight: 700; padding: 3px 10px;
    border-radius: 6px; display: inline-block; margin: 10px 0 6px;
    letter-spacing: 0.03em;
}
.memo-group-label:first-child { margin-top: 0; }
.memo-group-expired { background: #FEE2E2; color: #DC2626; }
.memo-group-soon    { background: #FEF3C7; color: #D97706; }
.memo-group-future      { background: #DBEAFE; color: #2563EB; }
.memo-group-far-future  { background: #D1FAE5; color: #065F46; }
.memo-group-other       { background: #F1F5F9; color: #64748B; }

/* Todo / Purchase list in future tab */
.future-list-card {
    background: #fff; border-radius: 12px; overflow: hidden;
    box-shadow: 0 1px 3px rgba(0,0,0,0.07), 0 0 0 1px rgba(0,0,0,0.04);
}
.future-item {
    display: flex; align-items: center;
    padding: 10px 14px; border-bottom: 1px solid #F1F5F9;
    font-size: 13px; gap: 8px;
}
.future-item:last-child { border-bottom: none; }
.future-item-important { background: #FAF5FF; border-left: 3px solid #8B5CF6; }
.future-item-content { flex: 1; color: #1E293B; min-width: 0; }
.important-date-badge {
    font-size: 11px; font-weight: 600;
    color: #5B21B6; background: #EDE9FE;
    padding: 2px 8px; border-radius: 10px;
    flex-shrink: 0; white-space: nowrap;
}
.future-item-age {
    font-size: 10px; font-weight: 600; padding: 2px 8px;
    border-radius: 10px; flex-shrink: 0; white-space: nowrap;
}
.age-today { background: #DCFCE7; color: #059669; }
.age-recent { background: #F1F5F9; color: #64748B; }
.age-warn { background: #FEF3C7; color: #D97706; }
.age-old { background: #FEE2E2; color: #DC2626; }

/* Year toggle tabs */
.year-tabs {
    display: flex; gap: 4px; margin-bottom: 12px; padding: 4px;
    background: #E2E8F0; border-radius: 10px; overflow-x: auto;
}
.year-tab {
    flex: 1; padding: 7px 14px; border: none; border-radius: 7px;
    background: transparent; cursor: pointer;
    font-size: 14px; font-weight: 600; color: #64748B;
    font-family: inherit; line-height: 1.4; transition: all 0.15s;
}
.year-tab.active { background: #fff; color: #2563EB; box-shadow: 0 1px 3px rgba(0,0,0,0.12); }
.year-tab:hover:not(.active) { color: #1E293B; }

/* Month toggle tabs */
.month-tabs {
    display: flex; flex-wrap: wrap; gap: 6px; margin-bottom: 16px;
}
.month-tab {
    padding: 5px 12px;
    border: 1px solid #E2E8F0; border-radius: 20px;
    background: #fff; cursor: pointer;
    font-size: 13px; font-weight: 500; color: #64748B;
    font-family: inherit; line-height: 1.4;
    transition: all 0.15s;
}
.month-tab.active { background: #2563EB; color: #fff; border-color: #2563EB; font-weight: 600; }
.month-tab:hover:not(.active) { background: #F1F5F9; }

/* WIP */
.wip {
    background: #fff; border-radius: 12px;
    padding: 48px 20px; text-align: center;
    color: #94A3B8; font-size: 14px;
    box-shadow: 0 1px 3px rgba(0,0,0,0.07);
}
'''

_JS = '''
function switchTab(btn, name) {
    document.querySelectorAll('.tab-content').forEach(function(el) { el.style.display = 'none'; });
    document.querySelectorAll('.tab-btn').forEach(function(el) { el.classList.remove('active'); });
    document.getElementById('tab-' + name).style.display = 'block';
    btn.classList.add('active');
}
function toggleBudgetDetail(idx) {
    var detail = document.getElementById('bdetail-' + idx);
    var btn = document.getElementById('btoggle-' + idx);
    if (!detail) return;
    var isOpen = detail.classList.toggle('open');
    if (btn) btn.classList.toggle('open', isOpen);
}
function toggleIncomeTooltip(e) {
    e.stopPropagation();
    var t = e.currentTarget.closest('.income-card').querySelector('.income-tooltip');
    if (t) t.classList.toggle('show');
}
function switchYear(y) {
    document.querySelectorAll('.year-pane').forEach(function(el) {
        el.style.display = el.dataset.year === String(y) ? 'block' : 'none';
    });
    document.querySelectorAll('.year-tab').forEach(function(el) {
        el.classList.toggle('active', el.dataset.year === String(y));
    });
}
function switchMonth(y, m) {
    var yearPane = document.querySelector('.year-pane[data-year="' + y + '"]');
    if (!yearPane) return;
    yearPane.querySelectorAll('.month-pane').forEach(function(el) {
        el.style.display = el.dataset.month === String(m) ? 'block' : 'none';
    });
    yearPane.querySelectorAll('.month-tab').forEach(function(el) {
        el.classList.toggle('active', el.dataset.month === String(m));
    });
}
document.addEventListener('click', function() {
    document.querySelectorAll('.income-tooltip').forEach(function(t) { t.classList.remove('show'); });
});
'''


def build_dashboard(gas_url):
    with ThreadPoolExecutor(max_workers=2) as ex:
        econ_f = ex.submit(economy_html, gas_url)
        fut_f  = ex.submit(future_html)
        econ = econ_f.result()
        fut  = fut_f.result()

    return f'''<!DOCTYPE html>
<html lang="zh-TW">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>家庭總覽</title>
<style>{_CSS}</style>
</head>
<body>
<div class="tabs">
  <button class="tab-btn active" onclick="switchTab(this, 'economy')">經濟狀況</button>
  <button class="tab-btn" onclick="switchTab(this, 'future')">未來安排</button>
</div>
<div class="container">
  <div id="tab-economy" class="tab-content">{econ}</div>
  <div id="tab-future" class="tab-content" style="display:none">{fut}</div>
</div>
<script>{_JS}</script>
</body>
</html>'''
