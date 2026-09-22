import cv2 as cv

def open_camera():
    camera = cv.VideoCapture(0)
    if not camera.isOpened():
        print("Can not open camera.")
        exit()
    
    return camera

def main():
    camera = open_camera()
    while True:

        ret, frame = camera.read()
        # If frame read correctly ret set to True
        if not ret:
            print("Can not get video stream (frame). Exiting......")
            break

        print(frame[0,0])
        frame[100:150, 100:150] = [0, 0, 255]

        frame = cv.flip(frame, 1)

        # Display the frame
        cv.imshow('frame', frame)
        if cv.waitKey(1) == ord('q'):
            break

    # When everything is finished release the camera
    camera.release()
    cv.destroyAllWindows()

if __name__ == "__main__":
    main()