# Public School Dropout and Retention in India (UDISE+)

**Course:** BMSCE - 23CS5PCDEV  
**Team Size:** 4  

## Project Goal
This project focuses on the exploratory analysis of public school dropout and retention across states in India using UDISE+ data. The central objective is to understand where, and for whom, are students leaving school or staying, and how has that changed over time. Through an interactive Streamlit and Plotly dashboard, alongside statistical analyses, the study highlights regional disparities, demographic patterns, and longitudinal trends without applying predictive or black-box modeling.

## Folder Layout

```text
data/
  incoming/        # Drop ALL CSV/MD/PY files here, unsorted
  raw_small/       # Small cleaned CSVs (under 50 MB), tracked in git
  big/             # Files 50 MB or larger, NEVER tracked in git
  app/             # Small aggregated files the dashboard reads, tracked in git
docs/              # Data dictionary, manifest, audit files, spec, objectives
scripts/           # Data-building scripts
pages/             # Streamlit pages (empty for now)
notebooks/         # Chapter 8 statistics (empty for now)
app.py             # Minimal Streamlit stub: page title and placeholder line
requirements.txt   # Project dependencies
README.md          # Project documentation
```

## Project rules
1. **Libraries:** `pandas`, `numpy`, and `scipy` for all data work and statistics. NO machine learning of any kind (no scikit-learn, no clustering, no PCA, no predictive models).
2. **Visualizations:** Dashboard charts use Plotly only. Notebook figures (Chapter 8) use Matplotlib and Seaborn only.
3. **Data Handling:** Files of 50 MB or larger must never be loaded whole: use pandas with `usecols` and `chunksize`.

## Where to put data
Drop all files into `data/incoming/`, then run the sorting step.
