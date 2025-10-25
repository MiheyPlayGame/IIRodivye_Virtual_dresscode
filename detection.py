"""
Human Detection and Background Removal using MediaPipe
=====================================================

This program uses Google's MediaPipe for fast and accurate human detection and segmentation.
MediaPipe provides real-time performance with high accuracy for person segmentation.

Available models:
- selfie_segmentation: Fast selfie segmentation (default, best for real-time)
- pose: Human pose detection with segmentation
- holistic: Combined pose, face, and hand detection
- opencv_fast: Fallback OpenCV-based detection

Install dependencies: pip install -r requirements.txt
"""

import cv2
import numpy as np
import mediapipe as mp

class HumanDetector:
    def __init__(self, model_name="selfie_segmentation"):
        """
        Initialize MediaPipe-based human detection with:
        - selfie_segmentation: Fast selfie segmentation (default)
        - pose: Human pose detection
        - holistic: Combined pose, face, and hand detection
        """
        self.model_name = model_name
        print(f"Loading MediaPipe model: {model_name}")
        
        # Initialize MediaPipe
        self.mp_selfie_segmentation = mp.solutions.selfie_segmentation
        self.mp_pose = mp.solutions.pose
        self.mp_holistic = mp.solutions.holistic
        self.mp_drawing = mp.solutions.drawing_utils
        
        try:
            if model_name == "selfie_segmentation":
                # Selfie segmentation for person detection
                self.selfie_segmentation = self.mp_selfie_segmentation.SelfieSegmentation(
                    model_selection=1  # 0 for general, 1 for landscape
                )
                self.detection_type = "segmentation"
            elif model_name == "pose":
                # Pose detection
                self.pose = self.mp_pose.Pose(
                    static_image_mode=False,
                    model_complexity=1,
                    enable_segmentation=True,
                    min_detection_confidence=0.5,
                    min_tracking_confidence=0.5
                )
                self.detection_type = "pose"
            elif model_name == "holistic":
                # Holistic detection (pose + face + hands)
                self.holistic = self.mp_holistic.Holistic(
                    static_image_mode=False,
                    model_complexity=1,
                    enable_segmentation=True,
                    min_detection_confidence=0.5,
                    min_tracking_confidence=0.5
                )
                self.detection_type = "holistic"
            else:
                # Default to selfie segmentation
                self.selfie_segmentation = self.mp_selfie_segmentation.SelfieSegmentation(
                    model_selection=1
                )
                self.detection_type = "segmentation"
                
            print(f"MediaPipe model {model_name} loaded successfully!")
        except Exception as e:
            print(f"Error loading MediaPipe model {model_name}: {e}")
            print("Falling back to selfie segmentation...")
            self.selfie_segmentation = self.mp_selfie_segmentation.SelfieSegmentation(
                model_selection=1
            )
            self.detection_type = "segmentation"
        
    def detect_human(self, frame):
        """Detect human and return mask using MediaPipe"""
        height, width = frame.shape[:2]
        
        # Convert BGR to RGB for MediaPipe
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        
        try:
            if self.detection_type == "segmentation":
                # Use selfie segmentation
                results = self.selfie_segmentation.process(rgb_frame)
                
                if results.segmentation_mask is not None:
                    # Get the segmentation mask
                    mask = results.segmentation_mask
                    # Convert to uint8 and scale to 0-255
                    mask = (mask * 255).astype(np.uint8)
                    
                    # Create 3-channel mask for blending
                    mask_3channel = np.stack((mask,) * 3, axis=-1) / 255.0
                    return mask_3channel
                else:
                    return None
                    
            elif self.detection_type == "pose":
                # Use pose detection with segmentation
                results = self.pose.process(rgb_frame)
                
                if results.segmentation_mask is not None:
                    # Get the segmentation mask
                    mask = results.segmentation_mask
                    # Convert to uint8 and scale to 0-255
                    mask = (mask * 255).astype(np.uint8)
                    
                    # Create 3-channel mask for blending
                    mask_3channel = np.stack((mask,) * 3, axis=-1) / 255.0
                    return mask_3channel
                else:
                    return None
                    
            elif self.detection_type == "holistic":
                # Use holistic detection with segmentation
                results = self.holistic.process(rgb_frame)
                
                if results.segmentation_mask is not None:
                    # Get the segmentation mask
                    mask = results.segmentation_mask
                    # Convert to uint8 and scale to 0-255
                    mask = (mask * 255).astype(np.uint8)
                    
                    # Create 3-channel mask for blending
                    mask_3channel = np.stack((mask,) * 3, axis=-1) / 255.0
                    return mask_3channel
                else:
                    return None
            
            return None
            
        except Exception as e:
            print(f"Error during MediaPipe inference: {e}")
            return None
    
    def remove_background(self, frame, mask, background=None):
        """Remove background using the mask"""
        if mask is None:
            return frame
            
        # If no background provided, use a solid color
        if background is None:
            background = np.full_like(frame, (0, 255, 0))  # Green background
        
        # Ensure background is same size as frame
        if background.shape != frame.shape:
            background = cv2.resize(background, (frame.shape[1], frame.shape[0]))
        
        # Blend foreground and background using the mask
        result = frame * mask + background * (1 - mask)
        return result.astype(np.uint8)

class FastOpenCVDetector:
    """Fast OpenCV-based human detection using background subtraction and HOG"""
    def __init__(self):
        # Initialize background subtractor (very fast)
        self.bg_subtractor = cv2.createBackgroundSubtractorMOG2(
            detectShadows=True,
            varThreshold=50,
            history=500
        )
        
        # Initialize human detection using HOG descriptor
        self.hog = cv2.HOGDescriptor()
        self.hog.setSVMDetector(cv2.HOGDescriptor_getDefaultPeopleDetector())
        
        self.use_motion = True  # Start with motion detection (fastest)
        self.use_hybrid = False  # Hybrid mode (motion + HOG)
        
    def detect_human(self, frame):
        """Detect human and return mask"""
        if self.use_motion:
            return self._detect_motion(frame)
        else:
            return self._detect_hog(frame)
    
    def _detect_motion(self, frame):
        """Improved motion-based detection with better accuracy"""
        # Apply background subtraction
        fg_mask = self.bg_subtractor.apply(frame)
        
        # More aggressive morphological operations for better accuracy
        kernel_small = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
        kernel_large = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
        
        # Remove noise
        fg_mask = cv2.morphologyEx(fg_mask, cv2.MORPH_OPEN, kernel_small)
        # Fill gaps
        fg_mask = cv2.morphologyEx(fg_mask, cv2.MORPH_CLOSE, kernel_large)
        # Dilate to connect nearby regions
        fg_mask = cv2.dilate(fg_mask, kernel_small, iterations=2)
        
        # Find contours
        contours, _ = cv2.findContours(fg_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        # Better filtering for human-like objects
        human_contours = []
        for contour in contours:
            area = cv2.contourArea(contour)
            # More flexible area range
            if 500 < area < 100000:
                # Check aspect ratio (humans are typically taller than wide)
                x, y, w, h = cv2.boundingRect(contour)
                aspect_ratio = h / w if w > 0 else 0
                # Humans typically have aspect ratio > 1.2
                if aspect_ratio > 1.2 or area > 10000:  # Large objects or tall objects
                    human_contours.append(contour)
        
        # Create mask from contours
        mask = np.zeros(fg_mask.shape, dtype=np.uint8)
        cv2.fillPoly(mask, human_contours, 255)
        
        # Smooth the mask for better blending
        mask = cv2.GaussianBlur(mask, (5, 5), 0)
        
        # Convert to 3-channel mask
        mask_3channel = np.stack((mask,) * 3, axis=-1) / 255.0
        return mask_3channel if np.any(mask) else None
    
    def _detect_hog(self, frame):
        """HOG-based detection (more accurate but slower)"""
        # Resize frame for faster processing
        height, width = frame.shape[:2]
        if width > 800:
            scale = 800 / width
            new_width = int(width * scale)
            new_height = int(height * scale)
            frame_resized = cv2.resize(frame, (new_width, new_height))
        else:
            frame_resized = frame
            scale = 1
        
        # Detect humans
        humans, _ = self.hog.detectMultiScale(
            frame_resized,
            winStride=(8, 8),
            padding=(8, 8),
            scale=1.05,
            hitThreshold=0.6
        )
        
        # Create mask
        mask = np.zeros((height, width), dtype=np.uint8)
        for (x, y, w, h) in humans:
            # Scale back to original size
            if scale != 1:
                x, y, w, h = int(x/scale), int(y/scale), int(w/scale), int(h/scale)
            cv2.rectangle(mask, (x, y), (x + w, y + h), 255, -1)
        
        # Convert to 3-channel mask
        mask_3channel = np.stack((mask,) * 3, axis=-1) / 255.0
        return mask_3channel if np.any(mask) else None
    
    def remove_background(self, frame, mask, background=None):
        """Remove background using the mask"""
        if mask is None:
            return frame
            
        # If no background provided, use a solid color
        if background is None:
            background = np.full_like(frame, (0, 255, 0))  # Green background
        
        # Ensure background is same size as frame
        if background.shape != frame.shape:
            background = cv2.resize(background, (frame.shape[1], frame.shape[0]))
        
        # Blend foreground and background
        result = frame * mask + background * (1 - mask)
        return result.astype(np.uint8)

def main():
    # Available MediaPipe models
    models = {
        '1': 'selfie_segmentation',  # Fast selfie segmentation (default)
        '2': 'pose',                 # Human pose detection with segmentation
        '3': 'holistic',             # Combined pose, face, and hand detection
        '4': 'opencv_fast'           # Fast OpenCV alternative
    }
    
    print("Available MediaPipe models:")
    for key, model in models.items():
        print(f"{key}. {model}")
    
    choice = input("Select model (1-4, default=1 for speed): ").strip()
    model_name = models.get(choice, models['1'])
    
    # Initialize detector with selected model
    if model_name == 'opencv_fast':
        detector = FastOpenCVDetector()
    else:
        detector = HumanDetector(model_name)
    
    # Initialize webcam
    cap = cv2.VideoCapture(0)
    
    # Optional: Load a custom background image
    # background = cv2.imread('background.jpg')
    
    print("Press 'q' to quit, 'b' to toggle background removal, 'm' to change MediaPipe model, 's' to switch detection method (for OpenCV)")
    show_background_removal = True
    
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        
        # Get human mask
        mask = detector.detect_human(frame)
        
        if show_background_removal and mask is not None:
            # Remove background
            result = detector.remove_background(frame, mask)
        else:
            result = frame
        
        # Display results
        cv2.imshow('Original', frame)
        if mask is not None:
            cv2.imshow('Human Mask', (mask * 255).astype(np.uint8))
        cv2.imshow('Result', result)
        
        # Handle key presses
        key = cv2.waitKey(1) & 0xFF
        if key == ord('q'):
            break
        elif key == ord('b'):
            show_background_removal = not show_background_removal
            print(f"Background removal: {'ON' if show_background_removal else 'OFF'}")
        elif key == ord('m'):
            print("\nAvailable MediaPipe models:")
            for key, model in models.items():
                print(f"{key}. {model}")
            choice = input("Select model (1-4): ").strip()
            if choice in models:
                model_name = models[choice]
                print(f"Switching to {model_name}...")
                if model_name == 'opencv_fast':
                    detector = FastOpenCVDetector()
                else:
                    detector = HumanDetector(model_name)
        elif key == ord('s') and hasattr(detector, 'use_motion'):
            # Switch detection method for OpenCV detector
            detector.use_motion = not detector.use_motion
            method = "Motion Detection (Fast)" if detector.use_motion else "HOG Detection (Accurate)"
            print(f"Detection method: {method}")
    
    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()