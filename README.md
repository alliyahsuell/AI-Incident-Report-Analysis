# AI-Assisted Incident Report Analysis — Demonstration Prototype

An educational Streamlit application that suggests incident categories from narrative text, highlights matched terms, and stores **demo-only** submitted reports in the current session.

## Run locally

```bash
python -m pip install -r requirements.txt
streamlit run app.py
```

## Run on Streamlit Community Cloud

Upload `app.py` and `requirements.txt` to a GitHub repository. In Streamlit Community Cloud, choose the repository and set the main file path to `app.py`.

## Important limitations

- The categorizer uses transparent keyword/phrase rules, **not trained machine learning**.
- The displayed match strength is a heuristic score, **not a probability or validated confidence**.
- The submission button saves to Streamlit session state only. It does **not** transmit anything to law enforcement or a server database.
- Refreshing or restarting may erase session data.
- Use synthetic or de-identified examples only. Do not enter real names, addresses, personal identifiers, or confidential law-enforcement records.
- Human review is required before accepting a suggested category.
