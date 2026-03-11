import re

with open('docs/index.html', 'r', encoding='utf-8') as f:
    content = f.read()

charts = [
    ('chart1_otdr_weekly.png', 'OTDR Weekly Trend'),
    ('chart2_otdr_zone.png', 'OTDR by Zone'),
    ('chart3_aov_histogram.png', 'AOV Histogram'),
    ('chart4_aov_category.png', 'AOV by Category'),
    ('chart5_crr30_heatmap.png', 'CRR-30 Cohort Heatmap'),
    ('chart6_weather_volume.png', 'Volume vs Weather'),
    ('chart7_hourly_demand.png', 'Hourly Demand'),
]

for fname, label in charts:
    pattern = r'<div class="chart-placeholder">.*?' + re.escape(label) + r'.*?</div>'
    replacement = f'<img src="{fname}" alt="{label}" style="width:100%;border-radius:6px;margin-top:8px">'
    new_content = re.sub(pattern, replacement, content, flags=re.DOTALL)
    if new_content == content:
        print(f'NOT FOUND: {label}')
    else:
        print(f'Replaced: {label}')
        content = new_content

with open('docs/index.html', 'w', encoding='utf-8') as f:
    f.write(content)

remaining = content.count('chart-placeholder')
imgs = content.count('<img src="chart')
print(f'Remaining placeholders: {remaining} | Chart imgs: {imgs}')
