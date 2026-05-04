# U.S. Labor Market Dashboard with Healthcare Focus

This project is for Econ 8320 - Tools for Data Analysis. It uses the Bureau of Labor Statistics API to collect U.S. labor market data and displays the data in an interactive Streamlit dashboard.

## Project Focus

The dashboard focuses on general U.S. labor market conditions and connects them to healthcare workforce trends. It includes:

- Unemployment rate
- Labor force participation rate
- Total nonfarm employment
- Average hourly earnings
- Healthcare employment

## Folder Structure

```text
us-labor-healthcare-dashboard/
├── app.py
├── requirements.txt
├── README.md
├── data/
│   └── bls_labor_data.csv
├── scripts/
│   └── collect_bls_data.py
└── .github/
    └── workflows/
        └── update_data.yml
```

## How to Run Locally

### 1. Install packages

```bash
pip install -r requirements.txt
```

### 2. Collect BLS data

```bash
python scripts/collect_bls_data.py
```

This will create or update:

```text
data/bls_labor_data.csv
```

### 3. Run the dashboard

```bash
streamlit run app.py
```

## GitHub Action

The workflow file in `.github/workflows/update_data.yml` runs once per month and updates the CSV file after new BLS data is released.

You can also run it manually from GitHub by going to:

```text
Actions → Update BLS Data → Run workflow
```

## Deployment

Deploy the dashboard using Streamlit Community Cloud:

1. Push this project to GitHub.
2. Go to Streamlit Community Cloud.
3. Connect your GitHub account.
4. Choose this repository.
5. Set the main file path as `app.py`.
6. Deploy.

## Final Submission Items

- GitHub repository link
- Streamlit dashboard link
- YouTube presentation link
- Presentation materials
- 2–5 page write-up
