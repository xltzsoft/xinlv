"""
人脸检测与 ROI 提取模块

使用 MediaPipe Face Mesh 检测面部 468 个关键点，
从前额和双颊区域提取 RGB 均值用于 rPPG 信号处理。
"""

import cv2
import numpy as np
import mediapipe as mp


class FaceDetector:
    """基于 MediaPipe Face Mesh 的人脸检测器，支持 ROI 提取。"""

    # 定义 ROI 区域的 landmark 索引
    # 前额区域
    FOREHEAD_LANDMARKS = [10, 338, 297, 332, 284, 251, 389, 356,
                          454, 323, 361, 288, 397, 365, 379, 378,
                          400, 377, 152, 148, 176, 149, 150, 136,
                          172, 58, 132, 93, 234, 127, 162, 21,
                          54, 103, 67, 109]
    # 简化为关键的前额轮廓点
    FOREHEAD_ROI = [10, 338, 297, 332, 284, 251, 21, 54, 103, 67, 109]

    # 左脸颊区域
    LEFT_CHEEK_ROI = [118, 101, 36, 205, 187, 123, 116, 117]

    # 右脸颊区域
    RIGHT_CHEEK_ROI = [347, 330, 266, 425, 411, 352, 345, 346]

    # 最小 ROI 面积（像素数）
    MIN_ROI_AREA = 100

    def __init__(self, min_detection_confidence: float = 0.5,
                 min_tracking_confidence: float = 0.5):
        """
        初始化 MediaPipe Face Mesh。

        Args:
            min_detection_confidence: 最小检测置信度
            min_tracking_confidence: 最小追踪置信度
        """
        self.mp_face_mesh = mp.solutions.face_mesh
        self.face_mesh = self.mp_face_mesh.FaceMesh(
            max_num_faces=1,
            refine_landmarks=True,
            min_detection_confidence=min_detection_confidence,
            min_tracking_confidence=min_tracking_confidence,
        )

    def detect(self, frame: np.ndarray) -> list | None:
        """
        检测人脸并返回 468 个关键点坐标。

        Args:
            frame: BGR 格式的图像帧

        Returns:
            list of (x, y) 像素坐标，或 None（未检测到人脸）
        """
        h, w = frame.shape[:2]

        # MediaPipe 需要 RGB 输入
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        rgb_frame.flags.writeable = False

        results = self.face_mesh.process(rgb_frame)

        if not results.multi_face_landmarks:
            return None

        # 取第一张脸
        face_landmarks = results.multi_face_landmarks[0]

        # 转换归一化坐标为像素坐标
        landmarks = []
        for lm in face_landmarks.landmark:
            x = int(lm.x * w)
            y = int(lm.y * h)
            landmarks.append((x, y))

        return landmarks

    def extract_roi(self, frame: np.ndarray,
                    landmarks: list) -> tuple[np.ndarray | None, list]:
        """
        从面部关键点提取前额和双颊 ROI 区域的 RGB 均值。

        Args:
            frame: BGR 格式的图像帧
            landmarks: 468 个面部关键点的 (x, y) 坐标列表

        Returns:
            (rgb_mean, roi_polygons):
                rgb_mean: 三个 ROI 区域 RGB 均值的平均值 [R, G, B]，
                          如果所有区域无效则返回 None
                roi_polygons: 用于可视化的 ROI 多边形列表
        """
        h, w = frame.shape[:2]
        roi_regions = [
            ("forehead", self.FOREHEAD_ROI),
            ("left_cheek", self.LEFT_CHEEK_ROI),
            ("right_cheek", self.RIGHT_CHEEK_ROI),
        ]

        rgb_means = []
        roi_polygons = []

        for name, indices in roi_regions:
            # 获取 ROI 多边形顶点
            points = np.array(
                [landmarks[i] for i in indices], dtype=np.int32
            )

            # 创建掩膜
            mask = np.zeros((h, w), dtype=np.uint8)
            cv2.fillConvexPoly(mask, points, 255)

            # 检查 ROI 面积
            area = cv2.countNonZero(mask)
            if area < self.MIN_ROI_AREA:
                continue

            # 提取 ROI 区域的 RGB 均值（OpenCV 是 BGR 格式）
            mean_bgr = cv2.mean(frame, mask=mask)[:3]
            # 转换为 RGB 顺序
            rgb_mean = [mean_bgr[2], mean_bgr[1], mean_bgr[0]]
            rgb_means.append(rgb_mean)
            roi_polygons.append(points)

        if not rgb_means:
            return None, []

        # 多区域融合：取所有有效 ROI 的 RGB 均值的平均
        avg_rgb = np.mean(rgb_means, axis=0)
        return avg_rgb, roi_polygons

    def close(self):
        """释放 MediaPipe 资源。"""
        self.face_mesh.close()
