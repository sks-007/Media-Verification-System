import streamlit as st
from PIL import Image
import numpy as np
import os
import cv2

from metadata_extraction import get_exif_data, get_gps_and_timestamp, get_metadata_score_and_reason
from quality_analysis import get_quality_score_and_reason, get_quality_score_for_video
from relevance_detection import get_relevance_score_and_reason
from scoring import get_final_score, get_decision
from utils import get_video_frames, resize_image

st.set_page_config(layout="wide")
st.title("Media Verification System")

uploaded_file = st.file_uploader("Upload an image (JPG, PNG) or video (MP4)", type=["jpg", "png", "mp4"])

if uploaded_file is not None:
    temp_file_path = os.path.join(".", uploaded_file.name)
    with open(temp_file_path, "wb") as f:
        f.write(uploaded_file.getbuffer())

    st.write("---")
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Uploaded Media")
        file_extension = os.path.splitext(uploaded_file.name)[1].lower()
        if file_extension in [".jpg", ".png"]:
            st.image(uploaded_file, caption='Uploaded Image', use_container_width=True)
        else:
            st.video(uploaded_file)

    with col2:
        st.subheader("Verification Analysis")
        with st.spinner("Processing..."):
            quality_score, relevance_score, metadata_score = 0, 0, 0
            reason = {}

            if file_extension in [".jpg", ".png"]:
                image_cv = cv2.imread(temp_file_path)
                image_cv = resize_image(image_cv)

                # 1. Metadata Analysis
                exif_data = get_exif_data(temp_file_path)
                gps_info, timestamp = get_gps_and_timestamp(exif_data)
                metadata_score, reason['metadata'] = get_metadata_score_and_reason(gps_info, timestamp)

                # 2. Quality Analysis
                quality_score, reason['quality'] = get_quality_score_and_reason(image_cv)

                # 3. Relevance Analysis
                relevance_score, reason['relevance'] = get_relevance_score_and_reason(image_cv)

            elif file_extension == ".mp4":
                frames = get_video_frames(temp_file_path)
                if frames:
                    metadata_score, reason['metadata'] = 50, "Low confidence: Metadata not analyzed for video files."
                    quality_score, reason['quality'] = get_quality_score_for_video(frames)

                    step = max(1, len(frames) // 5)
                    sampled_frames = frames[::step][:5]
                    relevance_scores = []
                    relevance_reasons = []
                    for frame in sampled_frames:
                        score, text = get_relevance_score_and_reason(frame)
                        relevance_scores.append(score)
                        relevance_reasons.append(text)
                    relevance_score = float(np.mean(relevance_scores)) if relevance_scores else 0
                    reason['relevance'] = relevance_reasons[0] if relevance_reasons else "Relevance could not be determined."
                else:
                    st.error("Could not process video file.")

            final_score = get_final_score(quality_score, metadata_score, relevance_score)
            decision = get_decision(final_score, relevance_score, quality_score)

            st.subheader("Final Result")
            if "Approved" in decision:
                st.success(f"**Decision: {decision}**")
            else:
                st.warning(f"**Decision: {decision}**")
            
            st.progress(int(final_score))
            st.metric(label="Overall Score", value=f"{final_score:.2f}")

            with st.expander("See detailed reasoning"):
                st.write(f"**Quality Score: {quality_score:.2f}** - {reason.get('quality', 'N/A')}")
                st.write(f"**Relevance Score: {relevance_score:.2f}** - {reason.get('relevance', 'N/A')}")
                st.write(f"**Metadata Score: {metadata_score:.2f}** - {reason.get('metadata', 'N/A')}")

    # Clean up the temporary file
    os.remove(temp_file_path)
