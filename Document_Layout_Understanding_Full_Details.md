**Document Layout Understanding System for Invoices, Receipts, and Forms**  
**1. Goal**  
Build a comprehensive AI-based document understanding system that can read scanned/PDF business documents, including:  
- Invoices  
- Receipts  
- Forms  
- Bills  
- Purchase Orders  
- Tax/payment documents  
The system should detect document layout, extract text, identify key fields, understand tables/line-items, extract key-value pairs, and export the result in structured formats such as JSON, CSV, or Excel. Additionally, the system should support manual correction through a dashboard and validate extracted data against rules.  
![](data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAnEAAAACCAYAAAA3pIp+AAAABmJLR0QA/wD/AP+gvaeTAAAACXBIWXMAAA7EAAAOxAGVKw4bAAAANElEQVR4nO3OQQmAABRAsSdYxKa/jL0MIR7FCt5E2BJsmZmt2gMA4C+Otbqr8+sJAACvXQ85SAYUQNBTfQAAAABJRU5ErkJggg==)  
**2. Main Tasks**  
| | | |  
|-|-|-|  
| **Task** | **Description** | **Example Output** |   
| Document Classification | Identify document type automatically | Invoice, Receipt, Form, Purchase Order |   
| OCR Text Detection | Detect and read text from scanned/PDF images | Vendor name, Invoice number, Total amount |   
| Layout Detection | Detect structural regions of the document | Header, Footer, Table, Paragraph, Logo |   
| Key-Value Extraction | Extract important fields | Invoice number, Invoice date, Total, Tax |   
| Line Item Extraction | Extract table rows with items | Product, Quantity, Price, Subtotal |   
| Form Understanding | Detect form fields, checkboxes, and labels | Name: Ali, Date: 12-05-2026 |   
| Structured Export | Convert document into machine-readable formats | JSON, CSV, Excel, HTML |   
   
![](data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAnEAAAACCAYAAAA3pIp+AAAABmJLR0QA/wD/AP+gvaeTAAAACXBIWXMAAA7EAAAOxAGVKw4bAAAANUlEQVR4nO3OMQ2AABAAsSNhwgJWEPcbJpnRgQU2QtIq6DIze3UGAMBf3Gu1VcfXEwAAXrseaIkEMIPgIvAAAAAASUVORK5CYII=)  
**3. Recommended Datasets**  
| | | |  
|-|-|-|  
| **Dataset** | **Best For** | **Why Use It** |   
| **DocILE** | Invoices, Orders, Business Documents | Best for invoice understanding, supports key information localization and line-item recognition. Contains 6.7k annotated business documents and synthetic documents for pretraining. ([arxiv.org)](https://arxiv.org/abs/2302.05658?utm_source=chatgpt.com "https://arxiv.org/abs/2302.05658?utm_source=chatgpt.com") |   
| **SROIE / ICDAR 2019 SROIE** | Scanned Receipts | For receipt OCR and key information extraction. Includes 1,000 scanned receipt images with text localization and key-value labels. ([arxiv.org)](https://arxiv.org/abs/2103.10213?utm_source=chatgpt.com "https://arxiv.org/abs/2103.10213?utm_source=chatgpt.com") |   
| **CORD** | Receipt Parsing | Contains Indonesian receipt images with bounding box annotations and semantic labels for parsing. ([github.com)](https://github.com/clovaai/cord?utm_source=chatgpt.com "https://github.com/clovaai/cord?utm_source=chatgpt.com") |   
| **WildReceipt** | Real-World Receipts | English receipts dataset with 26 categories, about 50,000 annotated text lines. Useful for OCR and key information extraction. ([paddlepaddle.github.io)](https://paddlepaddle.github.io/PaddleOCR/v2.9/en/datasets/kie_datasets.html?utm_source=chatgpt.com "https://paddlepaddle.github.io/PaddleOCR/v2.9/en/datasets/kie_datasets.html?utm_source=chatgpt.com") |   
| **FUNSD** | Forms and Key-Value Pairs | Annotated forms dataset with words, semantic entities, and relations. Contains 199 forms, 31,485 words, and 5,304 relations. ([guillaumejaume.github.io)](https://guillaumejaume.github.io/FUNSD/?utm_source=chatgpt.com "https://guillaumejaume.github.io/FUNSD/?utm_source=chatgpt.com") |   
| **XFUND** | Multilingual Forms | Multilingual key-value extraction dataset with labeled forms in 7 languages. ([github.com)](https://github.com/doc-analysis/XFUND?utm_source=chatgpt.com "https://github.com/doc-analysis/XFUND?utm_source=chatgpt.com") |   
| **RVL-CDIP** | Document Type Classification | Useful for classifying documents into forms, invoices, letters, memos, emails, etc. |   
| **DocLayNet** | General Layout Detection | Pretraining for layout detection with bounding boxes on scanned documents. |   
| **PubLayNet** | Scientific Article Layout | Not ideal for business documents, but useful if research paper layout detection is needed. |   
   
![](data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAnEAAAACCAYAAAA3pIp+AAAABmJLR0QA/wD/AP+gvaeTAAAACXBIWXMAAA7EAAAOxAGVKw4bAAAANUlEQVR4nO3OMQ2AABAAsSNBCUrfD6LYGNDAgAU2QtIq6DIzW7UHAMBfHGt1V+fXEwAAXrseHDAF/orRG+cAAAAASUVORK5CYII=)  
**4. Best Dataset Combination**  
| | |  
|-|-|  
| **Purpose** | **Recommended Dataset** |   
| Invoice Understanding | **DocILE** |   
| Receipt OCR & Key Extraction | **SROIE + CORD + WildReceipt** |   
| Form Key-Value Extraction | **FUNSD + XFUND** |   
| Document Type Classification | **RVL-CDIP** |   
| General Layout Pretraining | **DocLayNet** |   
   
![](data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAnEAAAACCAYAAAA3pIp+AAAABmJLR0QA/wD/AP+gvaeTAAAACXBIWXMAAA7EAAAOxAGVKw4bAAAANUlEQVR4nO3OYQ1AABSAwY9JoICqL4Z8Ikiggn9mu0twy8wc1RkAAH9xbdVa7V9PAAB47X4A9CgEJQFjJ/EAAAAASUVORK5CYII=)  
**5. Target Classes to Detect**  
**A. Layout Classes**  
- Header  
- Footer  
- Logo  
- Title  
- Paragraph/Text block  
- Table  
- Line-item table  
- Figure/Image  
- Signature  
- Stamp  
- Checkbox  
- Form field  
- Key-value pair  
- Barcode/QR code  
**B. Invoice Fields**  
- Vendor name & address  
- Customer name & address  
- Invoice number  
- Invoice date  
- Due date  
- Tax number  
- Subtotal  
- Tax amount  
- Discount  
- Total amount  
- Payment method  
- Bank/account details  
- Line items  
**C. Receipt Fields**  
- Store name & address  
- Receipt date & time  
- Items  
- Quantity & unit price  
- Total price & tax  
- Grand total  
- Payment method  
**D. Form Fields**  
- Field labels  
- Field values  
- Questions & answers  
- Checkboxes (selected/unselected)  
- Signature fields  
- Date fields  
- Section headers  
![](data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAnEAAAACCAYAAAA3pIp+AAAABmJLR0QA/wD/AP+gvaeTAAAACXBIWXMAAA7EAAAOxAGVKw4bAAAANUlEQVR4nO3OMQ2AABAAsSNhwgJuUPYDMpnRgQU2QtIq6DIze3UGAMBf3Gu1VcfXEwAAXrseaHEEM+cJoFcAAAAASUVORK5CYII=)  
**6. System Pipeline**  
**Step 1: Document Upload**  
Input formats: PDF, JPG, PNG, TIFF, Scanned image.  
**Step 2: Document Type Classification**  
Classify uploaded document into Invoice, Receipt, or Form.  
Models: ResNet, EfficientNet, ViT, LayoutLMv3, Donut classifier.  
Dataset: RVL-CDIP, custom invoice/receipt/form dataset.  
**Step 3: PDF to Image Conversion**  
Tools: pdf2image, PyMuPDF, poppler, OpenCV  
Output: page_1.png, page_2.png, …  
**Step 4: Image Preprocessing**  
- Resize & normalize  
- Deskew & denoise  
- Contrast enhancement  
- Shadow removal  
- Crop unnecessary margins  
Tools: OpenCV, PIL, scikit-image  
**Step 5: OCR Text Extraction**  
Engines: PaddleOCR, Tesseract, EasyOCR, Google Vision OCR, AWS Textract, Azure Form Recognizer, DocTR  
Output example:  
{  
   "text": "Invoice Number",  
   "bbox": [120, 80, 260, 110],  
   "confidence": 0.98  
 }  
   
**Step 6: Layout Detection**  
Models: YOLOv8/9/10, Faster R-CNN, Mask R-CNN, DETR/Layout-DETR, Detectron2  
Dataset: DocILE, DocLayNet, SROIE, FUNSD, Custom annotated invoices/forms  
Example output:  
{  
   "layout_elements": [  
     {"label": "header", "bbox": [0,0,1200,180], "confidence": 0.94},  
     {"label": "table", "bbox": [80,350,1100,850], "confidence": 0.91},  
     {"label": "footer", "bbox": [0,1450,1200,1600], "confidence": 0.89}  
   ]  
 }  
   
**Step 7: Key-Value Extraction**  
Models: LayoutLMv3, LayoutXLM, LiLT, Donut, Pix2Struct, LLM post-processing  
Example invoice extraction:  
{  
   "invoice_number": "INV-2026-105",  
   "invoice_date": "2026-06-07",  
   "vendor_name": "ABC Traders",  
   "customer_name": "XYZ Company",  
   "subtotal": "4500",  
   "tax": "500",  
   "total": "5000"  
 }  
   
**Step 8: Line Item / Table Extraction**  
Models: Table Transformer, CascadeTabNet, PaddleOCR Table Recognition, Camelot, Tabula, Custom YOLO table detector + OCR row grouping  
Example output:  
{  
   "line_items": [  
     {"description": "Printer Paper","quantity": 2,"unit_price": 500,"total": 1000},  
     {"description": "Ink Cartridge","quantity": 1,"unit_price": 3500,"total": 3500}  
   ]  
 }  
   
**Step 9: Post-Processing & Validation**  
- Validate totals, dates, tax, discount  
- Normalize dates and currencies  
- Remove OCR noise  
- Merge broken words  
- Correct field values  
**Step 10: Structured Export**  
Formats: JSON, CSV, Excel, XML, HTML, Database  
Example JSON:  
{  
   "document_type": "invoice",  
   "confidence": 0.96,  
   "vendor": {"name": "ABC Traders","address":"Main Market Lahore"},  
   "customer": {"name": "XYZ Company"},  
   "invoice": {"number":"INV-2026-105","date":"2026-06-07","due_date":"2026-06-20"},  
   "amounts": {"subtotal":4500,"tax":500,"discount":0,"total":5000},  
   "line_items":[{"item":"Printer Paper","quantity":2,"unit_price":500,"total":1000}]  
 }  
   
![](data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAnEAAAACCAYAAAA3pIp+AAAABmJLR0QA/wD/AP+gvaeTAAAACXBIWXMAAA7EAAAOxAGVKw4bAAAANUlEQVR4nO3OMQ2AABAAsSPBCUZfE2IYmVDBhAU2QtIq6DIzW7UHAMBfnGt1V8fXEwAAXrse/xcF7U7sx4wAAAAASUVORK5CYII=)  
**7. Recommended Model Architecture**  
PDF/Image Upload → Document Type Classification → Image Preprocessing → OCR with Bounding Boxes → Layout Detection → Key-Value Extraction → Table/Line Item Extraction → Post-Processing → JSON/CSV/Excel Export  
   
![](data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAnEAAAACCAYAAAA3pIp+AAAABmJLR0QA/wD/AP+gvaeTAAAACXBIWXMAAA7EAAAOxAGVKw4bAAAANElEQVR4nO3OMQ0AIAwAwZIgBKnVgjN8dGDBABMhuZt+/JaZIyJmAADwi9VP1NMNAABu1AaU3AUhiyfJeAAAAABJRU5ErkJggg==)  
**8. Annotation Format**  
**Layout Detection (COCO format)**  
{  
   "image_id": 1,  
   "category_id": 3,  
   "bbox": [100, 200, 400, 150],  
   "category": "table"  
 }  
   
**Key-Value Extraction (JSON)**  
{  
   "words":[{"text":"Total","bbox":[100,500,180,530],"label":"key"},{"text":"5000","bbox":[300,500,380,530],"label":"value"}],  
   "relations":[{"from":"Total","to":"5000","relation":"key-value"}]  
 }  
   
![](data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAnEAAAACCAYAAAA3pIp+AAAABmJLR0QA/wD/AP+gvaeTAAAACXBIWXMAAA7EAAAOxAGVKw4bAAAANklEQVR4nO3OMQ2AABAAsSNBACP6MMH6NpGACyywEZJWQZeZ2aszAAD+4l6rrTq+ngAA8Nr1AL+6BElk4wV6AAAAAElFTkSuQmCC)  
**9. Evaluation Metrics**  
| | |  
|-|-|  
| **Task** | **Metric** |   
| Document classification | Accuracy, F1-score |   
| OCR | Character Error Rate (CER), Word Error Rate (WER) |   
| Layout detection | mAP, IoU, Precision, Recall |   
| Key-value extraction | Entity-level F1-score |   
| Table extraction | Row/Column Accuracy, Cell F1-score |   
| Final JSON output | Field Accuracy |   
   
![](data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAnEAAAACCAYAAAA3pIp+AAAABmJLR0QA/wD/AP+gvaeTAAAACXBIWXMAAA7EAAAOxAGVKw4bAAAANUlEQVR4nO3OMQ2AABAAsSPBCj5fFys2mJHAjAU2QtIq6DIzW7UHAMBfnGt1V8fXEwAAXrsezp4F4CP8yfUAAAAASUVORK5CYII=)  
**10. Dashboard Features**  
- Upload PDF/Image  
- Preview original document  
- Show detected layout boxes and OCR text  
- Highlight extracted fields  
- Allow manual correction  
- Show structured JSON/CSV/Excel output  
- Store processed documents for search  
- Export/download results  
![](data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAnEAAAACCAYAAAA3pIp+AAAABmJLR0QA/wD/AP+gvaeTAAAACXBIWXMAAA7EAAAOxAGVKw4bAAAANElEQVR4nO3OMQ0AIAwAwZIgBKnVgjN8dGDBABMhuZt+/JaZIyJmAADwi9VP1NMNAABu1AaU3AUhiyfJeAAAAABJRU5ErkJggg==)  
**11. Final Recommended Approach**  
1. Use **DocILE** for invoice and business document understanding.  
2. Use **SROIE, CORD, WildReceipt** for receipt OCR and key information extraction.  
3. Use **FUNSD, XFUND** for form understanding and key-value extraction.  
4. Train a **document classifier** (Invoice / Receipt / Form).  
5. Use **PaddleOCR** for OCR and bounding boxes.  
6. Use **YOLOv8 / Faster R-CNN** for layout detection.  
7. Use **LayoutLMv3** for key-value extraction.  
8. Use **Table Transformer / PaddleOCR table recognition** for line items.  
9. Apply **post-processing rules** to validate totals, dates, and formats.  
10. Export final output as structured JSON, CSV, or Excel.  
11. Make a Streamlit Dashboard to Use this Complete System  
![](data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAnEAAAACCAYAAAA3pIp+AAAABmJLR0QA/wD/AP+gvaeTAAAACXBIWXMAAA7EAAAOxAGVKw4bAAAANUlEQVR4nO3OQQmAABRAsSd4NIGJjPWxpgGsYQVvImwJtszMXp0BAPAX91pt1fH1BACA164HhZwEOFrXVOsAAAAASUVORK5CYII=)  
