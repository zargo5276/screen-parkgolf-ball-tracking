// roiWithPerspective.cpp
#include "pch.h"
#include "roiWithPerspective.hpp"

#include <opencv2/opencv.hpp>
#include <fstream>
#include <iostream>
#include <vector>

namespace {
    std::vector<cv::Point2f> points;

    void mouseCallback(int event, int x, int y, int, void*) {
        if (event == cv::EVENT_LBUTTONDOWN && points.size() < 4) {
            points.emplace_back(static_cast<float>(x), static_cast<float>(y));
        }
    }

    bool loadCalibrationTxt(const std::string& dir, cv::Mat& cameraMatrix, cv::Mat& distCoeffs) {
        std::ifstream camFile(dir + "/camera_matrix.txt");
        std::ifstream distFile(dir + "/dist_coeffs.txt");

        if (!camFile.is_open() || !distFile.is_open()) {
            std::cerr << "⚠️ .txt 파일을 열 수 없습니다.\n";
            return false;
        }

        cameraMatrix = cv::Mat(3, 3, CV_64F);
        distCoeffs = cv::Mat(1, 5, CV_64F);

        for (int i = 0; i < 3; ++i)
            for (int j = 0; j < 3; ++j)
                camFile >> cameraMatrix.at<double>(i, j);

        for (int i = 0; i < 5; ++i)
            distFile >> distCoeffs.at<double>(0, i);

        return true;
    }
}

extern "C" EXPORT_API
int RunROIMode(const char* calibDir, const char* savePath) {
    cv::VideoCapture cap(0);
    if (!cap.isOpened()) {
        std::cerr << "⚠️ 카메라 열기 실패\n";
        return -1;
    }

    cv::Mat cameraMatrix, distCoeffs;
    if (!loadCalibrationTxt(calibDir, cameraMatrix, distCoeffs)) return -1;

    cv::namedWindow("ROI Setup", cv::WINDOW_NORMAL);
    cv::setMouseCallback("ROI Setup", mouseCallback);

    bool saved = false;
    cv::Mat matrix;
    cv::Rect roi;

    while (true) {
        cv::Mat frame;
        cap >> frame;
        if (frame.empty()) break;

        cv::Mat undistorted;
        cv::undistort(frame, undistorted, cameraMatrix, distCoeffs);
        cv::Mat display = undistorted.clone();

        for (size_t i = 0; i < points.size(); ++i) {
            cv::circle(display, points[i], 5, cv::Scalar(0, 255, 0), -1);
            cv::putText(display, std::to_string(i + 1), points[i] + cv::Point2f(5, 0),
                cv::FONT_HERSHEY_SIMPLEX, 0.5, cv::Scalar(0, 255, 0), 1);
        }

        if (points.size() == 4 && !saved) {
            int x_min = std::min({ points[0].x, points[1].x, points[2].x, points[3].x });
            int y_min = std::min({ points[0].y, points[1].y, points[2].y, points[3].y });
            int x_max = std::max({ points[0].x, points[1].x, points[2].x, points[3].x });
            int y_max = std::max({ points[0].y, points[1].y, points[2].y, points[3].y });
            roi = cv::Rect(x_min, y_min, x_max - x_min, y_max - y_min);

            std::vector<cv::Point2f> dst = {
                {0, 0},
                {static_cast<float>(roi.width), 0},
                {0, static_cast<float>(roi.height)},
                {static_cast<float>(roi.width), static_cast<float>(roi.height)}
            };
            matrix = cv::getPerspectiveTransform(points, dst);

            std::ofstream out(savePath);
            for (const auto& pt : points) {
                out << static_cast<int>(pt.x) << " " << static_cast<int>(pt.y) << "\n";
            }
            out.close();
            saved = true;
            std::cout << "✅ ROI 저장 완료\n";
        }

        if (saved && !matrix.empty()) {
            cv::Mat warped;
            cv::warpPerspective(undistorted, warped, matrix, roi.size());
            cv::putText(warped, "ESC: 종료 | R: 초기화", { 10, 30 },
                cv::FONT_HERSHEY_SIMPLEX, 0.6, cv::Scalar(0, 0, 255), 2);
            cv::imshow("ROI Setup", warped);
        }
        else {
            cv::imshow("ROI Setup", display);
        }

        int key = cv::waitKey(1);
        if (key == 27) break;
        if (key == 'r' || key == 'R') {
            points.clear();
            saved = false;
            matrix.release();
        }
    }

    cap.release();
    cv::destroyAllWindows();
    return 0;
}
