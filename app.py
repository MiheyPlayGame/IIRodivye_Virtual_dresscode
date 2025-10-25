"""
Web Interface for Human Detection and Background Removal
======================================================

Flask web application that provides a web interface for the human detection system.
Features:
- Real-time video streaming with human detection
- Background removal with customizable backgrounds
- Model selection (MediaPipe or OpenCV)
- Real-time controls via web interface

Run with: python app.py
Access at: http://localhost:5000
"""

import cv2
import numpy as np
import mediapipe as mp
from flask import Flask, render_template, Response, jsonify, request, send_from_directory
import threading
import time
import base64
from io import BytesIO
from PIL import Image
import json
import os

# Import our detection classes
from detection import HumanDetector, FastOpenCVDetector

app = Flask(__name__)

class WebDetectionSystem:
    def __init__(self):
        self.detector = None
        self.cap = None
        self.current_model = "selfie_segmentation"
        self.show_background_removal = True
        self.background_image = None
        self.background_color = [0, 255, 0]  # Green background (BGR format)
        self.is_running = False
        self.lock = threading.Lock()
        
        # FPS tracking
        self.fps_counter = 0
        self.fps_start_time = time.time()
        self.current_fps = 0
        self.show_fps = False
        
        # Background information
        self.employee_name = ""
        self.employee_position = ""
        self.company_name = ""
        self.contact_info = ""
        self.location = ""
        self.privacy_level = "medium"
        self.show_info = False
        
        # Initialize with default model
        self._initialize_detector()
        
    def _initialize_detector(self):
        """Initialize the detector with current model"""
        try:
            if self.current_model == 'opencv_fast':
                self.detector = FastOpenCVDetector()
            else:
                self.detector = HumanDetector(self.current_model)
            print(f"Detector initialized with model: {self.current_model}")
        except Exception as e:
            print(f"Error initializing detector: {e}")
            # Fallback to selfie segmentation
            self.current_model = "selfie_segmentation"
            self.detector = HumanDetector("selfie_segmentation")
    
    def start_camera(self):
        """Start the camera capture"""
        if self.cap is None or not self.cap.isOpened():
            self.cap = cv2.VideoCapture(0)
            if not self.cap.isOpened():
                # Try different camera indices
                for i in range(1, 5):
                    self.cap = cv2.VideoCapture(i)
                    if self.cap.isOpened():
                        break
                if not self.cap.isOpened():
                    raise Exception("Could not open camera")
        
        self.is_running = True
        print("Camera started")
    
    def stop_camera(self):
        """Stop the camera capture"""
        self.is_running = False
        if self.cap:
            self.cap.release()
            self.cap = None
        print("Camera stopped")
    
    def get_frame(self):
        """Get a single frame with detection applied"""
        if not self.cap or not self.cap.isOpened():
            return None
            
        ret, frame = self.cap.read()
        if not ret:
            return None
        
        # Update FPS counter
        self.update_fps()
        
        with self.lock:
            # Get human mask
            mask = self.detector.detect_human(frame)
            
            if self.show_background_removal and mask is not None:
                # Remove background
                if self.background_image is not None:
                    # Crop background to match camera aspect ratio
                    cropped_background = self.crop_background_to_camera_ratio(self.background_image.copy(), frame)
                    # Use custom background image with information
                    background_with_info = self.draw_background_info(cropped_background)
                    result = self.detector.remove_background(frame, mask, background_with_info)
                else:
                    # Use solid color background with information
                    background = np.full_like(frame, self.background_color)
                    background_with_info = self.draw_background_info(background)
                    result = self.detector.remove_background(frame, mask, background_with_info)
            else:
                result = frame
            
            return result, mask
    
    def change_model(self, model_name):
        """Change the detection model"""
        with self.lock:
            self.current_model = model_name
            self._initialize_detector()
    
    def toggle_background_removal(self):
        """Toggle background removal on/off"""
        with self.lock:
            self.show_background_removal = not self.show_background_removal
    
    def set_background_color(self, color):
        """Set background color (RGB) and convert to BGR for OpenCV"""
        with self.lock:
            # Convert RGB to BGR for OpenCV
            if len(color) == 3:
                self.background_color = [color[2], color[1], color[0]]  # BGR format
            else:
                self.background_color = [0, 255, 0]  # Default green
    
    def set_background_image(self, image_data):
        """Set background image from base64 data"""
        try:
            # Decode base64 image
            image_bytes = base64.b64decode(image_data.split(',')[1])
            image = Image.open(BytesIO(image_bytes))
            self.background_image = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)
            print("Background image set successfully")
        except Exception as e:
            print(f"Error setting background image: {e}")
    
    def clear_custom_background(self):
        """Clear custom background image to use color background"""
        with self.lock:
            self.background_image = None
            print("Custom background image cleared, using color background")
    
    def set_preset_background(self, filename):
        """Set background from preset images"""
        try:
            if filename == "disable":
                # Clear preset background to use color
                self.background_image = None
                print("Preset background disabled, using color background")
                return True
            
            background_path = os.path.join('backgrounds', filename)
            if os.path.exists(background_path):
                self.background_image = cv2.imread(background_path)
                print(f"Preset background {filename} loaded successfully")
                return True
            else:
                print(f"Background file {filename} not found")
                return False
        except Exception as e:
            print(f"Error loading preset background: {e}")
            return False
    
    def toggle_fps_display(self):
        """Toggle FPS display on/off"""
        with self.lock:
            self.show_fps = not self.show_fps
    
    def update_fps(self):
        """Update FPS counter"""
        with self.lock:
            self.fps_counter += 1
            current_time = time.time()
            elapsed_time = current_time - self.fps_start_time
            
            # Calculate FPS every second
            if elapsed_time >= 1.0:
                self.current_fps = self.fps_counter / elapsed_time
                self.fps_counter = 0
                self.fps_start_time = current_time
    
    def set_background_info(self, employee_name, employee_position, company_name, contact_info, location, privacy_level, show_info):
        """Set background information properties"""
        with self.lock:
            self.employee_name = employee_name
            self.employee_position = employee_position
            self.company_name = company_name
            self.contact_info = contact_info
            self.location = location
            self.privacy_level = privacy_level
            self.show_info = show_info
    
    def crop_background_to_camera_ratio(self, background, camera_frame):
        """Crop background to match camera aspect ratio"""
        if background is None or camera_frame is None:
            return background
        
        bg_height, bg_width = background.shape[:2]
        cam_height, cam_width = camera_frame.shape[:2]
        
        # Calculate aspect ratios
        bg_ratio = bg_width / bg_height
        cam_ratio = cam_width / cam_height
        
        # If ratios are already the same, return original
        if abs(bg_ratio - cam_ratio) < 0.01:
            return background
        
        # Calculate crop dimensions to match camera ratio
        if bg_ratio > cam_ratio:
            # Background is wider, crop width
            new_width = int(bg_height * cam_ratio)
            start_x = (bg_width - new_width) // 2
            cropped = background[:, start_x:start_x + new_width]
        else:
            # Background is taller, crop height
            new_height = int(bg_width / cam_ratio)
            start_y = (bg_height - new_height) // 2
            cropped = background[start_y:start_y + new_height, :]
        
        return cropped

    def draw_background_info(self, background):
        """Draw background information on background image"""
        if not self.show_info or background is None:
            return background
        
        height, width = background.shape[:2]
        
        try:
            from PIL import Image, ImageDraw, ImageFont
            import numpy as np
            
            # Convert OpenCV background to PIL Image
            background_rgb = cv2.cvtColor(background, cv2.COLOR_BGR2RGB)
            pil_image = Image.fromarray(background_rgb)
            draw = ImageDraw.Draw(pil_image)
            
            # Calculate font size based on background dimensions
            # Use a percentage of the smaller dimension for consistent scaling
            min_dimension = min(height, width)
            font_size = max(16, int(min_dimension * 0.06))  # 6% of smaller dimension (2x bigger), minimum 16px
            
            try:
                font = ImageFont.truetype("arial.ttf", font_size)
            except:
                try:
                    font = ImageFont.truetype("DejaVuSans.ttf", font_size)
                except:
                    font = ImageFont.load_default()
            
            # Prepare information text based on privacy level
            info_lines = []
            
            if self.privacy_level == "low":
                # Low privacy - show only name and position
                if self.employee_name:
                    info_lines.append(f"Name: {self.employee_name}")
                if self.employee_position:
                    info_lines.append(f"Position: {self.employee_position}")
            elif self.privacy_level == "medium":
                # Medium privacy - show name, position, company, and location
                if self.employee_name:
                    info_lines.append(f"Name: {self.employee_name}")
                if self.employee_position:
                    info_lines.append(f"Position: {self.employee_position}")
                if self.company_name:
                    info_lines.append(f"Company: {self.company_name}")
                if self.location:
                    info_lines.append(f"Location: {self.location}")
            else:  # high privacy
                # High privacy - show all information
                if self.employee_name:
                    info_lines.append(f"Name: {self.employee_name}")
                if self.employee_position:
                    info_lines.append(f"Position: {self.employee_position}")
                if self.company_name:
                    info_lines.append(f"Company: {self.company_name}")
                if self.contact_info:
                    info_lines.append(f"Contact: {self.contact_info}")
                if self.location:
                    info_lines.append(f"Location: {self.location}")
            
            if not info_lines:
                return background
            
            # Position at top-left corner
            start_x = 20
            start_y = 20
            
            # Draw each line with proper spacing to prevent intersection
            for i, line in enumerate(info_lines):
                # Get text size for this line
                bbox = draw.textbbox((0, 0), line, font=font)
                text_width = bbox[2] - bbox[0]
                text_height = bbox[3] - bbox[1]
                
                # Calculate position for this line with proportional spacing
                line_spacing = max(10, int(font_size * 0.6))  # 60% of font size for spacing
                y_pos = start_y + (i * (text_height + line_spacing))
                
                # Get background color at text position to determine contrast
                # Sample a small area around the text position
                sample_x = max(0, min(start_x, width - 10))
                sample_y = max(0, min(y_pos, height - 10))
                
                # Get average color of background in that area
                try:
                    # Sample a 10x10 area around the text position
                    sample_area = pil_image.crop((sample_x, sample_y, min(sample_x + 10, width), min(sample_y + 10, height)))
                    # Get average color
                    avg_color = sample_area.resize((1, 1)).getpixel((0, 0))
                    
                    # Calculate luminance to determine if background is light or dark
                    luminance = (0.299 * avg_color[0] + 0.587 * avg_color[1] + 0.114 * avg_color[2])
                    
                    # Choose text color based on background luminance
                    if luminance > 128:  # Light background
                        text_color = (0, 0, 0)  # Black text
                    else:  # Dark background
                        text_color = (255, 255, 255)  # White text
                except:
                    # Fallback to white text if sampling fails
                    text_color = (255, 255, 255)
                
                # Draw text with contrasting color (no background)
                draw.text((start_x, y_pos), line, font=font, fill=text_color)
            
            # Convert back to OpenCV format
            background_rgb = np.array(pil_image)
            background = cv2.cvtColor(background_rgb, cv2.COLOR_RGB2BGR)
            
        except ImportError:
            # Fallback to OpenCV if PIL is not available
            font = cv2.FONT_HERSHEY_SIMPLEX
            # Calculate font scale based on background dimensions
            min_dimension = min(height, width)
            font_scale = max(0.8, min_dimension / 200.0)  # 2x bigger scale with image size
            thickness = max(1, int(font_scale * 3))  # Thickness proportional to scale
            
            # Draw each line at top-left corner with proportional spacing
            line_spacing = max(20, int(font_scale * 50))  # Proportional spacing
            y_offset = line_spacing
            for line in info_lines:
                # Sample background color to determine contrast
                try:
                    # Sample a small area around the text position
                    sample_x = max(0, min(20, width - 10))
                    sample_y = max(0, min(y_offset, height - 10))
                    
                    # Get average color of background in that area
                    sample_area = background[sample_y:sample_y+10, sample_x:sample_x+10]
                    avg_color = np.mean(sample_area, axis=(0, 1))
                    
                    # Calculate luminance to determine if background is light or dark
                    luminance = (0.299 * avg_color[2] + 0.587 * avg_color[1] + 0.114 * avg_color[0])  # BGR to RGB
                    
                    # Choose text color based on background luminance
                    if luminance > 128:  # Light background
                        color = (0, 0, 0)  # Black text
                    else:  # Dark background
                        color = (255, 255, 255)  # White text
                except:
                    # Fallback to white text if sampling fails
                    color = (255, 255, 255)
                
                cv2.putText(background, line, (20, y_offset), font, font_scale, color, thickness)
                y_offset += line_spacing  # Proportional spacing between lines
        
        return background
    
    

# Global detection system instance
detection_system = WebDetectionSystem()

def generate_frames():
    """Generate video frames for streaming"""
    while detection_system.is_running:
        frame_data = detection_system.get_frame()
        if frame_data is None:
            continue
            
        result, mask = frame_data
        
        # Encode frame as JPEG
        ret, buffer = cv2.imencode('.jpg', result, [cv2.IMWRITE_JPEG_QUALITY, 85])
        if not ret:
            continue
            
        frame_bytes = buffer.tobytes()
        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')
        
        time.sleep(0.03)  # ~30 FPS

@app.route('/')
def index():
    """Main page"""
    return render_template('index.html')

@app.route('/video_feed')
def video_feed():
    """Video streaming route"""
    return Response(generate_frames(),
                   mimetype='multipart/x-mixed-replace; boundary=frame')

@app.route('/start_camera', methods=['POST'])
def start_camera():
    """Start camera"""
    try:
        detection_system.start_camera()
        return jsonify({'status': 'success', 'message': 'Camera started'})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)})

@app.route('/stop_camera', methods=['POST'])
def stop_camera():
    """Stop camera"""
    try:
        detection_system.stop_camera()
        return jsonify({'status': 'success', 'message': 'Camera stopped'})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)})

@app.route('/change_model', methods=['POST'])
def change_model():
    """Change detection model"""
    try:
        data = request.get_json()
        model = data.get('model', 'selfie_segmentation')
        detection_system.change_model(model)
        return jsonify({'status': 'success', 'message': f'Model changed to {model}'})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)})

@app.route('/toggle_background', methods=['POST'])
def toggle_background():
    """Toggle background removal"""
    try:
        detection_system.toggle_background_removal()
        status = 'ON' if detection_system.show_background_removal else 'OFF'
        return jsonify({'status': 'success', 'message': f'Background removal: {status}'})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)})

@app.route('/set_background_color', methods=['POST'])
def set_background_color():
    """Set background color"""
    try:
        data = request.get_json()
        color = data.get('color', [0, 255, 0])
        detection_system.set_background_color(color)
        return jsonify({'status': 'success', 'message': 'Background color updated'})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)})

@app.route('/set_background_image', methods=['POST'])
def set_background_image():
    """Set background image"""
    try:
        data = request.get_json()
        image_data = data.get('image')
        if image_data:
            detection_system.set_background_image(image_data)
            return jsonify({'status': 'success', 'message': 'Background image updated'})
        else:
            return jsonify({'status': 'error', 'message': 'No image data provided'})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)})

@app.route('/get_status', methods=['GET'])
def get_status():
    """Get current system status"""
    return jsonify({
        'model': detection_system.current_model,
        'background_removal': detection_system.show_background_removal,
        'camera_running': detection_system.is_running,
        'background_color': detection_system.background_color,
        'show_fps': detection_system.show_fps,
        'current_fps': round(detection_system.current_fps, 1),
        'employee_name': detection_system.employee_name,
        'employee_position': detection_system.employee_position,
        'company_name': detection_system.company_name,
        'contact_info': detection_system.contact_info,
        'location': detection_system.location,
        'privacy_level': detection_system.privacy_level,
        'show_info': detection_system.show_info,
    })

@app.route('/backgrounds/<filename>')
def serve_background(filename):
    """Serve background images"""
    return send_from_directory('backgrounds', filename)

@app.route('/set_preset_background', methods=['POST'])
def set_preset_background():
    """Set preset background image"""
    try:
        data = request.get_json()
        filename = data.get('filename')
        if filename:
            success = detection_system.set_preset_background(filename)
            if success:
                return jsonify({'status': 'success', 'message': f'Background {filename} loaded'})
            else:
                return jsonify({'status': 'error', 'message': f'Background {filename} not found'})
        else:
            return jsonify({'status': 'error', 'message': 'No filename provided'})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)})

@app.route('/toggle_fps', methods=['POST'])
def toggle_fps():
    """Toggle FPS display"""
    try:
        detection_system.toggle_fps_display()
        status = 'ON' if detection_system.show_fps else 'OFF'
        return jsonify({'status': 'success', 'message': f'FPS display: {status}'})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)})

@app.route('/clear_custom_background', methods=['POST'])
def clear_custom_background():
    """Clear custom background image"""
    try:
        detection_system.clear_custom_background()
        return jsonify({'status': 'success', 'message': 'Custom background removed, using color background'})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)})

@app.route('/set_background_info', methods=['POST'])
def set_background_info():
    """Set background information"""
    try:
        data = request.get_json()
        employee_name = data.get('employee_name', '')
        employee_position = data.get('employee_position', '')
        company_name = data.get('company_name', '')
        contact_info = data.get('contact_info', '')
        location = data.get('location', '')
        privacy_level = data.get('privacy_level', 'medium')
        show_info = data.get('show_info', False)
        
        detection_system.set_background_info(employee_name, employee_position, company_name, contact_info, location, privacy_level, show_info)
        return jsonify({'status': 'success', 'message': 'Background information updated'})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)})


if __name__ == '__main__':
    print("Starting Human Detection Web Interface...")
    print("Available at: http://localhost:5000")
    print("Press Ctrl+C to stop")
    
    try:
        app.run(host='0.0.0.0', port=5000, debug=True, threaded=True)
    except KeyboardInterrupt:
        print("\nShutting down...")
        detection_system.stop_camera()
    except Exception as e:
        print(f"Error starting web interface: {e}")
