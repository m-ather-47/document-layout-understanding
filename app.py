from __future__ import annotations

from dataclasses import replace
from pathlib import Path

import pandas as pd
import streamlit as st

from src.config import ensure_project_dirs
from src.dataset import (
    DatasetSample,
    dataset_status,
    discover_samples,
    load_sample_image,
    load_sample_payload,
)
from src.document_io import load_pages_from_bytes
from src.export import fields_to_csv_bytes, line_items_to_csv_bytes, result_to_excel_bytes, result_to_json_bytes
from src.models import DocumentResult, FieldValue
from src.ocr import tesseract_available
from src.processor import process_document
from src.storage import load_result, save_result, search_results
from src.validation import validate_extraction
from src.visualization import draw_layout, draw_ocr


st.set_page_config(page_title="Document Layout Understanding", page_icon="DLU", layout="wide")
ensure_project_dirs()


def main() -> None:
    st.markdown(
        """
        <style>
        .block-container {padding-top: 1.5rem; padding-bottom: 2rem;}
        [data-testid="stMetricValue"] {font-size: 1.4rem;}
        .small-muted {color: #64748b; font-size: .86rem;}
        </style>
        """,
        unsafe_allow_html=True,
    )

    st.title("Document Layout Understanding")
    process_tab, dataset_tab, archive_tab = st.tabs(["Process", "Dataset", "Archive"])

    with process_tab:
        render_process_tab()
    with dataset_tab:
        render_dataset_tab()
    with archive_tab:
        render_archive_tab()


def render_process_tab() -> None:
    samples = discover_samples()

    with st.sidebar:
        st.header("Input")
        source = st.radio("Source", ["Dataset sample", "Upload document"], horizontal=False)
        autocontrast = st.checkbox("Autocontrast", value=True)
        denoise = st.checkbox("Denoise", value=False)
        deskew = st.checkbox("Deskew", value=False)
        engine_options = ["auto", "dataset", "tesseract"]
        ocr_engine = st.selectbox("OCR engine", engine_options, index=0)
        if tesseract_available():
            st.caption("Tesseract OCR is available.")
        else:
            st.caption("Tesseract OCR is not installed; annotated samples and manual text still work.")

    sample: DatasetSample | None = None
    uploaded_file = None
    manual_text = ""
    file_name = ""
    pages = []
    sample_payload = None

    if source == "Dataset sample":
        if not samples:
            st.warning("No dataset samples found. Run `python3 scripts/download_dataset.py`.")
            return
        labels = [f"{sample.dataset} / {sample.sample_id} ({sample.document_type})" for sample in samples]
        selected = st.selectbox("Sample", labels)
        sample = samples[labels.index(selected)]
        sample_payload = load_sample_payload(sample)
        pages = [load_sample_image(sample)]
        file_name = sample.image_path.name
    else:
        uploaded_file = st.file_uploader("Upload PDF or image", type=["pdf", "png", "jpg", "jpeg", "tif", "tiff", "bmp", "webp"])
        manual_text = st.text_area("Manual OCR text", height=140, placeholder="Optional fallback text when no OCR engine is installed.")
        if uploaded_file:
            file_name = uploaded_file.name
            pages = load_pages_from_bytes(uploaded_file.name, uploaded_file.getvalue())

    run = st.button("Run pipeline", type="primary", disabled=not pages)
    if run:
        result, preview = process_document(
            file_name=file_name,
            pages=pages,
            ocr_engine=ocr_engine,
            preprocess_options={"autocontrast": autocontrast, "denoise": denoise, "deskew": deskew},
            sample_payload=sample_payload,
            manual_text=manual_text,
        )
        st.session_state["result"] = result
        st.session_state["preview"] = preview

    result = st.session_state.get("result")
    preview = st.session_state.get("preview")
    if result and preview:
        render_result(result, preview)
    else:
        st.info("Choose a dataset sample or upload a document, then run the pipeline.")


def render_result(result: DocumentResult, preview) -> None:
    st.divider()
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Type", result.document_type)
    m2.metric("Confidence", f"{result.classification_confidence:.2f}")
    m3.metric("OCR tokens", len(result.ocr_tokens))
    m4.metric("Layout boxes", len(result.layout_elements))
    st.caption(f"OCR source: {result.metadata.get('ocr_source', 'unknown')}")

    left, right = st.columns(2)
    with left:
        st.subheader("Layout")
        st.image(draw_layout(preview, result.layout_elements), use_container_width=True)
    with right:
        st.subheader("OCR")
        st.image(draw_ocr(preview, result.ocr_tokens), use_container_width=True)

    fields, line_items = render_correction_editors(result)
    corrected = replace(
        result,
        fields=fields,
        line_items=line_items,
        validation=validate_extraction(fields, line_items, document_type=result.document_type),
    )

    st.subheader("Validation")
    if corrected.validation:
        for issue in corrected.validation:
            message = f"{issue.field}: {issue.message}" if issue.field else issue.message
            if issue.level == "error":
                st.error(message)
            elif issue.level == "warning":
                st.warning(message)
            else:
                st.info(message)
    else:
        st.success("No validation issues found.")

    render_exports(corrected)
    with st.expander("Structured JSON", expanded=False):
        st.json(corrected.to_dict())

    if st.button("Store processed document"):
        save_result(corrected, preview_image=draw_layout(preview, corrected.layout_elements))
        st.success("Document stored in the archive.")


def render_correction_editors(result: DocumentResult) -> tuple[dict[str, FieldValue], list[dict]]:
    fields_col, items_col = st.columns([1, 1])
    with fields_col:
        st.subheader("Fields")
        field_rows = [
            {
                "field": field.name,
                "value": field.value,
                "confidence": float(field.confidence),
                "source": field.source,
            }
            for field in result.fields.values()
        ]
        edited_fields = st.data_editor(
            pd.DataFrame(field_rows, columns=["field", "value", "confidence", "source"]),
            num_rows="dynamic",
            use_container_width=True,
            key=f"fields_{result.document_id}",
        )
    with items_col:
        st.subheader("Line Items")
        edited_items = st.data_editor(
            pd.DataFrame(result.line_items),
            num_rows="dynamic",
            use_container_width=True,
            key=f"items_{result.document_id}",
        )

    fields: dict[str, FieldValue] = {}
    for row in edited_fields.to_dict("records"):
        name = str(row.get("field", "")).strip()
        if not name:
            continue
        fields[name] = FieldValue(
            name=name,
            value=str(row.get("value", "")).strip(),
            confidence=_safe_float(row.get("confidence"), default=0.5),
            source=str(row.get("source", "manual correction") or "manual correction"),
        )

    line_items = []
    for row in edited_items.to_dict("records"):
        cleaned = {key: value for key, value in row.items() if pd.notna(value) and str(value).strip() != ""}
        if cleaned:
            line_items.append(cleaned)
    return fields, line_items


def render_exports(result: DocumentResult) -> None:
    st.subheader("Export")
    c1, c2, c3, c4 = st.columns(4)
    stem = Path(result.file_name).stem or result.document_id
    c1.download_button(
        "JSON",
        result_to_json_bytes(result),
        file_name=f"{stem}_result.json",
        mime="application/json",
        use_container_width=True,
    )
    c2.download_button(
        "Fields CSV",
        fields_to_csv_bytes(result),
        file_name=f"{stem}_fields.csv",
        mime="text/csv",
        use_container_width=True,
    )
    c3.download_button(
        "Items CSV",
        line_items_to_csv_bytes(result),
        file_name=f"{stem}_line_items.csv",
        mime="text/csv",
        use_container_width=True,
    )
    c4.download_button(
        "Excel",
        result_to_excel_bytes(result),
        file_name=f"{stem}_result.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        use_container_width=True,
    )


def render_dataset_tab() -> None:
    status = dataset_status()
    c1, c2, c3 = st.columns(3)
    c1.metric("FUNSD samples", status["funsd_samples"])
    c2.metric("Demo samples", status["demo_samples"])
    c3.metric("Total samples", status["total_samples"])

    samples = discover_samples()
    if samples:
        st.dataframe(
            pd.DataFrame(
                [
                    {
                        "dataset": sample.dataset,
                        "sample_id": sample.sample_id,
                        "document_type": sample.document_type,
                        "image": str(sample.image_path),
                    }
                    for sample in samples
                ]
            ),
            use_container_width=True,
            hide_index=True,
        )
    else:
        st.warning("Dataset folder is empty. Run `python3 scripts/download_dataset.py`.")


def render_archive_tab() -> None:
    q_col, t_col = st.columns([2, 1])
    query = q_col.text_input("Search")
    doc_type = t_col.selectbox("Type", ["all", "invoice", "receipt", "form", "unknown"])
    rows = search_results(query=query, document_type=doc_type)
    if not rows:
        st.info("No processed documents found.")
        return

    st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)
    selected_id = st.selectbox("Open document", [row["id"] for row in rows], format_func=lambda value: _record_label(value, rows))
    payload = load_result(selected_id)
    if payload:
        st.json(payload)


def _record_label(document_id: str, rows: list[dict]) -> str:
    for row in rows:
        if row["id"] == document_id:
            return f"{row['file_name']} - {row['document_type']} - {row['created_at']}"
    return document_id


def _safe_float(value, *, default: float) -> float:
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


if __name__ == "__main__":
    main()
