# AI Supplier Payment Checker

How much did a company owe suppliers for more than one year? This Streamlit app reads a scanned trade payables table, checks the printed totals and shows the rupee calculation next to the source page. It runs locally with Python and Tesseract. A second, optional extraction uses a language model.

![Side-by-side payment calculation and fictional scanned source](docs/demo.png)

## Try it locally

Use Python 3.12 and Tesseract with English data. On Windows, install Tesseract OCR, then double-click **Run on Windows.bat** after extracting the ZIP. The launcher creates a local Python environment and installs the dependencies. Alternatively, run the commands below from the project folder in PowerShell.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
.\.venv\Scripts\python -m streamlit run app.py
```

If Tesseract is outside PATH and the default Windows folder, set `TESSERACT_CMD` to its full executable path before starting Streamlit. On Ubuntu install `tesseract-ocr` and `tesseract-ocr-eng`. On macOS use `brew install tesseract`. Then run these commands on Linux or macOS.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Open http://localhost:8501. The first example works without an API key. Select a different case or upload a PDF up to 15 MB and pick the relevant page.

## Check the examples by hand

The five PDFs in `samples/` are fictional, image-only test cases. Run `python samples/generate.py` to regenerate them.

| Sample | Expected result |
| --- | --- |
| supplier-dues.pdf | 2024 ₹1,34,000 and 2025 ₹16,50,000 |
| reversed-crores.pdf | 2024 ₹1,34,00,000 and 2025 ₹16,50,00,000 despite the reversed columns |
| incorrect-total.pdf | Review the printed total for 2025 |
| missing-unit.pdf | Review the missing unit |
| missing-heading.pdf | Review the missing reporting dates |

For March 2025 the four rows sum to 36.50 lakhs. Exclude the 20.00 lakhs under one year. The remaining three rows give (15.05 + 1.20 + 0.25) × 100,000 = **₹16,50,000**. The schedule groups one to two years together, so the exact one-year boundary cannot be separated. These are outstanding amounts. Payment terms and contractual overdue status cannot be inferred from these buckets alone.

## Design

1. PyMuPDF renders the selected page. Tesseract reads it locally as an image.
2. The parser identifies the unit, the reporting dates and five labelled rows. It associates each amount with its column date before sorting.
3. Python Decimal arithmetic compares each printed total to its four rows. Missing or ambiguous evidence triggers review.
4. The optional AI check extracts the dates, unit and all ten values from the same OCR text. A disagreement hides the result until the user explicitly returns to local mode.

### Optional model setup

Supply `LLM_API_KEY` in the environment before running the app. The default endpoint is https://api.openai.com/v1 with model `gpt-4o-mini`. Override `LLM_BASE_URL` and `LLM_MODEL` for a compatible Chat Completions endpoint supporting JSON mode. For a local server use a URL such as http://127.0.0.1:11434/v1 with your installed model name. Keep keys outside the repository.

Open **Optional AI cross-check** and click **Check with model**. Only this action sends OCR text to the configured model, which may charge for usage. Use the fictional samples first. Do not send private documents without authorization. Both checks share the same OCR text and can miss the same recognition error.

### Testing and limits

From the activated virtual environment run `python -m unittest discover -s tests -v`. On Windows use `.\.venv\Scripts\python -m unittest discover -s tests -v`. Tests exercise actual OCR on all five examples. Model responses are mocked for reproducible agreement, mismatch and malformed-output tests. Verify the optional integration with a live model separately.

This prototype supports a single English schedule with two full dates on one line, explicit units, nonnegative amounts, four ageing rows and a total. It expects the layout shown in the examples. Multiple categories, multi-page tables, poor scans, rotated pages, dashes for zero and rounded totals may require manual review. Always compare the figures with the scan. Matching totals alone cannot establish accuracy.
