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
- The biggest weakness is that the relevance model is still based on generic ImageNet labels, not a model trained specifically on office/property images. That means it can miss context (for example, a clean minimal office might not trigger strong “office” labels). Also, there is no strong tamper detection here (no deepfake or editing detection). Finally, metadata checks are light: we only check if GPS/time exist, not if they are trustworthy or consistent.

2) How can a malicious user bypass your checks?
- A malicious user could upload a high-quality image from Google that looks like an office and it would likely pass. They could also strip or fake metadata, since we do not verify EXIF authenticity. Another easy bypass is staging a photo of a room that looks “office-like” with a desk and chair, even if it is not the actual property.

3) If GPS metadata is missing, how would your system behave and why?
- If GPS is missing, the system does not auto-fail the upload. It gives a smaller score for metadata but still evaluates quality and relevance. The reason is realistic: many phones and messaging apps remove EXIF data, so a strict penalty would reject valid media too often.

4) How would you verify that the media actually belongs to the listed property?
- I would add a similarity check against the property’s reference photos (if the listing already has images). GPS could be compared against a geofence around the property location. I would also look at timestamp consistency and device fingerprints (same device used across uploads) to increase trust.

5) What trade-offs did you make between accuracy, complexity, and performance?
- I used a lightweight pretrained classifier to keep the app fast and easy to deploy. This reduces complexity, but accuracy is lower than a custom-trained model. More accurate methods like object detection or custom fine-tuning would be slower and require more data and compute.

6) If you had to scale this to 1 million uploads per day, what would break first?
- Video processing would be the first bottleneck, because extracting frames and running inference is expensive. After that, CPU/GPU usage and storage I/O would become major limits. The system would need batching, queueing, and GPU scaling to handle that load.

7) How would you redesign this system if metadata was not available at all?
- I would make the visual pipeline stronger: use scene classification, object detection (chairs, desks, monitors), and similarity matching to known property images. The idea is to rely on “what is inside the photo” rather than where/when it was taken.

8) What additional signals would you use if you had access to historical user data?
- I would add a user trust score based on past approvals, upload consistency, and flagged attempts. Device IDs and IP location consistency could help identify suspicious patterns. If a user always uploads from one area and suddenly uploads from far away, that would reduce confidence.

9) How would you reduce false positives (rejecting valid media)?
- I would calibrate thresholds using a real validation set of office photos, reduce hard penalties for missing metadata, and add a “likely approved” tier. For videos, I would average results across more frames so that one bad frame does not drag down the score.

10) What would your next version (v2) of this system look like?
- v2 would use a domain-tuned vision model and add object detection (like YOLO/SSD). I would also add reverse image search / similarity matching, stronger metadata validation, and a batch evaluation dashboard so we can see accuracy trends over time.
