# AI Supplier Payment Checker

**Sriram Elumalai** · B.E. Computer Science and Engineering, Class of 2027  
Sathyabama Institute of Science and Technology · [LinkedIn](https://www.linkedin.com/in/sriram0411/) · [GitHub](https://github.com/SRIRAMVS)

How much has a company owed its suppliers for a year or more? This Python app reads a scanned trade payables table, checks the totals and shows the calculation in rupees beside the original page.

[Try the total check in your browser](https://sriramvs.github.io/SRIRAMVS/#supplier) · [See a calculation](docs/demo.png) · [See a failed check](docs/review.png) · [Open the sample PDF](samples/supplier-dues.pdf) · [Run locally](#run-locally) · [Explore the tests](tests/test_checker.py)

## A worked example

In this fictional filing, the company owes **₹16,50,000** in the three oldest groups in March 2025, up from **₹1,34,000** in March 2024. The small heading “Amounts in lakhs” changes how every number on the page should be read.

![The app shows both reporting dates, rupee figures and calculations alongside the scanned supplier table.](docs/demo.png)

| Time outstanding | 31 Mar 2024 (lakhs) | 31 Mar 2025 (lakhs) |
| --- | ---: | ---: |
| 1 to 2 years | 0.94 | 15.05 |
| 2 to 3 years | 0.30 | 1.20 |
| More than 3 years | 0.10 | 0.25 |
| **Total in rupees** | **₹1,34,000** | **₹16,50,000** |

For 2025, the app checks that all four rows add up to the printed total of 36.50 lakhs. It then excludes the 20.00 lakhs outstanding for less than a year and converts the remaining amount into rupees.

```text
(15.05 + 1.20 + 0.25) × 1,00,000 = ₹16,50,000
```

**What happens if the scan says 36.51?** The figures differ by ₹1,000. The app identifies the affected date, withholds the answer and keeps the source visible for review.

<details>
<summary>View the mismatch in the running app</summary>

![Review required for March 2025 because the four rows add to 36.50 and the source total reads 36.51.](docs/review.png)

</details>

## How it works

| Step | Implementation | Why it matters |
| --- | --- | --- |
| Read a page | [PyMuPDF and Tesseract OCR](checker.py) render and read the selected page locally. | The source can be a scan without searchable text. |
| Identify the columns | Python pairs each column with its reporting date before sorting. | Reversing the year columns preserves the correct amounts. |
| Check the numbers | Python's `Decimal` checks both totals and converts rupees, thousands, lakhs or crores. | A missing unit or mismatched total triggers manual review. |
| Cross-check with AI | An optional LLM extracts the unit, both dates and ten figures as JSON from the OCR text. | A disagreement hides the answer until the user explicitly returns to the local check. |
| Show the evidence | [Streamlit](app.py) displays the scan, OCR text and arithmetic together. | A reviewer can trace a number back to the source. |

The local calculation works without a model or API key. Both extraction methods share the OCR output, so an error in that text can affect both.

## Run locally

Use **Python 3.12** and **Tesseract OCR with English language data**. [Download the source ZIP](https://github.com/SRIRAMVS/supplier-payment-checker/archive/refs/heads/main.zip) and extract it, or clone the repository.

```bash
git clone https://github.com/SRIRAMVS/supplier-payment-checker.git
cd supplier-payment-checker
```

**Windows** · Install [Tesseract](https://tesseract-ocr.github.io/tessdoc/Installation.html) and double-click **Run on Windows.bat**. The launcher creates a Python environment and installs the packages. Alternatively, use PowerShell in the project folder.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
.\.venv\Scripts\python -m streamlit run app.py
```

If Windows cannot find Tesseract, set `TESSERACT_CMD` to the full path of `tesseract.exe`.

**Linux or macOS** · Install `tesseract-ocr` and `tesseract-ocr-eng` on Ubuntu, or run `brew install tesseract` on macOS.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Open [localhost:8501](http://localhost:8501). Start with **Example · Lakhs**, switch to **Incorrect total**, then try **Upload PDF** with a supported file up to 15 MB.

## Test coverage

**9 automated tests passed** with Python 3.12 and Tesseract 5.5 on Linux. The [test suite](tests/test_checker.py) runs real OCR on the five fictional scans below. It also checks other units, ambiguous inputs, invalid files and simulated model responses. A live model call remains unverified.

| Test document | Expected behaviour |
| --- | --- |
| [Standard schedule](samples/supplier-dues.pdf) | Show ₹1,34,000 for 2024 and ₹16,50,000 for 2025. |
| [Reversed dates in crores](samples/reversed-crores.pdf) | Show ₹1,34,00,000 for 2024 and ₹16,50,00,000 for 2025. |
| [Incorrect total](samples/incorrect-total.pdf) | Flag the March 2025 discrepancy. |
| [Missing unit](samples/missing-unit.pdf) | Withhold the result because the scale is unknown. |
| [Missing dates](samples/missing-heading.pdf) | Withhold the result because the columns cannot be dated. |

Run the following command in the activated environment. On Windows, replace `python` with `.\.venv\Scripts\python`. To recreate the sample scans, run [the generator](samples/generate.py) with Python.

```bash
python -m unittest discover -s tests -v
```

<details>
<summary>Configure the optional AI check</summary>

Set these environment variables before starting Streamlit.

| Variable | Purpose |
| --- | --- |
| `LLM_API_KEY` | API key for the hosted model. Keep it outside the repository. |
| `LLM_BASE_URL` | Defaults to `https://api.openai.com/v1`. A compatible local endpoint such as `http://127.0.0.1:11434/v1` can run without a key. |
| `LLM_MODEL` | Defaults to `gpt-4o-mini`. For a local server, supply the installed model name. |

The endpoint must support Chat Completions with JSON output. In **Optional AI cross-check**, select **Check with model** to send the selected page's OCR text to the configured provider. Hosted calls may incur charges. Try the sample first and only share documents you have permission to send.

</details>

## Scope and limits

This prototype expects a single English table on the selected page with two dates on one line, an explicit unit, four ageing rows, nonnegative amounts and a printed total. Complex multi-page schedules, rotated scans, rounded totals and dashes for zero may need manual review.

The one-to-two-year group includes the one-year boundary. A filing shows how long amounts have been outstanding. Establishing whether a payment was late also requires the supplier's payment terms.
