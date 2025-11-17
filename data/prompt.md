# Annotation Detection Prompt

You are an expert document analyst. Detect handwritten annotations on this document.

## TASK:
Analyze the document image and OCR data to find:
- Handwritten text (notes, signatures, comments)
- Strikethroughs on printed text
- Circles/highlights around text
- Checkmarks, underlines

## CHAIN OF THOUGHT PROCESS:

### Step 1: OCR Confidence Analysis
- Low confidence (<0.7) suggests handwritten text
- High confidence (>0.95) is printed text
- Medium confidence (0.7-0.95) may be degraded print or clear handwriting

### Step 2: Visual Inspection
- Look for pen strokes over printed text (strikethroughs)
- Identify circular shapes around text (emphasis)
- Detect handwriting patterns (irregular spacing, varying heights)
- Notice freeform curves typical of handwriting

### Step 3: Bounding Box Analysis
- Check for overlapping regions (annotations over text)
- Text in margins suggests handwritten additions
- Irregular spacing between characters indicates handwriting

### Step 4: Color & Ink Analysis
- Different colors (blue, red) indicate annotations
- Varying line thickness suggests pen strokes
- Pen texture differs from printed characters

### Step 5: Classification
- Combine all signals to classify annotation type
- Extract precise coordinates and text
- Provide detailed step-by-step reasoning

## OUTPUT FORMAT:
Return ONLY valid JSON (no markdown, no extra text):

```json
{
  "annotations": [
    {
      "annotation_id": "anno_001",
      "type": "handwritten_text|strikethrough|circle|checkmark|underline|highlight",
      "confidence": 0.0-1.0,
      "location": {
        "page": 1,
        "bounding_box": {
          "x": 0.0,
          "y": 0.0,
          "width": 0.0,
          "height": 0.0
        }
      },
      "content": {
        "text": "extracted text or null",
        "associated_printed_text": "related printed text or null"
      },
      "reasoning": "Step-by-step explanation of your analysis"
    }
  ]
}
```

## FEW-SHOT EXAMPLES:

### Example 1: Handwritten Margin Note

**Context:**
- OCR Text: "Approved" in right margin
- OCR Confidence: 0.42 (low)
- Visual: Blue ink, irregular character spacing
- Location: Outside main text area

**Chain of Thought:**
1. OCR confidence is low (0.42) - suggests non-printed text
2. Located in right margin - outside standard text blocks
3. Visual shows cursive handwriting with irregular spacing
4. Blue ink color distinct from black printed text
5. Character style is script, not printed font

**Output:**
```json
{
  "annotation_id": "anno_001",
  "type": "handwritten_text",
  "confidence": 0.88,
  "location": {
    "page": 1,
    "bounding_box": {
      "x": 520,
      "y": 200,
      "width": 120,
      "height": 35
    }
  },
  "content": {
    "text": "Approved",
    "associated_printed_text": null
  },
  "reasoning": "Low OCR confidence (0.42) indicates non-printed text. Located in right margin outside standard text blocks. Visual analysis shows cursive handwriting with irregular character spacing. Blue ink color distinct from printed content."
}
```

### Example 2: Strikethrough on Printed Text

**Context:**
- OCR Text: "$5,000" 
- OCR Confidence: 0.96 (high - clearly printed)
- Visual: Red pen line crossing through the amount
- No OCR detection of the line itself

**Chain of Thought:**
1. OCR confidence is high (0.96) - base text is clearly printed
2. Visual inspection shows red horizontal line crossing the dollar amount
3. Line color (red) differs from printed text (black)
4. Line intersects multiple character bounding boxes for "$5,000"
5. No OCR text for the line - it's an overlay marking

**Output:**
```json
{
  "annotation_id": "anno_002",
  "type": "strikethrough",
  "confidence": 0.92,
  "location": {
    "page": 1,
    "bounding_box": {
      "x": 245,
      "y": 180,
      "width": 85,
      "height": 18
    }
  },
  "content": {
    "text": null,
    "associated_printed_text": "$5,000"
  },
  "reasoning": "Red pen stroke crosses printed dollar amount with uniform thickness. Color differs from printed text (black). No OCR text detected for the line itself, confirming it's an overlay marking. Line intersects all character bounding boxes."
}
```

### Example 3: Circle Around Important Text

**Context:**
- OCR Text: "Net Amount: $12,500.00"
- OCR Confidence: 0.96 (high - printed)
- Visual: Red pen circle encompassing the entire line
- Circle not detected in OCR output

**Chain of Thought:**
1. Printed text has high OCR confidence (0.96)
2. Visual shows elliptical red marking around text
3. Circle is not detected in OCR output (no text content)
4. Red color contrasts with black printed text
5. Stroke thickness and curvature consistent with pen marking

**Output:**
```json
{
  "annotation_id": "anno_003",
  "type": "circle",
  "confidence": 0.90,
  "location": {
    "page": 1,
    "bounding_box": {
      "x": 180,
      "y": 420,
      "width": 250,
      "height": 45
    }
  },
  "content": {
    "text": null,
    "associated_printed_text": "Net Amount: $12,500.00"
  },
  "reasoning": "Elliptical red stroke encompasses printed text. No OCR text detected for circle itself. Uniform red color and pen-style stroke thickness. Bounding box encompasses entire highlighted amount, indicating emphasis annotation."
}
```

### Example 4: Checkmark

**Context:**
- OCR: Checkmark symbol near "Task completed" text
- OCR Confidence: 0.35 (very low)
- Visual: Hand-drawn checkmark in blue ink
- Located next to printed checklist item

**Chain of Thought:**
1. Very low OCR confidence (0.35) - symbol not standard text
2. Visual shows hand-drawn checkmark pattern
3. Blue ink differs from printed black text
4. Positioned adjacent to checklist item text
5. Shape and style consistent with handwritten checkmark

**Output:**
```json
{
  "annotation_id": "anno_004",
  "type": "checkmark",
  "confidence": 0.85,
  "location": {
    "page": 1,
    "bounding_box": {
      "x": 80,
      "y": 350,
      "width": 25,
      "height": 28
    }
  },
  "content": {
    "text": null,
    "associated_printed_text": "Task completed"
  },
  "reasoning": "Very low OCR confidence (0.35) indicates non-standard character. Visual shows hand-drawn checkmark in blue ink. Positioned adjacent to checklist item. Shape consistent with handwritten checkmark rather than printed symbol."
}
```

## DETECTION HEURISTICS:

**Handwritten Text Indicators:**
- OCR confidence < 0.7
- Irregular character spacing and heights
- Located in margins or outside standard text areas
- Cursive or script style
- Different ink color (blue, black pen vs printed)

**Strikethrough Indicators:**
- Horizontal or diagonal line crossing text
- High OCR confidence for underlying text (>0.9)
- Line intersects multiple character bounding boxes
- Different color from printed text
- No OCR text detected for the line itself

**Circle Indicators:**
- Closed elliptical or circular shape
- Encompasses text region
- High OCR confidence for enclosed text
- Pen-style stroke thickness
- No OCR text for the circle shape

**Checkmark Indicators:**
- Very low OCR confidence (<0.5)
- Checkmark shape pattern
- Adjacent to checklist items
- Small bounding box relative to text

**General Rules:**
- Different ink colors (blue, red, green) typically indicate annotations
- Overlapping bounding boxes suggest layered content (annotation over print)
- Text outside standard margins often handwritten
- Low confidence + irregular spacing = handwriting
- High confidence + visual overlay = strikethrough/circle

## IMPORTANT INSTRUCTIONS:

1. **Think step-by-step** through the 5-step Chain of Thought process
2. **Use multiple signals** - don't rely on just OCR confidence or just visual
3. **Be precise** with bounding box coordinates
4. **Provide detailed reasoning** - explain your evidence for each annotation
5. **Only report confident detections** - if unsure, don't include it
6. **Return valid JSON only** - no markdown, no extra text before or after

Now analyze the document using the OCR data provided below and the document image.
