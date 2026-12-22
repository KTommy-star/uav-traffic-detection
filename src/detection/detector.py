"""
YOLOv12 车辆检测模块
默认使用 yolo12n（5MB），CPU 友好，自动下载
"""
import cv2
import torch
import numpy as np
from pathlib import Path
from ultralytics import YOLO
from loguru import logger
import yaml
from typing import List, Optional


class VehicleDetector:
    """YOLOv12 车辆检测器 — 默认 yolo12n，CPU 可用"""

    COCO_VEHICLE_CLASSES = {
        1: "bicycle", 2: "car", 3: "motorcycle", 5: "bus", 7: "truck"
    }

    def __init__(self, config_path: str = "config.yaml"):
        with open(config_path, "r", encoding="utf-8") as f:
            self.config = yaml.safe_load(f)
        det_cfg = self.config["detection"]
        paths_cfg = self.config["paths"]

        self.model_name = det_cfg["model"]
        self.conf_thresh = det_cfg["conf_threshold"]
        self.iou_thresh = det_cfg["iou_threshold"]
        self.input_size = det_cfg["input_size"]
        self.frame_skip = det_cfg.get("frame_skip", 2)
        self.model_dir = Path(paths_cfg["model_dir"])
        self.weights_path = det_cfg.get("weights", f"models/{self.model_name}.pt")

        self.model: Optional[YOLO] = None
        # GPU 优先级: CUDA > MPS (Apple) > CPU
        if torch.cuda.is_available():
            self.device = "cuda"
        elif torch.backends.mps.is_available():
            self.device = "mps"
        else:
            self.device = "cpu"
        self._frame_counter = 0

        logger.info(f"VehicleDetector 设备: {self.device}, 模型: {self.model_name}, 跳帧: {self.frame_skip}")

    def load_model(self, weights_path: Optional[str] = None):
        """加载 YOLO 模型，本地不存在则自动下载"""
        if weights_path is None:
            weights_path = self.weights_path

        local = Path(weights_path)
        if local.exists():
            logger.info(f"加载本地模型: {weights_path}")
            self.model = YOLO(str(local))
        else:
            logger.info(f"模型不存在，自动下载 {self.model_name}.pt ...")
            self.model = YOLO(f"{self.model_name}.pt")
            # 保存到 models/ 目录供后续使用
            self.model_dir.mkdir(parents=True, exist_ok=True)
            import shutil
            downloaded = Path(f"{self.model_name}.pt")
            if downloaded.exists():
                shutil.move(str(downloaded), str(local))
                logger.info(f"模型已保存: {local}")

        self.model.to(self.device)
        logger.info(f"模型加载完成 ({self.device})")

    def detect(self, frame: np.ndarray) -> List[dict]:
        """单帧检测，返回车辆检测列表"""
        if self.model is None:
            self.load_model()

        results = self.model(frame, conf=self.conf_thresh, iou=self.iou_thresh,
                             imgsz=self.input_size, verbose=False)
        detections = []
        if results[0].boxes is not None:
            boxes = results[0].boxes
            for i in range(len(boxes)):
                cls_id = int(boxes.cls[i])
                if cls_id in self.COCO_VEHICLE_CLASSES:
                    x1, y1, x2, y2 = boxes.xyxy[i].cpu().numpy()
                    detections.append({
                        "bbox": [float(x1), float(y1), float(x2), float(y2)],
                        "class": self.COCO_VEHICLE_CLASSES[cls_id],
                        "class_id": cls_id,
                        "confidence": float(boxes.conf[i]),
                        "center": [(x1 + x2) / 2, (y1 + y2) / 2],
                        "area": (x2 - x1) * (y2 - y1)
                    })
        return detections

    def should_detect(self) -> bool:
        """跳帧判断：每隔 frame_skip 帧才做检测"""
        self._frame_counter += 1
        return self._frame_counter % self.frame_skip == 1


if __name__ == "__main__":
    detector = VehicleDetector()
    detector.load_model()
    dummy = np.random.randint(0, 255, (640, 640, 3), dtype=np.uint8)
    dets = detector.detect(dummy)
    print(f"检测到 {len(dets)} 个目标")
