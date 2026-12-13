from __future__ import annotations

import io
import cv2
import numpy as np
from PIL import Image


def load_and_resize(image_bytes: bytes, max_side: int = 1280) -> np.ndarray:
    """업로드된 이미지 바이트를 BGR OpenCV 배열로 읽고 최대 변 길이 기준으로 축소합니다."""
    pil_img = Image.open(io.BytesIO(image_bytes)).convert("RGB")
    rgb = np.array(pil_img)
    bgr = cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR)

    h, w = bgr.shape[:2]
    largest = max(h, w)
    if largest > max_side:
        scale = max_side / float(largest)
        new_w = max(1, int(round(w * scale)))
        new_h = max(1, int(round(h * scale)))
        bgr = cv2.resize(bgr, (new_w, new_h), interpolation=cv2.INTER_AREA)

    return bgr


def _order_points(pts: np.ndarray) -> np.ndarray:
    """4개 꼭짓점을 [좌상단, 우상단, 우하단, 좌하단] 순서로 정렬합니다."""
    rect = np.zeros((4, 2), dtype="float32")
    s = pts.sum(axis=1)
    rect[0] = pts[np.argmin(s)]
    rect[2] = pts[np.argmax(s)]

    diff = np.diff(pts, axis=1)
    rect[1] = pts[np.argmin(diff)]
    rect[3] = pts[np.argmax(diff)]
    return rect


def _four_point_transform(image: np.ndarray, pts: np.ndarray) -> np.ndarray:
    """4개 꼭짓점 좌표로 원근 변환(투시 보정)을 수행합니다."""
    rect = _order_points(pts)
    (tl, tr, br, bl) = rect

    width_a = np.hypot(br[0] - bl[0], br[1] - bl[1])
    width_b = np.hypot(tr[0] - tl[0], tr[1] - tl[1])
    max_width = max(int(width_a), int(width_b), 1)

    height_a = np.hypot(tr[0] - br[0], tr[1] - br[1])
    height_b = np.hypot(tl[0] - bl[0], tl[1] - bl[1])
    max_height = max(int(height_a), int(height_b), 1)

    dst = np.array(
        [
            [0, 0],
            [max_width - 1, 0],
            [max_width - 1, max_height - 1],
            [0, max_height - 1],
        ],
        dtype="float32",
    )

    matrix = cv2.getPerspectiveTransform(rect, dst)
    return cv2.warpPerspective(image, matrix, (max_width, max_height))


def auto_crop_document(bgr: np.ndarray, min_area_ratio: float = 0.25) -> np.ndarray:
    """화면 내 큰 사각형(노트·종이 영역)을 찾아 원근 보정을 시도합니다."""
    h, w = bgr.shape[:2]
    img_area = float(h * w)
    if img_area <= 0:
        return bgr

    gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
    blurred = cv2.GaussianBlur(gray, (5, 5), 0)
    edged = cv2.Canny(blurred, 50, 150)

    contours, _ = cv2.findContours(edged, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if not contours:
        return bgr

    contours = sorted(contours, key=cv2.contourArea, reverse=True)[:5]
    for cnt in contours:
        area = cv2.contourArea(cnt)
        if area < img_area * min_area_ratio:
            continue
        peri = cv2.arcLength(cnt, True)
        approx = cv2.approxPolyDP(cnt, 0.02 * peri, True)
        if len(approx) == 4 and cv2.isContourConvex(approx):
            pts = approx.reshape(4, 2).astype("float32")
            warped = _four_point_transform(bgr, pts)
            wh, ww = warped.shape[:2]
            if ww >= 100 and wh >= 100:
                return warped

    return bgr


def deskew_and_enhance(
    bgr: np.ndarray,
    mode: str = "clean",
    auto_crop: bool = True,
) -> np.ndarray:
    """노트 이미지를 보정합니다. mode: 'clean' | 'scan' | 'none'."""
    work = auto_crop_document(bgr) if auto_crop else bgr.copy()

    if mode == "none":
        return work

    gray = cv2.cvtColor(work, cv2.COLOR_BGR2GRAY)
    denoised = cv2.bilateralFilter(gray, d=7, sigmaColor=50, sigmaSpace=50)

    if mode == "scan":
        thresh = cv2.adaptiveThreshold(
            denoised,
            255,
            cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
            cv2.THRESH_BINARY,
            blockSize=21,
            C=10,
        )
        return cv2.cvtColor(thresh, cv2.COLOR_GRAY2BGR)

    # 'clean': CLAHE로 조명 편차를 줄인 컬러/그레이 균형 보정
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
    enhanced_gray = clahe.apply(denoised)
    return cv2.cvtColor(enhanced_gray, cv2.COLOR_GRAY2BGR)
