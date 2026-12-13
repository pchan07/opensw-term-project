from __future__ import annotations

import json
import math
from typing import Any
import cv2
import numpy as np


def _classify_contour(contour: np.ndarray) -> str:
    """윤곽선 기하 특성으로 도형 종류를 분류합니다."""
    area = cv2.contourArea(contour)
    peri = cv2.arcLength(contour, True)
    if peri <= 0 or area <= 0:
        return "region"

    circularity = (4.0 * math.pi * area) / (peri * peri)
    approx = cv2.approxPolyDP(contour, 0.03 * peri, True)
    vertices = len(approx)

    if circularity >= 0.78 and vertices >= 6:
        return "circle"
    if vertices == 3:
        return "triangle"
    if vertices == 4:
        return "rectangle"
    if vertices > 4:
        return "polygon"
    return "region"


def detect_shapes_and_blocks(
    bgr: np.ndarray,
    min_area: int = 1500,
    max_items: int = 30,
) -> list[dict[str, Any]]:
    """이미지에서 도형 및 레이아웃 블록을 검출하고 읽기 순서로 정렬합니다."""
    if bgr is None or bgr.size == 0:
        return []

    h, w = bgr.shape[:2]
    gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
    blurred = cv2.GaussianBlur(gray, (5, 5), 0)
    edges = cv2.Canny(blurred, 50, 150)
    dilated = cv2.dilate(edges, np.ones((3, 3), np.uint8), iterations=1)

    contours, _ = cv2.findContours(dilated, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    candidates: list[dict[str, Any]] = []
    for cnt in contours:
        area = float(cv2.contourArea(cnt))
        if area < float(min_area):
            continue

        x, y, bw, bh = cv2.boundingRect(cnt)
        # 이미지 전체 테두리를 통째로 잡는 경우 제외
        if bw >= int(w * 0.96) and bh >= int(h * 0.96):
            continue

        shape_type = _classify_contour(cnt)
        candidates.append(
            {
                "shape": shape_type,
                "bbox": [int(x), int(y), int(bw), int(bh)],
                "area": round(area, 1),
            }
        )

    # y 좌표 기준 행 단위로 묶은 뒤 x 좌표 순으로 정렬
    row_tolerance = max(25, int(h * 0.04))
    candidates.sort(key=lambda item: (item["bbox"][1] // row_tolerance, item["bbox"][0]))

    ordered: list[dict[str, Any]] = []
    for idx, item in enumerate(candidates[:max_items], start=1):
        ordered.append(
            {
                "id": idx,
                "shape": item["shape"],
                "bbox": item["bbox"],
                "area": item["area"],
            }
        )
    return ordered


def build_organized_sheet(
    bgr: np.ndarray,
    elements: list[dict[str, Any]],
) -> np.ndarray:
    """검출된 도형·블록에 순서 번호와 경계 상자를 표시한 정리 이미지를 생성합니다."""
    canvas = bgr.copy()
    palette = {
        "rectangle": (220, 120, 40),
        "circle": (40, 160, 80),
        "triangle": (180, 70, 180),
        "polygon": (30, 140, 210),
        "region": (120, 120, 120),
    }

    for elem in elements:
        elem_id = elem["id"]
        shape = elem["shape"]
        x, y, bw, bh = elem["bbox"]
        color = palette.get(shape, (60, 60, 220))

        cv2.rectangle(canvas, (x, y), (x + bw, y + bh), color, 2)
        label = f"#{elem_id} {shape}"
        text_y = y - 8 if y - 8 > 18 else y + 20
        cv2.putText(
            canvas,
            label,
            (x, text_y),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.55,
            color,
            2,
            cv2.LINE_AA,
        )

    return canvas


def elements_to_json_bytes(elements: list[dict[str, Any]]) -> bytes:
    """검출된 레이아웃 정보를 UTF-8 JSON 바이트로 변환합니다."""
    payload = {
        "total_elements": len(elements),
        "elements": elements,
    }
    return json.dumps(payload, ensure_ascii=False, indent=2).encode("utf-8")
