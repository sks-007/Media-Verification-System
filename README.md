# Media Verification System

A Streamlit app that verifies uploaded images/videos of commercial spaces using a multi-signal scoring approach (quality, relevance, and metadata). It is designed to be explainable, lightweight, and deployable without LLM APIs.

## Features
- Image and video uploads
- EXIF metadata extraction (GPS, timestamp)
- Quality analysis (blur/brightness)
- Relevance analysis with a pretrained classifier
- Weighted scoring and decision logic
- Explainable output

## Quick Start
```bash
# from the repo root
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
streamlit run app/main.py
```

## Deployment (Streamlit Cloud)
- Repo: https://github.com/sks-007/Media-Verification-System
- Main file path: `app/main.py`
- Live app: https://media-verification-system-z.streamlit.app/

## Follow-up Questions

1) What are the biggest weaknesses of your verification system?
- Reliance on generic ImageNet labels for relevance (no domain-specific training), weak tamper detection, and limited metadata validation.

2) How can a malicious user bypass your checks?
- Upload high-quality, unrelated office media, strip/forge metadata, or use staged images that look like commercial spaces.

3) If GPS metadata is missing, how would your system behave and why?
- It applies a soft penalty and still scores quality and relevance because many real uploads lack EXIF; this avoids over-penalizing valid media.

4) How would you verify that the media actually belongs to the listed property?
- Compare against known property photos (image similarity), validate geo-coordinates with geofencing, and use timestamp + device fingerprinting.

5) What trade-offs did you make between accuracy, complexity, and performance?
- Chose a lightweight pretrained classifier for relevance to keep inference fast and deployable; accuracy is lower than a domain-tuned model.

6) If you had to scale this to 1 million uploads per day, what would break first?
- Video processing and model inference cost; CPU/GPU saturation and storage I/O would be the first bottlenecks.

7) How would you redesign this system if metadata was not available at all?
- Increase reliance on visual signals: scene classification, object detection, and similarity matching against known property media.

8) What additional signals would you use if you had access to historical user data?
- User trust score, upload consistency, prior approval rates, device IDs, and location history.

9) How would you reduce false positives (rejecting valid media)?
- Lower hard penalties, calibrate thresholds with a validation set, add a third decision tier, and use multi-frame voting for videos.

10) What would your next version (v2) of this system look like?
- Domain-tuned vision model, object detection (YOLO/SSD), similarity matching, better metadata verification, and batch evaluation tools.
