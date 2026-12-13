from __future__ import annotations

import cv2
import streamlit as st
from notescan import (
    build_organized_sheet,
    deskew_and_enhance,
    detect_shapes_and_blocks,
    elements_to_json_bytes,
    load_and_resize,
)

st.set_page_config(page_title="NoteScan", layout="wide")

st.title("NoteScan — 공부·독서 노트 스캔 및 도형·레이아웃 자동 정리 도구")
st.caption("OpenCV 기반 노트 스캔 보정 및 도형·블록 순서 정렬 도구")

uploaded_file = st.file_uploader(
    "분석할 노트 또는 도형 이미지를 선택하세요",
    type=["jpg", "jpeg", "png", "webp"],
)

col_opt1, col_opt2, col_opt3 = st.columns(3)
with col_opt1:
    enhance_mode = st.selectbox(
        "보정 모드",
        options=["clean", "scan", "none"],
        index=0,
        help="clean: 명암 균일화, scan: 흑백 스캔 스타일, none: 보정 없음",
    )
with col_opt2:
    auto_crop = st.checkbox("외곽 사각형 자동 원근 보정", value=True)
with col_opt3:
    min_area = st.slider("최소 검출 면적(px²)", min_value=500, max_value=20000, value=1500, step=500)

if uploaded_file is None:
    st.info("이미지를 업로드하면 스캔 보정 및 도형·레이아웃 분석 결과가 여기에 표시됩니다.")
else:
    raw_bgr = load_and_resize(uploaded_file.getvalue(), max_side=1280)
    processed_bgr = deskew_and_enhance(raw_bgr, mode=enhance_mode, auto_crop=auto_crop)
    elements = detect_shapes_and_blocks(processed_bgr, min_area=min_area)
    organized_bgr = build_organized_sheet(processed_bgr, elements)

    st.subheader("결과 비교")
    left_col, right_col = st.columns(2)
    with left_col:
        st.markdown("**원본 이미지**")
        st.image(cv2.cvtColor(raw_bgr, cv2.COLOR_BGR2RGB), use_container_width=True)
    with right_col:
        st.markdown("**보정 및 레이아웃 정리 결과**")
        st.image(cv2.cvtColor(organized_bgr, cv2.COLOR_BGR2RGB), use_container_width=True)

    st.subheader("검출된 도형 및 영역 요약")
    st.write(f"총 검출 개수: **{len(elements)}개**")
    if elements:
        st.dataframe(elements, use_container_width=True)

    _, png_buf = cv2.imencode(".png", organized_bgr)
    dl_col1, dl_col2 = st.columns(2)
    with dl_col1:
        st.download_button(
            label="정리 이미지 PNG 다운로드",
            data=png_buf.tobytes(),
            file_name="organized_note.png",
            mime="image/png",
        )
    with dl_col2:
        st.download_button(
            label="레이아웃 정보 JSON 다운로드",
            data=elements_to_json_bytes(elements),
            file_name="layout_summary.json",
            mime="application/json",
        )
