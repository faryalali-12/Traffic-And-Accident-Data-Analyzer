# Traffic & Accident Analyzer — Executive Suite

**Probability & Statistics Decision & Risk Modeling System**  

---

## 🌟 Overview & Key Enhancements

The application provides high-precision statistical analysis, risk estimation, and interactive visualizations for traffic density and accident datasets:
- **Premium & Luxury Dark Obsidian UI/UX**: High-contrast, executive aesthetic with deep obsidian surfaces (`#0B0F19`, `#151E2E`), metallic gold highlights (`#F59E0B`), cyan neon trends (`#06B6D4`), and glowing KPI metrics cards.
- **Dedicated Individual Graph Tabs**: Rather than cramming multiple plots into a cluttered grid, **every single graph is housed on its own spacious, high-resolution tab**, paired with a dedicated statistical metrics & insight sidebar and a high-resolution PNG export button.
- **System Modules**:
  1. **Module 1 — Data Entry**: Interactive form allowing manual logging of Date, Day, Time, Hour, Vehicles Observed, Accidents Recorded, Weather Condition, Road Condition, Severity, and Vehicle Type.
  2. **Module 2 — Data Storage**: Persistent CSV storage, record deletion, and seamless loading of external CSVs and ZIP archives.
  3. **Module 3 — Statistical Analysis**: Precise computation of **Mean**, **Median**, **Mode**, **Range**, **Variance** ($\Sigma(X - \bar{X})^2 / N$), and **Standard Deviation** ($\sqrt{\text{Variance}}$) for both Traffic Volume and Accidents.
  4. **Module 4 — Probability Analysis**: Interactive Conditional Probability explorer ($P(A \mid B) = P(A \cap B) / P(B)$) with step-by-step formula breakdown, peak-hour risk comparisons ($P(\text{Accident} \mid \text{Peak Hour})$), and conditional probability matrices.
  5. **Module 5 — Visual Analytics**: 6 individual, uncluttered tabs for every required graphical representation.
  6. **Module 6 — Report Generation**: Multi-page publication-quality PDF report generation with formatted statistical tables, individual chart pages, and analytical conclusions.

---

## 📊 Graphical Representations (Dedicated Tabs)

1. **📈 1. Hourly Traffic Volume**: Line graph displaying the 24-hour traffic volume curve, highlighting morning (07:00–10:00) and evening (16:00–19:00) rush peaks and min/max traffic hours.
2. **📅 2. Accidents by Day/Time**: Bar chart analyzing collision frequencies across Monday through Sunday.
3. **🌧️ 3. Weather & Accidents**: Comparative bar chart displaying total accidents and conditional accident probabilities $P(\text{Accident} \mid \text{Weather})$ side-by-side.
4. **⚠️ 4. Severity Distribution**: Luxury Donut / Pie chart illustrating proportions of Minor, Moderate, Severe, and Fatal collisions.
5. **📉 5. Traffic Histogram**: Frequency distribution of vehicle volumes with an overlaid fitted Normal Distribution (Gaussian) curve and Mean/Median indicator lines.
6. **🔗 6. Volume vs Accident Correlation**: Scatter plot with Linear Regression trendline ($Y = mX + c$) and Pearson correlation coefficient ($r$) evaluating the relationship between volume and accidents.

---

## 🚀 Installation & Running

### Requirements
- Python 3.10 or newer
- Libraries: `pandas`, `numpy`, `matplotlib`, `reportlab`

```bash
pip install -r requirements.txt
```

### Run the Application
```bash
python main.py
```
