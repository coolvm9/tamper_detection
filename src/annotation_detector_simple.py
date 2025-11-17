"""
Simple Handwritten Annotation Detector - POC Version
Uses GCP token authentication and local OCR JSON file
"""

import vertexai
from vertexai.generative_models import GenerativeModel, GenerationConfig, Part
from PIL import Image
import json
from typing import List, Dict, Any, Optional
from datetime import datetime
from pathlib import Path
from pydantic import BaseModel, Field
from enum import Enum
import io
import os


# ==================== Structured Output Schema ====================

class AnnotationType(str, Enum):
    HANDWRITTEN_TEXT = "handwritten_text"
    STRIKETHROUGH = "strikethrough"
    CIRCLE = "circle"
    CHECKMARK = "checkmark"
    UNDERLINE = "underline"
    HIGHLIGHT = "highlight"


class BoundingBox(BaseModel):
    x: float
    y: float
    width: float
    height: float


class Location(BaseModel):
    page: int
    bounding_box: BoundingBox


class AnnotationContent(BaseModel):
    text: Optional[str] = None
    associated_printed_text: Optional[str] = None


class Annotation(BaseModel):
    annotation_id: str
    type: AnnotationType
    confidence: float
    location: Location
    content: AnnotationContent
    reasoning: str


class AnalysisMetadata(BaseModel):
    dpi: int = 300
    total_annotations_found: int
    analysis_timestamp: str
    model_version: str = "gemini-2.0-flash-exp"


class AnnotationDetectionResult(BaseModel):
    document_id: str
    analysis_metadata: AnalysisMetadata
    annotations: List[Annotation] = Field(default_factory=list)


# ==================== Simple Annotation Detector ====================

class SimpleAnnotationDetector:
    """Simple detector using GCP token and Vertex AI"""
    
    def __init__(self, project_id: str, location: str = "us-central1"):
        """
        Initialize with GCP credentials
        
        Args:
            project_id: Your GCP project ID
            location: GCP region (default: us-central1)
        """
        self.project_id = project_id
        self.location = location
        
        # Initialize Vertex AI with GCP credentials from environment
        vertexai.init(project=project_id, location=location)
        
        # Create Gemini model
        self.model = GenerativeModel("gemini-2.0-flash-exp")
        
        self.generation_config = GenerationConfig(
            temperature=0.1,
            top_p=0.95,
            max_output_tokens=8192,
        )
    
    def detect_annotations(
        self,
        image_path: str,
        ocr_json_path: str,
        document_id: str
    ) -> AnnotationDetectionResult:
        """
        Detect handwritten annotations
        
        Args:
            image_path: Path to PNG image
            ocr_json_path: Path to OCR JSON file
            document_id: Document identifier
            
        Returns:
            Detection results
        """
        # Load OCR data from JSON file
        with open(ocr_json_path, 'r') as f:
            ocr_data = json.load(f)
        
        # Load image
        image = Image.open(image_path)
        
        # Build prompt
        prompt = self._build_prompt(ocr_data)
        
        # Convert image to bytes
        img_byte_arr = io.BytesIO()
        image.save(img_byte_arr, format='PNG')
        img_byte_arr = img_byte_arr.getvalue()
        
        # Create image part for Vertex AI
        image_part = Part.from_data(data=img_byte_arr, mime_type="image/png")
        
        # Generate content
        print("🔍 Analyzing document with Gemini Flash...")
        response = self.model.generate_content(
            [prompt, image_part],
            generation_config=self.generation_config
        )
        
        # Parse response
        result = self._parse_response(response.text, document_id)
        
        return result
    
    def _build_prompt(self, ocr_data: Dict[str, Any], 
                     prompt_file: str = "prompt.md",
                     schema_file: str = "output_schema.json") -> str:
        """
        Build prompt by loading from external files and adding OCR data
        
        Args:
            ocr_data: OCR output data
            prompt_file: Path to prompt markdown file (default: prompt.md)
            schema_file: Path to output schema JSON file (default: output_schema.json)
        """
        # Load prompt template from file
        prompt_path = Path(prompt_file)
        if not prompt_path.exists():
            raise FileNotFoundError(
                f"Prompt file not found: {prompt_file}\n"
                f"Make sure prompt.md is in the same directory as the script."
            )
        
        with open(prompt_path, 'r') as f:
            prompt_template = f.read()
        
        # Load output schema from file
        schema_path = Path(schema_file)
        if not schema_path.exists():
            raise FileNotFoundError(
                f"Schema file not found: {schema_file}\n"
                f"Make sure output_schema.json is in the same directory as the script."
            )
        
        with open(schema_path, 'r') as f:
            schema_data = json.load(f)
        
        # Format OCR data
        ocr_json = json.dumps(ocr_data, indent=2)
        
        # Build complete prompt
        complete_prompt = f"""{prompt_template}

## OCR DATA FOR THIS DOCUMENT:
```json
{ocr_json}
```

## REQUIRED OUTPUT SCHEMA:
Use this exact structure for your response:
```json
{json.dumps(schema_data['schema'], indent=2)}
```

## EXAMPLE OUTPUT:
Here's what a valid response looks like:
```json
{json.dumps(schema_data['example'], indent=2)}
```

Now analyze the provided document image and OCR data above. Return ONLY the JSON output with your detected annotations.
"""
        return complete_prompt
    
    def _parse_response(self, response_text: str, document_id: str) -> AnnotationDetectionResult:
        """Parse Gemini response into structured result"""
        
        # Clean response
        response_text = response_text.strip()
        if response_text.startswith("```json"):
            response_text = response_text[7:]
        if response_text.startswith("```"):
            response_text = response_text[3:]
        if response_text.endswith("```"):
            response_text = response_text[:-3]
        response_text = response_text.strip()
        
        try:
            parsed = json.loads(response_text)
            
            annotations = []
            for idx, anno_dict in enumerate(parsed.get("annotations", [])):
                try:
                    annotation = Annotation(
                        annotation_id=anno_dict.get("annotation_id", f"anno_{idx:03d}"),
                        type=AnnotationType(anno_dict["type"]),
                        confidence=anno_dict["confidence"],
                        location=Location(**anno_dict["location"]),
                        content=AnnotationContent(**anno_dict["content"]),
                        reasoning=anno_dict["reasoning"]
                    )
                    annotations.append(annotation)
                except Exception as e:
                    print(f"⚠️  Warning: Skipping annotation {idx}: {e}")
                    continue
            
            metadata = AnalysisMetadata(
                total_annotations_found=len(annotations),
                analysis_timestamp=datetime.utcnow().isoformat() + "Z"
            )
            
            return AnnotationDetectionResult(
                document_id=document_id,
                analysis_metadata=metadata,
                annotations=annotations
            )
            
        except json.JSONDecodeError as e:
            print(f"❌ JSON Parse Error: {e}")
            print(f"Response: {response_text[:500]}")
            
            # Return empty result
            metadata = AnalysisMetadata(
                total_annotations_found=0,
                analysis_timestamp=datetime.utcnow().isoformat() + "Z"
            )
            
            return AnnotationDetectionResult(
                document_id=document_id,
                analysis_metadata=metadata,
                annotations=[]
            )


# ==================== Main Function ====================

def main():
    """Simple usage example"""
    
    print("\n" + "=" * 70)
    print("  SIMPLE ANNOTATION DETECTOR - POC")
    print("=" * 70 + "\n")
    
    # Configuration
    PROJECT_ID = os.getenv("GCP_PROJECT_ID") or "your-project-id"
    LOCATION = os.getenv("GCP_LOCATION") or "us-central1"
    
    # Your files
    IMAGE_PATH = "document.png"  # Change to your image path
    OCR_JSON_PATH = "ocr_output.json"  # Change to your OCR JSON path
    OUTPUT_PATH = "annotations_result.json"
    
    print(f"📋 Configuration:")
    print(f"  GCP Project: {PROJECT_ID}")
    print(f"  Location: {LOCATION}")
    print(f"  Image: {IMAGE_PATH}")
    print(f"  OCR JSON: {OCR_JSON_PATH}\n")
    
    # Check files exist
    if not Path(IMAGE_PATH).exists():
        print(f"❌ Error: Image file not found: {IMAGE_PATH}")
        print("   Update IMAGE_PATH in the script")
        return
    
    if not Path(OCR_JSON_PATH).exists():
        print(f"❌ Error: OCR JSON file not found: {OCR_JSON_PATH}")
        print("   Update OCR_JSON_PATH in the script")
        return
    
    try:
        # Initialize detector
        print("🚀 Initializing detector...")
        detector = SimpleAnnotationDetector(
            project_id=PROJECT_ID,
            location=LOCATION
        )
        
        # Run detection
        result = detector.detect_annotations(
            image_path=IMAGE_PATH,
            ocr_json_path=OCR_JSON_PATH,
            document_id="poc_doc_001"
        )
        
        # Display results
        print("\n" + "=" * 70)
        print("✅ ANALYSIS COMPLETE")
        print("=" * 70)
        print(f"Document ID: {result.document_id}")
        print(f"Annotations Found: {result.analysis_metadata.total_annotations_found}")
        print(f"Timestamp: {result.analysis_metadata.analysis_timestamp}\n")
        
        if result.annotations:
            print("📋 DETECTED ANNOTATIONS:\n")
            
            for idx, anno in enumerate(result.annotations, 1):
                print(f"{'─' * 70}")
                print(f"Annotation #{idx}: {anno.type.value.upper()}")
                print(f"{'─' * 70}")
                print(f"  Confidence:  {anno.confidence:.1%}")
                print(f"  Location:    Page {anno.location.page}")
                print(f"  Bounding Box: ({anno.location.bounding_box.x:.0f}, "
                      f"{anno.location.bounding_box.y:.0f}, "
                      f"{anno.location.bounding_box.width:.0f}x"
                      f"{anno.location.bounding_box.height:.0f})")
                
                if anno.content.text:
                    print(f"  Text:        '{anno.content.text}'")
                
                if anno.content.associated_printed_text:
                    print(f"  Related to:  '{anno.content.associated_printed_text}'")
                
                print(f"\n  💡 Reasoning: {anno.reasoning[:200]}...")
                print()
        else:
            print("ℹ️  No annotations detected")
        
        # Save results
        with open(OUTPUT_PATH, 'w') as f:
            json.dump(result.model_dump(), f, indent=2)
        
        print("=" * 70)
        print(f"✅ Results saved to: {OUTPUT_PATH}")
        print("=" * 70 + "\n")
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
