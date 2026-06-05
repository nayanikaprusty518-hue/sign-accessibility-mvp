import cv2
import numpy as np
import mediapipe as mp
from tensorflow.keras.models import load_model

print(">>> LOADING AI BRAIN...")
# Load the model and dictionary
model = load_model('isl_action_model.h5')
actions = np.load('actions.npy')

# Setup MediaPipe
mp_holistic = mp.solutions.holistic
mp_drawing = mp.solutions.drawing_utils

def mediapipe_detection(image, model):
    image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
    image.flags.writeable = False
    results = model.process(image)
    image.flags.writeable = True
    image = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)
    return image, results

def draw_styled_landmarks(image, results):
    # Draw left hand
    if results.left_hand_landmarks:
        mp_drawing.draw_landmarks(image, results.left_hand_landmarks, mp_holistic.HAND_CONNECTIONS, 
                                 mp_drawing.DrawingSpec(color=(121,22,76), thickness=2, circle_radius=4), 
                                 mp_drawing.DrawingSpec(color=(121,44,250), thickness=2, circle_radius=2))
    # Draw right hand
    if results.right_hand_landmarks:
        mp_drawing.draw_landmarks(image, results.right_hand_landmarks, mp_holistic.HAND_CONNECTIONS, 
                                 mp_drawing.DrawingSpec(color=(245,117,66), thickness=2, circle_radius=4), 
                                 mp_drawing.DrawingSpec(color=(245,66,230), thickness=2, circle_radius=2))

def extract_keypoints(results):
    # Extract EXACTLY 126 coordinates (21 points * 3D axes * 2 hands)
    lh = np.array([[res.x, res.y, res.z] for res in results.left_hand_landmarks.landmark]).flatten() if results.left_hand_landmarks else np.zeros(21*3)
    rh = np.array([[res.x, res.y, res.z] for res in results.right_hand_landmarks.landmark]).flatten() if results.right_hand_landmarks else np.zeros(21*3)
    return np.concatenate([lh, rh])

# Real-Time Logic Variables
sequence = []
threshold = 0.70 # AI must be 70% confident to show the word

print(">>> TURNING ON WEBCAM...")
cap = cv2.VideoCapture(0)

# Start MediaPipe
with mp_holistic.Holistic(min_detection_confidence=0.5, min_tracking_confidence=0.5) as holistic:
    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break

        # Detect hands
        image, results = mediapipe_detection(frame, holistic)
        draw_styled_landmarks(image, results)
        
        # Extract and compile 30 frames of data
        keypoints = extract_keypoints(results)
        sequence.append(keypoints)
        sequence = sequence[-30:] # Keep only the last 30 frames
        
        # When we have a full 30 frames (1 second of video), make a prediction!
        if len(sequence) == 30:
            # Predict the sign
            res = model.predict(np.expand_dims(sequence, axis=0), verbose=0)[0]
            confidence = res[np.argmax(res)]
            
            # Visualization Logic: Draw a banner if confident enough
            if confidence > threshold:
                current_word = actions[np.argmax(res)]
                
                # Draw top banner
                cv2.rectangle(image, (0,0), (640, 50), (245, 117, 16), -1)
                cv2.putText(image, f'{current_word} ({int(confidence*100)}%)', (15,35), 
                           cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2, cv2.LINE_AA)
            else:
                # If AI is unsure, just show tracking
                cv2.rectangle(image, (0,0), (640, 50), (50, 50, 50), -1)
                cv2.putText(image, 'Translating...', (15,35), 
                           cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2, cv2.LINE_AA)

        # Show to screen
        cv2.imshow('Sign Language Translator - Live MVP', image)

        # Press 'q' to quit
        if cv2.waitKey(10) & 0xFF == ord('q'):
            break
            
    cap.release()
    cv2.destroyAllWindows()