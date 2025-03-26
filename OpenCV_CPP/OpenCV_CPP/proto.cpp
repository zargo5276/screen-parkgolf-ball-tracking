#include <opencv2/opencv.hpp>
#include <iostream>
#include <fstream>
#include <cmath>
#include <vector>
#include <filesystem>

using namespace cv;
using namespace std;

int main() {
    // 현재 실행 중인 파일의 디렉토리 가져오기
    string base_dir = std::filesystem::current_path().string();

    // 디렉토리 설정
    string video_path = base_dir + "/video/test_video_1.mp4";  
    string result_dir = base_dir + "/result";  
    string capture_dir = base_dir + "/capture";  

    // 디렉토리 생성 (예외 처리 추가)
    try {
        std::filesystem::create_directories(result_dir);
        std::filesystem::create_directories(capture_dir);
    } catch (const std::filesystem::filesystem_error& e) {
        cerr << "Filesystem error: " << e.what() << endl;
        return -1;
    }

    // 결과 파일 경로
    string result_file = result_dir + "/trajectory_and_speed.txt";

    // 비디오 파일 열기
    VideoCapture cap(video_path);
    if (!cap.isOpened()) {
        cerr << "Error: Could not open video file at " << video_path << endl;
        return -1;
    }

    vector<Point> trajectory;
    int frame_count = 0;
    double fps = cap.get(CAP_PROP_FPS);
    double time_interval = (fps > 0) ? (1.0 / fps) : 0;

    string state = "stationary";
    Mat captured_frames[3] = { Mat(), Mat(), Mat() };

    ofstream file(result_file);
    file << "Frame, X, Y, Speed (pixels/frame)\n";

    while (true) {
        Mat frame;
        bool ret = cap.read(frame);
        if (!ret) {
            cout << "End of video or error reading frame." << endl;
            break;
        }

        frame_count++;

        // 원형 탐지
        Mat gray;
        cvtColor(frame, gray, COLOR_BGR2GRAY);
        GaussianBlur(gray, gray, Size(9, 9), 2);

        vector<Vec3f> circles;
        HoughCircles(gray, circles, HOUGH_GRADIENT, 1.2, 30, 50, 30, 10, 50);

        Point current_position(-1, -1);
        if (!circles.empty()) {
            Vec3i c = circles[0];
            int x = c[0], y = c[1], radius = c[2];
            circle(frame, Point(x, y), radius, Scalar(0, 255, 0), 2);
            current_position = Point(x, y);
        }

        if (current_position.x != -1 && current_position.y != -1) {
            trajectory.push_back(current_position);

            double speed = 0.0;
            if (trajectory.size() > 1) {
                Point prev_position = trajectory[trajectory.size() - 2];
                int dx = current_position.x - prev_position.x;
                int dy = current_position.y - prev_position.y;
                speed = sqrt(dx * dx + dy * dy) / time_interval;
            }

            file << frame_count << ", " << current_position.x << ", " << current_position.y << ", " << speed << "\n";

            if (state == "stationary" && trajectory.size() > 10) {
                state = "moving";
                captured_frames[0] = frame.clone();
                imwrite(capture_dir + "/stationary_frame.jpg", frame);
            } else if (state == "moving" && trajectory.size() > 20) {
                state = "tracking";
                captured_frames[1] = frame.clone();
                imwrite(capture_dir + "/moving_frame.jpg", frame);
            } else if (state == "tracking" && trajectory.size() > 30) {
                captured_frames[2] = frame.clone();
                imwrite(capture_dir + "/tracking_frame.jpg", frame);
            }
        }

        for (size_t i = 1; i < trajectory.size(); i++) {
            line(frame, trajectory[i - 1], trajectory[i], Scalar(0, 0, 255), 2);
        }

        imshow("Trajectory and Speed", frame);
        if (waitKey(30) == 'q') break;
    }

    cap.release();
    destroyAllWindows();
    file.close();

    cout << "Trajectory and speed data saved to " << result_file << endl;
    return 0;
}
