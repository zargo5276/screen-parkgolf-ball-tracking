#include "pch.h"
#include "calibration.hpp"

#include <fstream>
#include <iostream>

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

    camFile.close();
    distFile.close();
    return true;
}

bool loadRoiAndPerspective(const std::string& filePath, cv::Mat& matrix, cv::Rect& roi) {
    std::ifstream file(filePath);
    if (!file.is_open()) {
        std::cerr << "⚠️ ROI 파일 열기 실패: " << filePath << "\n";
        return false;
    }

    std::vector<cv::Point2f> points;
    float x, y;
    while (file >> x >> y) {
        points.emplace_back(x, y);
    }
    file.close();

    if (points.size() != 4) {
        std::cerr << "⚠️ ROI 파일에는 정확히 4개의 좌표가 필요합니다.\n";
        return false;
    }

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
    return true;
}
