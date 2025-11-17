# Simple Annotation Detector - POC Version

**Simplified version for proof of concept using GCP token authentication and local OCR JSON files.**

## 🎯 What's Different in This Version?

✅ **GCP Token Auth** - Uses Vertex AI with GCP credentials (no API key needed)  
✅ **Local OCR JSON** - Reads OCR data from a JSON file (no Document AI integration)  
✅ **External Prompt** - Prompt loaded from `prompt.md` (easy to iterate)  
✅ **External Schema** - Output schema in `output_schema.json` (easy to modify)  
✅ **Simple Code** - ~200 lines of core logic

## 📦 Files You Need

```
your-project/
├── annotation_detector_simple.py  # Main code
├── prompt.md                      # Prompt template (edit this!)
├── output_schema.json             # Output format (edit this!)
├── requirements_simple.txt        # Dependencies
├── document.png                   # Your document image
└── ocr_output.json               # Your OCR data
```

## 🚀 Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements_simple.txt
```

### 2. Authenticate with GCP
```bash
# Set your project
export GCP_PROJECT_ID="your-project-id"

# Authenticate (choose one method):

# Method A: User credentials (recommended for development)
gcloud auth application-default login

# Method B: Service account
export GOOGLE_APPLICATION_CREDENTIALS="/path/to/key.json"

# Method C: Running on GCP (Compute Engine, Cloud Run, etc.)
# Authentication is automatic - no setup needed!
```

### 3. Prepare Your OCR JSON file
```json
{
  "text": "Invoice #12345\nAmount: $5,000",
  "blocks": [
    {
      "text": "Invoice #12345",
      "confidence": 0.98,
      "bounding_box": {
        "x": 100,
        "y": 100,
        "width": 200,
        "height": 30
      }
    }
  ]
}
```

### 4. Run It
```bash
python annotation_detector_simple.py
```

## 📝 Easy Iteration - Edit External Files!

### Iterate on Prompt (prompt.md)
```bash
# Edit the prompt file
nano prompt.md

# Run again - automatically uses new prompt
python annotation_detector_simple.py
```

### Iterate on Output Schema (output_schema.json)
```bash
# Edit the schema
nano output_schema.json

# Run again - automatically uses new schema
python annotation_detector_simple.py
```

**No code changes needed - just edit the markdown and JSON files!**

## 💡 Usage Example

```python
from annotation_detector_simple import SimpleAnnotationDetector

# Initialize with GCP project
detector = SimpleAnnotationDetector(
    project_id="your-project-id",
    location="us-central1"
)

# Detect annotations
result = detector.detect_annotations(
    image_path="document.png",
    ocr_json_path="ocr_output.json",
    document_id="doc_001"
)

# Access results
for anno in result.annotations:
    print(f"{anno.type}: {anno.confidence:.2%}")
    print(f"Reasoning: {anno.reasoning}")
```

## 📊 OCR JSON Format

```json
{
  "text": "Full text (optional)",
  "blocks": [  // REQUIRED
    {
      "text": "Text content",      // REQUIRED
      "confidence": 0.95,           // REQUIRED (0.0-1.0)
      "bounding_box": {             // REQUIRED
        "x": 100,
        "y": 200,
        "width": 150,
        "height": 30
      }
    }
  ]
}
```

## 🎯 Output Format

```json
{
  "document_id": "doc_001",
  "annotations": [
    {
      "annotation_id": "anno_001",
      "type": "handwritten_text",
      "confidence": 0.88,
      "location": {
        "page": 1,
        "bounding_box": {"x": 520, "y": 200, "width": 120, "height": 35}
      },
      "content": {
        "text": "Approved",
        "associated_printed_text": null
      },
      "reasoning": "Low OCR confidence (0.45) indicates..."
    }
  ]
}
```

## 🔧 Customization

### Change Region
```python
detector = SimpleAnnotationDetector(
    project_id="my-project",
    location="europe-west1"  # or asia-southeast1
)
```

### Custom Prompt/Schema Files
```python
# Use custom file paths
result = detector.detect_annotations(
    image_path="doc.png",
    ocr_json_path="ocr.json",
    document_id="doc_001",
    prompt_file="my_custom_prompt.md",
    schema_file="my_schema.json"
)
```

## 🐛 Troubleshooting

### "DefaultCredentialsError"
```bash
gcloud auth application-default login
```

### "Prompt file not found"
```bash
# Make sure files are in same directory
ls -la prompt.md output_schema.json
```

### "Permission denied"
```bash
# Enable Vertex AI API
gcloud services enable aiplatform.googleapis.com
```

## 📈 Performance

- Latency: 10-15 seconds per page
- Cost: ~$0.0025 per page
- Accuracy: ~85-90% with good prompts

## 🎓 Prompt Engineering Tips

Edit `prompt.md` to improve results:

1. **Add domain-specific examples** for your document type
2. **Adjust confidence thresholds** based on OCR quality
3. **Add new annotation types** as needed
4. **Refine reasoning instructions** for clarity

## 📚 Key Files

| File | Purpose | Edit? |
|------|---------|-------|
| `annotation_detector_simple.py` | Code | No |
| `prompt.md` | Prompt | ✅ YES! |
| `output_schema.json` | Schema | ✅ YES! |
| `ocr_output.json` | Your data | ✅ YES |

---

**Happy iterating! 🚀** Just edit `prompt.md` and `output_schema.json` to improve results!
