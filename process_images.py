
import os
import cv2
import ultralytics
import numpy as np
import pandas as pd
import networkx as nx
from tqdm import tqdm
from IPython import display
from ultralytics import YOLO
from datetime import datetime
from scipy.spatial import distance


display.clear_output()
ultralytics.checks()


# Paths
val_path = './raw_images'
output_path = './output/'+f"output_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
model_path = './weights.pt'

os.mkdir(output_path)
print(f"✅ Output folder has been created. ({output_path})")

# Load YOLO model
model = YOLO(model_path)


# Undistortion placeholder
def undistort_image(img):
    return img


# Adjust distance and area thresholds for fisheye distortion
def adjust_distance_threshold(center, image_shape):
    
    img_center = (image_shape[1] // 2, image_shape[0] // 2)
    
    dist_from_center = distance.euclidean(center, img_center)
    max_dist = min(200 + dist_from_center * 0.1, 300)
    min_dist = max(20 - dist_from_center * 0.05, 10)
    
    area_ratio_thresh = max(0.3 - dist_from_center * 0.00005, 0.1)
    
    return min_dist, max_dist, area_ratio_thresh


# Normalize area for fisheye distortion
def normalize_area(area, center, image_shape):
    
    img_center = (image_shape[1] // 2, image_shape[0] // 2)
    dist_from_center = distance.euclidean(center, img_center)
    
    return area / (1 + dist_from_center * 0.0001)


# Estimate lighting based on average brightness
def estimate_lighting(image):
   
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    brightness = np.mean(gray)
    
    if brightness < 60:
      return "dim"
    elif brightness < 140:
      return "normal"
    else:
      return "bright"
    

# Heatmap generation
def create_density_heatmap(centers, shape, sigma=15):
    
    heatmap = np.zeros((shape[0], shape[1]), dtype=np.float32)
    
    for x, y in centers:
        if 0 <= x < shape[1] and 0 <= y < shape[0]:
            heatmap[y, x] += 1
    
    heatmap = cv2.GaussianBlur(heatmap, (0, 0), sigma)
    heatmap = cv2.normalize(heatmap, None, 0, 255, cv2.NORM_MINMAX, cv2.CV_8U)
    heatmap = cv2.applyColorMap(heatmap, cv2.COLORMAP_JET)
    
    return heatmap


# Store results for CSV
analytics_data = []


# Loop through validation images
for filename in tqdm(os.listdir(val_path)):
    
    if not filename.lower().endswith(('.jpg', '.jpeg', '.png')):
        continue

    try:
        parts = filename.split('_')
        room = parts[1]
        timestamp_raw = parts[2].split('.')[0]
        dt = datetime.strptime(timestamp_raw[:15], "%Y%m%dT%H%M%S")
        date = dt.strftime("%Y-%m-%d")
        time = dt.strftime("%H:%M")
    except:
        print(f"Skipping malformed filename: {filename}")
        continue

    image_path = os.path.join(val_path, filename)
    image = cv2.imread(image_path)
    image = undistort_image(image)

    # Estimate lighting condition
    lighting_status = estimate_lighting(image)

    results = model.predict(
        image,
        conf=0.25,
        iou=0.55,
        max_det=300,
        classes=0,
        verbose=False
    )
    result = results[0]

    boxes = result.boxes.xyxy.cpu().numpy() if result.boxes else []
    confs = result.boxes.conf.cpu().numpy() if result.boxes else []

    # Filter out junk detections
    filtered = [(box, conf) for box, conf in zip(boxes, confs) if conf > 0.2]
    boxes, confs = zip(*filtered) if filtered else ([], [])

    centers, bbox_coords, areas = [], [], []

    for i, box in enumerate(boxes):
        x1, y1, x2, y2 = map(int, box)
        conf = confs[i]
        label = f'person {conf:.2f}'

        cv2.rectangle(image, (x1, y1), (x2, y2), (0, 255, 0), 2)
        (tw, th), _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 1)
        cv2.rectangle(image, (x1, y1 - 20), (x1 + tw, y1), (0, 255, 0), -1)
        cv2.putText(image, label, (x1, y1 - 5), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 0), 1)

        center = [(x1 + x2) // 2, (y1 + y2) // 2]
        area = normalize_area((x2 - x1) * (y2 - y1), center, image.shape)
        centers.append(center)
        bbox_coords.append([x1, y1, x2, y2])
        areas.append(area)

    # Fisheye-aware grouping
    G = nx.Graph()        
    
    for i in range(len(centers)):
        G.add_node(i)
        
        for j in range(i + 1, len(centers)):
            min_dist, max_dist, area_ratio_thresh = adjust_distance_threshold(centers[i], image.shape)
            dist = distance.euclidean(centers[i], centers[j])
            area_ratio = min(areas[i], areas[j]) / max(areas[i], areas[j])
            if min_dist <= dist <= max_dist and area_ratio >= area_ratio_thresh:
                G.add_edge(i, j)


    groups = [list(g) for g in nx.connected_components(G) if len(g) > 1]


    for group in groups:
        x_min = min(bbox_coords[i][0] for i in group)
        y_min = min(bbox_coords[i][1] for i in group)
        x_max = max(bbox_coords[i][2] for i in group)
        y_max = max(bbox_coords[i][3] for i in group)
        cv2.rectangle(image, (x_min, y_min), (x_max, y_max), (255, 0, 0), 3)

    # Save outputs
    heatmap = create_density_heatmap(centers, image.shape[:2])
    base = os.path.splitext(filename)[0]
    cv2.imwrite(os.path.join(output_path, f'{base}_grouped.jpg'), image)
    cv2.imwrite(os.path.join(output_path, f'{base}_heatmap.jpg'), heatmap)

    # Log CSV data with lighting
    analytics_data.append({
        "Room Type": room,
        "date": date,
        "time": time,
        "datetime": dt,
        "Number of people": len(boxes),
        "Group": len(groups),
        "group_sizes": [len(g) for g in groups],
        "Lighting": lighting_status
    })


# Save analytics CSV
df = pd.DataFrame(analytics_data)
df.sort_values(by=['Room Type', 'datetime'], inplace=True)
timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
output_csv_path = f"{output_path}/analytics_{timestamp}.csv"
df.to_csv(output_csv_path, index=False)

print(f"✅ CSV saved to {output_csv_path}")

# Load the existing CSV
df = pd.read_csv(output_csv_path)

# Set random seed for reproducibility
np.random.seed(42)

# Add or update 'temperature' column (°C)
df['temperature'] = np.random.uniform(20.0, 28.0, size=len(df)).round(1)

# Add or update 'sound_level' column (dB)
df['sound_level'] = np.random.uniform(35.0, 75.0, size=len(df)).round(1)

# Overwrite the same file
df.to_csv(output_csv_path, index=False)

print("✅ Temperature and sound level columns added and file updated.")