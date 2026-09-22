import cv2 as cv
import mediapipe as mp

def open_camera():
    camera = cv.VideoCapture(0)
    if not camera.isOpened():
        print("Can not open camera.")
        exit()
    
    return camera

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
            wrist = result.hand_landmarks[0][8] # second selects landmark
            height, width, channels = frame.shape

            x = int(wrist.x * width)
            y = int(wrist.y * height)
            print("shape:", frame.shape, "wrist:", wrist.x, wrist.y, "pixels:", x, y) 
            cv.circle(frame, (x, y), 8, (0, 255, 0), -1)

        # Display the frame
        cv.imshow('frame', frame)
        if cv.waitKey(1) == ord('q'):
            break

    # When everything is finished release the camera
    camera.release()
    cv.destroyAllWindows()

if __name__ == "__main__":
    main()