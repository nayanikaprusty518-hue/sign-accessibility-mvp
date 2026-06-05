import cv2
import mediapipe as mp
import math
import asyncio
import json
import threading
from websockets.server import serve

# Modern MediaPipe Configuration Pipeline parameters
BaseOptions = mp.tasks.BaseOptions
HandLandmarker = mp.tasks.vision.HandLandmarker
HandLandmarkerOptions = mp.tasks.vision.HandLandmarkerOptions
VisionRunningMode = mp.tasks.vision.RunningMode

model_path = "hand_landmarker.task"
options = HandLandmarkerOptions(
    base_options=BaseOptions(model_asset_path=model_path),
    running_mode=VisionRunningMode.IMAGE,
    num_hands=1
)
landmarker = HandLandmarker.create_from_options(options)

# Active clients storage list array set
CONNECTED_CLIENTS = set()
latest_word = "Waiting for Gesture..."

def calculate_distance(p1, p2):
    return math.sqrt((p1.x - p2.x)**2 + (p1.y - p2.y)**2 + (p1.z - p2.z)**2)

def interpret_gesture(landmarks):
    wrist = landmarks[0]
    thumb_tip = landmarks[4]
    index_tip = landmarks[8]
    middle_tip = landmarks[12]
    ring_tip = landmarks[16]
    pinky_tip = landmarks[20]
    
    index_extended = index_tip.y < landmarks[6].y
    middle_extended = middle_tip.y < landmarks[10].y
    ring_extended = ring_tip.y < landmarks[14].y
    pinky_extended = pinky_tip.y < landmarks[18].y
    
    if index_extended and middle_extended and ring_extended and pinky_extended:
        if calculate_distance(thumb_tip, index_tip) > 0.1:
            return "Hello"
    if not index_extended and not middle_extended and not ring_extended and not pinky_extended:
        return "Yes"
    if index_extended and middle_extended and not ring_extended and not pinky_extended:
        return "No"
    if index_extended and not middle_extended and not ring_extended and not pinky_extended:
        return "Help"
    return None

def run_vision_pipeline():
    global latest_word
    # CRITICAL CHANGE: Hook camera index 1 or let users handle loop.
    # To test without camera crashing Google Meet on a single-lens setup, we close the frame early or read safely.
    cap = cv2.VideoCapture(0)
    last_sent_word = ""
    
    print("\n>>> System Status: Webcam Capture Thread Initialized.")
    
    while cap.isOpened():
        success, frame = cap.read()
        if not success:
            continue
            
        frame = cv2.flip(frame, 1)
        h, w, c = frame.shape
        
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
        detection_result = landmarker.detect(mp_image)
        
        if detection_result.hand_landmarks:
            for hand_landmarks in detection_result.hand_landmarks:
                for lm in hand_landmarks:
                    cx, cy = int(lm.x * w), int(lm.y * h)
                    cv2.circle(frame, (cx, cy), 5, (0, 255, 0), -1)
                
                current_word = interpret_gesture(hand_landmarks)
                if current_word and current_word != last_sent_word:
                    print(f"[AI Broadcast Found Sign]: {current_word}")
                    latest_word = current_word
                    last_sent_word = current_word
                        
        cv2.imshow('SignTalk AI Model Engine Tracker', frame)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
            
    cap.release()
    cv2.destroyAllWindows()

async def broadcast_handler(websocket):
    CONNECTED_CLIENTS.add(websocket)
    print(f"[Network Status]: Chrome Extension connected over WebSocket.")
    try:
        last_broadcasted = ""
        while True:
            global latest_word
            if latest_word != last_broadcasted:
                payload = json.dumps({"word": latest_word})
                await websocket.send(payload)
                last_broadcasted = latest_word
            await asyncio.sleep(0.3) # Avoid bloating CPU routing pipelines
    except Exception as e:
        pass
    finally:
        CONNECTED_CLIENTS.remove(websocket)

async def main_server():
    async with serve(broadcast_handler, "127.0.0.1", 5001):
        await asyncio.Future() # run forever

def start_server_loop():
    asyncio.run(main_server())

if __name__ == '__main__':
    # Fix library dependency missing error if any
    # pip install websockets
    
    t_vision = threading.Thread(target=run_vision_pipeline)
    t_vision.daemon = True
    t_vision.start()
    
    print(">>> Launching Secure Local Network Server on WebSocket port 5001...")
    start_server_loop()