# Document Layout Understanding

Streamlit dashboard and modular pipeline for invoice, receipt, and form understanding.

## About

This project implements an end-to-end document layout understanding prototype for business documents such as invoices, receipts, forms, bills, purchase orders, and tax/payment records. It supports document upload, PDF/image conversion, preprocessing, OCR with bounding boxes, layout region detection, key-value extraction, line-item extraction, validation, manual correction, persistent search storage, and structured exports to JSON, CSV, and Excel.

The system is designed as a practical dashboard first, with modular pipeline code under `src/` so OCR engines, layout detectors, and trained key-information extraction models can be swapped in as they become available. The local dataset folder contains FUNSD form-understanding samples plus generated invoice/receipt/form starter documents for dashboard testing.

## Quick Start

```bash
/home/ather/anaconda3/bin/conda run -n workenv streamlit run app.py
```

The dataset is already saved under `dataset/`: FUNSD is in `dataset/funsd/`, and starter invoice/receipt/form samples are in `dataset/demo_business_docs/`.

## Notes

- Tesseract OCR is optional at runtime. If the `tesseract` binary and Python wrapper are installed, uploaded PDFs/images can use OCR automatically.
- FUNSD and demo samples include annotations, so the dashboard can exercise layout detection, key-value extraction, correction, validation, storage, and export even without a local OCR binary.
- Processed results are stored in `storage/documents.db`, with JSON/image artifacts under `storage/processed/`.

## Project Layout

```text
app.py                    Streamlit dashboard
src/                      Pipeline modules
dataset/                  Downloaded and generated samples
storage/                  Processed document database and artifacts
exports/                  Optional exported files
```
