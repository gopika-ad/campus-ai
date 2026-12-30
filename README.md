# Campus AI: on-device syllabus assistant

Asks questions of the KTU B.Tech AI and Data Science syllabus, fully on a laptop, and shows the pages it used.

## Run it
1. Install Git, Python 3.10+ and Ollama (https://ollama.com/download).
2. Get the project and open its folder:
```
git clone https://github.com/gopika-ad/campus-ai.git
cd campus-ai
```
3. In this folder:
```
ollama pull qwen2.5:1.5b
ollama pull nomic-embed-text
python -m pip install -r requirements.txt
python -m streamlit run app.py
```
Internet is needed only for the downloads above.
The search index is included. To rebuild it after changing the PDF, run `python rag.py`.

The document is `data/syllabus.pdf` (KTU B.Tech AI and Data Science syllabus).

## Evaluate
The questions and answers are in `eval/`.
```
python evaluate.py dense     # before
python evaluate.py hybrid    # after (the one change: retrieval method)
python report.py             # after filling the verdict columns
```
Running `evaluate.py` again overwrites the marked results.

## Results (25 questions, qwen2.5:1.5b)
| Run | Accuracy | Avg time (s) | Peak memory (MB) | Made up |
|---|---|---|---|---|
| dense (before) | 18/25 (72%) | 4.60 | 1567 | 1/25 |
| hybrid (after) | 16/25 (64%) | 4.87 | 1572 | 0/25 |

"Made up" means the answer states a fact the document does not support. "Wrong" means an incorrect or incomplete answer without that.

Adding keyword search did not help: hybrid scored lower. With only 25 questions, this small gap may not hold on other questions. Both runs refused all five questions whose answers are not in the document.

## Three worst failures and fixes
1. Q12 (dense): said DBMS Lab has 0 credits; it has 2. A made-up fact. Fix: expand short forms such as DBMS and check numbers against the passage.
2. Q3 (dense): said DBMS has 182 credits; it has 4. The passages used did not include the semester table. Fix: keep course name, code and credits together as one record.
3. Q10 (both): gave the pass mark (25) instead of the test marks (50). Fix: try a larger model or a re-ranking step.

## University scoring (`python university/score.py`)
Total out of 100:
- Academic strength (40): NIRF 2025 University score, scaled to the top private score.
- Tech focus (25): how central engineering/computing is (1, 0.6, 0.3). Our judgement.
- Placement (15): % placed.
- Salary (10): median salary, capped at 20 lakh.
- Sensitive data (10): medical/dental data makes on-device AI more valuable. Our judgement.

Limits: NIRF figures are self-reported and taken from a third-party copy (dishastars.com); spot-check them at nirfindia.org. Thapar's listed salary looked wrong, so 7.5 lakh was assumed. None of this measures actual AI infrastructure.

### Why the top five
1. KIIT (90.7): full tech and medical-data points and 97% placed.
2. SRM IST (89.4): strong NIRF score, full tech and data points, 91% placed; lower median salary.
3. BITS Pilani (86.0): high NIRF score and salary; no medical-data points.
4. Amrita (85.9): strong score, tech and medical data; lower placement (58%).
5. Siksha 'O' Anusandhan (77.9): 90% placed and medical data; only 0.2 ahead of MAHE, so treat them as tied.
