import cv2 as cv
import mediapipe as mp

def open_camera():
    camera = cv.VideoCapture(0)
    if not camera.isOpened():
        print("Can not open camera.")
        exit()
    
    return camera

def draw_landmarks(frame, landmark, width, height):
    x = int(landmark.x * width)
    y = int(landmark.y * height)
    cv.circle(frame, (x, y), 8, (0, 255, 0), -1)
    return x, y

def main():
    camera = open_camera()
    detector = mp.tasks.vision.HandLandmarker.create_from_model_path(
        "hand_landmarker.task"
    )
    while True:

        ret, frame = camera.read()
        # If frame read correctly ret set to True
        if not ret:
            print("Can not get video stream (frame). Exiting......")
            break

        frame = cv.flip(frame, 1)
        rgb_frame = cv.cvtColor(frame, cv.COLOR_BGR2RGB)
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb_frame)

        result = detector.detect(mp_image)
        if result.hand_landmarks:
            wrist = result.hand_landmarks[0][0] # second selects landmark
            index_tip = result.hand_landmarks[0][8] # index finger
            thumb_tip = result.hand_landmarks[0][4] # thumb
            height, width, channels = frame.shape

            draw_landmarks(frame, wrist, width, height)
            draw_landmarks(frame, thumb_tip, width, height)
            draw_landmarks(frame, index_tip, width, height)

            thumb_x, thumb_y = draw_landmarks(frame, thumb_tip, width, height)
            index_x, index_y = draw_landmarks(frame, index_tip, width, height)

            dx = index_x - thumb_x
            dy = index_y - thumb_y
            distance = (dx**2 + dy**2)**0.5 # pythagorean theorem to find the hypotenuse
            #print(distance)

            pinching = distance < 60
            print(pinching)

        # Display the frame
        cv.imshow('frame', frame)
        if cv.waitKey(1) == ord('q'):
            break

    # When everything is finished release the camera
    camera.release()
    cv.destroyAllWindows()

if __name__ == "__main__":
    main()