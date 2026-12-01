# MoodLens 2.0 — Text Sentiment Studio

**Project 116 | Python for Good**

MoodLens 2.0 is an educational Python application that analyses written reviews and classifies them as Positive, Negative or Neutral.

## What's new in 2.0
- Modern responsive Streamlit interface with gradient styling and subtle animation.
- Explainable sentiment engine with positive/negative vocabulary, nearby negation, intensifiers, diminishers and contrast handling.
- Review library with keyword search, sentiment filtering and CSV export.
- Dashboard metrics and Matplotlib charts.
- Batch analysis: upload a CSV with a `text` column and download analysed results.
- CSV and JSON persistence for saved reviews.
- Input validation and clearer error messages.
- Scoring evidence so users can explain why a label was produced.

## Requirements
- Python 3.10 or newer
- Internet connection for the first package installation; Google Fonts are optional.

## Run on Windows
1. Extract the ZIP.
2. Open the `MoodLens_2_0` folder.
3. Click the File Explorer address bar, type `cmd`, and press Enter.
4. Run:

```bash
py -m pip install -r requirements.txt
py -m streamlit run app.py
```

If `py` does not work, try `python` instead.

The app usually opens at `http://localhost:8501`.

## Batch CSV format
Create a CSV file with a column heading named `text`, for example:

| text |
|---|
| I love the design and the service is excellent |
| The delivery was slow and disappointing |
| The package arrived this morning |

Upload it in **Batch Analysis**.

## Project structure
```text
MoodLens_2_0/
├── app.py
├── sentiment.py
├── storage.py
├── reports.py
├── requirements.txt
├── README.md
└── data/
    ├── reviews.csv
    └── reviews.json
```

## How the analysis works
MoodLens uses an explainable, rule-based word-scoring approach. Positive vocabulary contributes positive points and negative vocabulary contributes negative points. Nearby negation can reverse a word's polarity; intensifiers and diminishers adjust its weight; contrast words give the clause after the contrast slightly more influence.

This is not a trained machine-learning model. The displayed confidence is a heuristic estimate, not a calibrated probability. The system may not understand sarcasm, complex context, misspellings, or words outside its vocabulary.

## Demonstration checklist
1. Open the dashboard and explain the four summary metrics.
2. Analyse a positive example and show the evidence words.
3. Analyse a negated example such as “This is not good”.
4. Save a review and show it in Review Library.
5. Search by keyword and apply a sentiment filter.
6. Open Insights and explain both charts.
7. Upload a CSV with a `text` column in Batch Analysis.
8. Download the batch result and CSV/JSON exports.

## Academic note
The application is intended for learning and demonstration. The analyser is transparent and explainable, but it should not be described as a fully intelligent or human-level AI sentiment model.
