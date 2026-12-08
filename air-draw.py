import cv2 as cv
import mediapipe as mp
import numpy as np
from pathlib import Path
from datetime import datetime

def open_camera():
    camera = cv.VideoCapture(0)
    if not camera.isOpened():
        print("Can not open camera.")
        exit()
    
    return camera

def detect_landmark(landmark, width, height):
    x = int(landmark.x * width)
    y = int(landmark.y * height)
    return x, y

def draw_landmark(frame, x, y, color):
    cv.circle(frame, (x, y), 8, (color), -1)

def main():
    camera = open_camera()
    ret, frame = camera.read()
    if not ret:
        print("Can not get video stream (frame). Exiting......")
        camera.release()
        cv.destroyAllWindows()
        return 

    detector = mp.tasks.vision.HandLandmarker.create_from_model_path(
        "hand_landmarker.task"
    )

    canvas = np.zeros_like(frame)
    previous_point = None
    brush_color = (255, 255, 255)
    brush_size = 16

    erasing = False


    while True:

        ret, frame = camera.read()
        # If frame read correctly ret set to True
        if not ret:
            print("Can not get video stream (frame). Exiting......")
            break

        frame = cv.flip(frame, 1)
        rgb_frame = cv.cvtColor(frame, cv.COLOR_BGR2RGB)
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb_frame)

        hovering_colors = False

        result = detector.detect(mp_image)
        if result.hand_landmarks:
            wrist = result.hand_landmarks[0][0] # second selects landmark
            index_tip = result.hand_landmarks[0][8] # index finger
            thumb_tip = result.hand_landmarks[0][4] # thumb
            height, width, channels = frame.shape

            wrist_x, wrist_y = detect_landmark(wrist, width, height)
            thumb_x, thumb_y = detect_landmark(thumb_tip, width, height)
            index_x, index_y = detect_landmark(index_tip, width, height)

            dx = index_x - thumb_x
            dy = index_y - thumb_y
            distance = (dx**2 + dy**2)**0.5 # pythagorean theorem to find the hypotenuse

            pinching = distance < 70  #the space between the index finger and the thumb
            print(pinching)

            hovering_colors = (
                10 <= index_x <= 110
                and 80 <= index_y <= 130
            )

            # Finger Colors, Index: Cyan, Thumb: magenta
            draw_landmark(frame, index_x, index_y, (255, 255, 0))
            draw_landmark(frame, thumb_x, thumb_y, (255, 0, 255))

            if pinching and not hovering_colors:
                current_point = (index_x, index_y)
                drawing_color = (0, 0, 0) if erasing else brush_color
                if previous_point is not None:
                    cv.line(canvas, previous_point, current_point, drawing_color, brush_size)

                else:
                    cv.circle(canvas, current_point, brush_size // 2, drawing_color, -1)

                previous_point = current_point
            else:  
                previous_point = None

        else:
            previous_point = None

        # copy the drawing so pointers don't leave permanent markings
        canvas_preview = canvas.copy()
        #temp tool
        tool_name = 'Eraser' if erasing else 'Brush'
        cv.putText(canvas_preview, f'{tool_name} size; {brush_size} - smaller,  = larger | e: toggle', (10,30), cv.FONT_HERSHEY_SIMPLEX, 0.6, (255,255,255), 1, cv.LINE_AA)

        button_color = (110, 110, 110) if hovering_colors else (70, 70, 70)

        # color menu button: top left corner to bottom right corner
        cv.rectangle(canvas_preview, (10, 80), (110, 130), button_color, -1)

        cv.putText(canvas_preview, 'Colors', (20, 112), cv.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1, cv.LINE_AA)

        if result.hand_landmarks:
            if erasing:
                cv.circle(canvas_preview, (index_x, index_y), brush_size // 2, (255, 255, 255), 1, cv.LINE_AA)
            else:
                draw_landmark(canvas_preview, index_x, index_y, (255, 255, 0))
            draw_landmark(canvas_preview, thumb_x, thumb_y, (255, 0, 255))

        # Display the frame
        cv.imshow('frame', frame)
        cv.imshow('canvas', canvas_preview)

        key = cv.waitKey(1)

        if key == ord('q'):
            break
        elif key == ord('c'):
            canvas.fill(0)
            previous_point = None
        elif key == ord('1'):
            brush_color = (255, 255, 255)  # White
            previous_point = None
        elif key == ord('2'):
            brush_color = (0, 0, 255)      # Red
            previous_point = None
        elif key == ord('3'):
            brush_color = (0, 255, 0)      # Green
            previous_point = None
        elif key == ord('4'):
            brush_color = (255, 0, 0)      # Blue
            previous_point = None
        elif key == ord('-'):
            brush_size = max(2,brush_size - 2)
            previous_point = None
        elif key == ord('='):
            brush_size = min(60, brush_size + 2)
            previous_point = None
        elif key == ord('e'):
            erasing = not erasing
            previous_point = None
        elif key == ord('s'):
            try:
                output_dir = Path(__file__).resolve().parent / 'artwork'
                output_dir.mkdir(exist_ok=True)

                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S_%f')
                output_path = output_dir / f'airdwar_{timestamp}.png'

                if cv.imwrite(str(output_path), canvas):
                    print(f'Saved artwork: {output_path}')
                else:
                    print('Could not save artwork')
            except (OSError, cv.error) as error:
                print(f'Cound not save artowrk: {error}')

    # When everything is finished release the camera
    camera.release()
    cv.destroyAllWindows()

if __name__ == "__main__":
    main()