# 🎥 Background Removal App

A professional AI-powered background removal application with real-time video processing, custom backgrounds, and privacy-controlled information display.

## ✨ Features

### 🤖 **AI-Powered Background Removal**
- Real-time human detection using MediaPipe
- Automatic background removal
- High-quality segmentation

### 🎨 **Background Customization**
- **Custom Background Images**: Upload your own images
- **Preset Backgrounds**: 4 professional backgrounds included
- **Color Backgrounds**: Solid color backgrounds with color picker
- **Automatic Aspect Ratio**: Backgrounds automatically match camera ratio

### 📋 **Background Information Display**
- **Employee Information**: Name, position, company, contact, location
- **3 Privacy Levels**:
  - **Low Privacy**: Name & Position only
  - **Medium Privacy**: Name, Position, Company & Location
  - **High Privacy**: All information displayed
- **Smart Text Rendering**: Automatic contrast based on background
- **Proportional Scaling**: Text scales with background size

### 🎛️ **Advanced Controls**
- **FPS Counter**: Real-time performance monitoring
- **Sticky Video Interface**: Video stays visible while scrolling
- **Professional Web Interface**: Modern, responsive design
- **Real-time Settings**: Instant updates without restart

## 🚀 Quick Start

### **Option 1: Run Executable (Recommended)**

1. **Navigate to the `dist` folder**
2. **Double-click `BackgroundRemovalApp.exe`**
3. **Web interface opens automatically in your browser**
4. **Start using AI background removal!**

### **Option 2: Development Mode**

If you want to run from source code:

1. **Activate virtual environment:**
   ```bash
   mediapipe_env\Scripts\activate
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run development server:**
   ```bash
   python run_web.py
   ```

4. **Open browser to:** `http://localhost:5000`

## 📁 Project Structure

```
project/
├── 📁 dist/                    # Distribution folder
│   ├── BackgroundRemovalApp.exe # Main executable
│   └── README.txt              # User instructions
├── 📁 backgrounds/             # Background images
│   ├── background.png
│   ├── background_2.png
│   ├── background_3.png
│   └── background_4.png
├── 📁 static/                  # Web assets
│   ├── css/style.css
│   └── js/app.js
├── 📁 templates/                   # Web templates
│   └── index.html
├── app.py                      # Main Flask application
├── detection.py                # AI detection logic
├── simple_launcher.py          # Executable launcher
├── run_web.py                  # Development server
└── requirements.txt            # Dependencies
```

## 🎯 How to Use

### **1. Starting the Application**

#### **Using Executable:**
- Double-click `dist/BackgroundRemovalApp.exe`
- Web interface opens automatically
- If browser doesn't open, go to: `http://localhost:5000`

#### **Using Development Mode:**
- Run `python run_web.py`
- Open browser to `http://localhost:5000`

### **2. Camera Setup**
- Click **"Start Camera"** button
- Allow camera access when prompted
- Position yourself in front of the camera
- AI will automatically detect and remove your background

### **3. Background Selection**

#### **Preset Backgrounds:**
- Click on any of the 4 preset background thumbnails
- Background changes instantly
- Click the ❌ button to remove preset background

#### **Custom Background:**
- Click **"Choose file"** under Custom Background Image
- Select your own image file
- Background updates automatically
- Click ❌ to remove custom background

#### **Color Background:**
- Use the color picker to select a solid color
- Color changes instantly
- Perfect for professional solid backgrounds

### **4. Background Information**

#### **Adding Information:**
- Fill in employee details (name, position, company, etc.)
- Select privacy level (Low/Medium/High)
- Toggle **"Show Information on Background"** to display

#### **Privacy Levels:**
- **Low Privacy**: Shows only Name & Position
- **Medium Privacy**: Shows Name, Position, Company & Location  
- **High Privacy**: Shows all information

### **5. Advanced Features**

#### **FPS Counter:**
- Toggle FPS display in upper left corner
- Monitor real-time performance
- Useful for performance optimization

#### **Sticky Video:**
- Video stays visible while scrolling
- Perfect for long control panels
- Automatically adjusts to screen size

## 🔧 System Requirements

### **Minimum Requirements:**
- **OS**: Windows 10/11 (64-bit)
- **RAM**: 4GB+ recommended
- **Storage**: 500MB free space
- **Camera**: Webcam or external camera
- **Browser**: Chrome, Firefox, Edge, or Safari

### **Recommended:**
- **RAM**: 8GB+ for optimal performance
- **CPU**: Multi-core processor
- **Camera**: HD webcam for best results
- **Lighting**: Good lighting for better AI detection

## 🛠️ Troubleshooting

### **Common Issues:**

#### **Camera Not Detected:**
- Ensure camera is connected and not used by other apps
- Check camera permissions in browser
- Try refreshing the page

#### **Browser Doesn't Open:**
- Manually navigate to: `http://localhost:5000`
- Check if port 5000 is available
- Try a different browser

#### **Poor Background Removal:**
- Ensure good lighting
- Use a solid background initially
- Position yourself clearly in frame
- Avoid busy backgrounds behind you

#### **Performance Issues:**
- Close other applications using camera
- Ensure good lighting
- Check FPS counter for performance
- Restart application if needed

### **Error Messages:**

#### **"Camera not accessible":**
- Close other apps using camera (Zoom, Teams, etc.)
- Check camera permissions
- Restart the application

#### **"MediaPipe model not found":**
- This shouldn't happen with the executable
- If using development mode, reinstall dependencies
- Check virtual environment activation

## 📦 Distribution

### **For End Users:**
- Copy the entire `dist` folder
- Run `BackgroundRemovalApp.exe`
- No additional installation required

### **For Developers:**
- Clone the repository
- Activate virtual environment
- Install dependencies from `requirements.txt`
- Run `python run_web.py`

## 🎨 Customization

### **Adding Custom Backgrounds:**
1. Add images to `backgrounds/` folder
2. Restart the application
3. New backgrounds appear in preset selection

### **Modifying Interface:**
- Edit `templates/index.html` for layout changes
- Edit `static/css/style.css` for styling
- Edit `static/js/app.js` for functionality

### **Privacy Settings:**
- Modify privacy levels in `app.py`
- Adjust information display logic
- Customize text positioning and styling

## 🔒 Privacy & Security

- **Local Processing**: All AI processing happens locally
- **No Data Collection**: No information sent to external servers
- **Camera Access**: Only used for real-time processing
- **Information Control**: Full control over displayed information

## 📞 Support

### **Getting Help:**
- Check the troubleshooting section above
- Review console output for error messages
- Ensure all system requirements are met
- Check camera and browser permissions

### **Performance Tips:**
- Use good lighting for better AI detection
- Close unnecessary applications
- Ensure stable internet connection (for web interface)
- Use HD camera for best results

## 🎉 Success!

Your Background Removal App is now ready to use! 

- ✅ **Professional AI background removal**
- ✅ **Custom backgrounds and colors**
- ✅ **Privacy-controlled information display**
- ✅ **Real-time performance monitoring**
- ✅ **Easy distribution and deployment**

**Enjoy your AI-powered professional video experience!** 🚀
