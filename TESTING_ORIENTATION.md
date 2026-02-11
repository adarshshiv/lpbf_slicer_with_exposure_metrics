# Testing the 3D Orientation Feature

## Quick Test Instructions

### Step 1: Clear Your Browser Cache
The 3D orientation feature is brand new, so you need to refresh cached JavaScript:

- **Chrome/Edge**: Press `Cmd+Shift+R` (Mac) or `Ctrl+Shift+R` (Windows)
- **Firefox**: Press `Cmd+Shift+R` (Mac) or `Ctrl+F5` (Windows)
- **Safari**: Press `Cmd+Option+R`

### Step 2: Open Browser Console
Before uploading, open the developer console to see any errors:

-  **Chrome/Edge/Firefox**: Press `F12` or `Cmd+Option+I` (Mac)
-Right-click → "Inspect" → Click "Console" tab

### Step 3: Navigate to Application
Go to: **http://localhost:8000**

### Step 4: Upload an STL File
**IMPORTANT**: The 3D orientation section ONLY appears AFTER you upload a file!

1. Drag and drop an STL file OR click "Browse Files"
2. Wait for upload to complete
3. Watch the console for messages starting with `[3D Viewer]`

### Expected Console Output
```
[3D Viewer] Initializing with session: <uuid>
[3D Viewer] Viewer instance created
[3D Viewer] Loading STL from: /static/uploads/<uuid>.stl
[3D Viewer] STL loaded successfully
[3D Viewer] Orientation section visible
[3D Viewer] Initial preview complete
```

### Step 5: Look for the Orientation Section
After upload, scroll down. You should see:

```
🔄 Model Orientation
Optimize build orientation to minimize support structures

[3D Viewer showing your model]

Rotate X: 0°  [slider]
Rotate Y: 0°  [slider]
Rotate Z: 0°  [slider]

[Reset to Original] [Apply Rotation]

Estimated Overhang: —
Supports Required: —
Support Area: —
```

## Troubleshooting

### "I don't see the orientation section"
- **Have you uploaded a file?** The section starts hidden and only shows after upload
- **Did the console show errors?** Check the Console tab for red error messages
- **Did you hard refresh?** Clear the cache with Cmd+Shift+R

### "I see errors about THREE is not defined"
- The Three.js CDN might be blocked
- Check your network connection
- Try opening http://localhost:8000 in a different browser

### "The 3D viewer is black/empty"
- The STL might not have loaded
- Check the console for 404 errors on `/static/uploads/<id>.stl`
- Try uploading a different STL file

### "I can't rotate the model"
- Use your mouse to orbit the camera (click and drag in the 3D viewer)
- Use the sliders to  rotate the model itself (different from camera)
- Zoom with scroll wheel

## Test STL Files
If you need a test file, any STL will work. Common test models:
- Cube.stl
- Sphere.stl  
- Any CAD export

## What to Report
If it still doesn't work, please copy the **entire console output** (especially errors in red) and share it with me!
