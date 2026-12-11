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

def can_draw(point, size, width, height):
    # Keep the whole brush below the status bar and inside the canvas.
    x, y = point
    radius = size // 2 + 1
    return radius <= x < width - radius and 105 + radius < y < height - radius

def drawing_preview(canvas, camera_frame, background):
    if background == 'Black':
        return canvas.copy()

    preview = camera_frame.copy()
    if background == 'Foggy':
        preview = cv.GaussianBlur(preview, (21, 21), 0)
        preview = cv.addWeighted(preview, 0.5, np.full_like(preview, 210), 0.5, 0)

    strokes = np.any(canvas != 0, axis=2)
    preview[strokes] = canvas[strokes]
    return preview

def main():
    camera = open_camera()
    detector = None

    try:
        ret, frame = camera.read()
        if not ret:
            print("Can not get video stream (frame). Exiting......")
            return

        model_path = Path(__file__).resolve().parent / 'hand_landmarker.task'
        detector = mp.tasks.vision.HandLandmarker.create_from_model_path(
            str(model_path)
        )

        canvas = np.zeros_like(frame)
        previous_point = None
        brush_color = (255, 255, 255)
        brush_size = 16

        erasing = False
        show_menu = False
        index_mode = False
        marker_down = False
        background = 'Black'

        while True:

            ret, frame = camera.read()
            # If frame read correctly ret set to True
            if not ret:
                print("Can not get video stream (frame). Exiting......")
                break

            frame = cv.flip(frame, 1)
            camera_frame = frame.copy()
            rgb_frame = cv.cvtColor(frame, cv.COLOR_BGR2RGB)
            mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb_frame)

            result = detector.detect(mp_image)
            if result.hand_landmarks:
                index_tip = result.hand_landmarks[0][8] # index finger
                thumb_tip = result.hand_landmarks[0][4] # thumb
                height, width = frame.shape[:2]

                thumb_x, thumb_y = detect_landmark(thumb_tip, width, height)
                index_x, index_y = detect_landmark(index_tip, width, height)

                dx = index_x - thumb_x
                dy = index_y - thumb_y
                distance = (dx**2 + dy**2)**0.5 # pythagorean theorem to find the hypotenuse

                pinching = distance < 70  #the space between the index finger and the thumb

                # Finger Colors, Index: Cyan, Thumb: magenta
                draw_landmark(frame, index_x, index_y, (255, 255, 0))
                draw_landmark(frame, thumb_x, thumb_y, (255, 0, 255))

                wants_to_draw = marker_down if index_mode else pinching

                if wants_to_draw and not show_menu and can_draw((index_x, index_y), brush_size, width, height):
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
                marker_down = False

            # copy the drawing so pointers don't leave permanent markings
            artwork_preview = drawing_preview(canvas, camera_frame, background)
            canvas_preview = artwork_preview.copy()
            cv.rectangle(canvas_preview, (0, 0), (canvas_preview.shape[1] - 1, 105), (30, 30, 30), -1)
            tool_name = 'Eraser' if erasing else 'Brush'
            cv.putText(canvas_preview, f'{tool_name} size; {brush_size} - smaller,  = larger | e: toggle', (10,30), cv.FONT_HERSHEY_SIMPLEX, 0.6, (255,255,255), 1, cv.LINE_AA)

            if result.hand_landmarks:
                if erasing:
                    cv.circle(canvas_preview, (index_x, index_y), brush_size // 2, (255, 255, 255), 1, cv.LINE_AA)
                else:
                    draw_landmark(canvas_preview, index_x, index_y, (255, 255, 0))
                draw_landmark(canvas_preview, thumb_x, thumb_y, (255, 0, 255))

            if show_menu:
                menu_lines = [
                    'AIR DRAW - CONTROLS / SETTINGS',
                    f'Background: {background}',
                    '5: Black   6: Camera   7: Foggy',
                    'Pinch: draw or erase',
                    'I: Switch pinch / index mode',
                    'Space: Marker up / down in index mode',
                    '1: White   2: Red   3:Green   4:Blue',
                    '-/=: Decrease / increase tool size',
                    'E: Switch brush / eraser',
                    'C: Clear canvas',
                    'S: Save artwork as PNG',
                    'M: Close this menu',
                    'Q: Quit',
                    'Drawing paused while menu is open'
                ]

                cv.rectangle(canvas_preview, (0, 0), (canvas_preview.shape[1] - 1, min(canvas_preview.shape[0] - 1, 25 + len(menu_lines) * 26)), (30, 30, 30), -1)
                for row, text in enumerate(menu_lines):
                    cv.putText(canvas_preview, text, (10, 25 + row * 26), cv.FONT_HERSHEY_SIMPLEX, .5, (255, 255, 255), 1, cv.LINE_AA)
            else:
                cv.putText(canvas_preview, f'M: Controls / Settings | Background: {background}', (10, 60), cv.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1, cv.LINE_AA)
                if index_mode:
                    marker_state = 'DOWN' if marker_down else 'UP'
                    mode_text = f'Index mode | Marker {marker_state} | Space: toggle'
                else:
                    mode_text = 'Pinch mode | I: switch mode'
                cv.putText(canvas_preview, mode_text, (10, 90), cv.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1, cv.LINE_AA)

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
            elif show_menu and key in (ord('5'), ord('6'), ord('7')):
                background = {ord('5'): 'Black', ord('6'): 'Camera', ord('7'): 'Foggy'}[key]
                marker_down = False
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
                    output_path = output_dir / f'airdraw_{timestamp}.png'

                    if cv.imwrite(str(output_path), artwork_preview):
                        print(f'Saved artwork: {output_path}')
                    else:
                        print('Could not save artwork')
                except (OSError, cv.error) as error:
                    print(f'Could not save artwork: {error}')
            elif key == ord('m'):
                show_menu = not show_menu
                marker_down = False
                previous_point = None
            elif key == ord('i'):
                index_mode = not index_mode
                marker_down = False
                previous_point = None
            elif key == ord(' ') and index_mode and not show_menu:
                marker_down = not marker_down
                previous_point = None

    finally:
        camera.release()
        cv.destroyAllWindows()
        if detector is not None:
            detector.close()

if __name__ == "__main__":
    main()
