# Zippto Night Owl: are late-night orders making or losing money?

## Run
Put the dataset CSVs and `cost_sheet.json` in `data/raw/`, then:

    pip install -r requirements.txt
    python src/build.py
    python src/experiment.py
    python src/extras.py
    pip install reportlab
    python src/make_pdfs.py

## Outputs
- `report/answers.md`: the 12 answers with queries
- `report/data_quality.md`: cleaning steps and row counts
- `report/margin_city.csv`, `report/margin_hour_band.csv`: unit economics
- `report/experiment.md`: experiment readout
- `report/ai_log.md`: AI judgment

## Judgement calls
- De-duplication runs after IST conversion, on (order_id, status).
- Refunds (stamped 6 h after the order) are attributed to the original order's time and city.
- Headline margin follows the cost sheet definition of net revenue, which does not deduct refunds. `margin_city.csv` also shows margin after deducting the full refund.
- Night store cost: 16 night-enabled stores x 56 nights x Rs 2,300.

## Submission links
- Live dashboard: https://zippto-night-owl-jqjgw8m84hql5rpdztsi4g.streamlit.app/
- Report: report/Zippto_report.pdf
- CFO memo: report/CFO_memo.pdf
