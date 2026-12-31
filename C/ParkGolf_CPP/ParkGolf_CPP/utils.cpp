#include "pch.h"
#include "utils.hpp"
#include <cmath>

cv::Mat toGrayscale(const cv::Mat& image) {
    CV_Assert(image.type() == CV_8UC3); // BGR 3채널
    cv::Mat gray(image.rows, image.cols, CV_8UC1);

    for (int y = 0; y < image.rows; ++y) {
        for (int x = 0; x < image.cols; ++x) {
            const cv::Vec3b& bgr = image.at<cv::Vec3b>(y, x);
            uchar grayVal = static_cast<uchar>(0.114 * bgr[0] + 0.587 * bgr[1] + 0.299 * bgr[2]);
            gray.at<uchar>(y, x) = grayVal;
        }
    }
    return gray;
}

double calcDistance(const cv::Point& p1, const cv::Point& p2) {
    return std::hypot(p2.x - p1.x, p2.y - p1.y);
}

cv::Point getAverageCenter(const std::vector<cv::Point>& positions) {
    if (positions.empty()) return cv::Point(0, 0);
    int sumX = 0, sumY = 0;
    for (const auto& pt : positions) {
        sumX += pt.x;
        sumY += pt.y;
    }
    return cv::Point(sumX / positions.size(), sumY / positions.size());
}

double calcAngleDeg(const cv::Point& p1, const cv::Point& p2) {
    double dx = static_cast<double>(p2.x - p1.x);
    double dy = static_cast<double>(p1.y - p2.y); // 상단 기준으로 위가 +
    double angleRad = std::atan2(dx, dy);
    return angleRad * 180.0 / CV_PI;
}

std::string getDirectionText(double angle) {
    if (-22.5 < angle && angle <= 22.5) return "Left";
    else if (22.5 < angle && angle <= 67.5) return "Forward-Left";
    else if (67.5 < angle && angle <= 112.5) return "Forward";
    else if (112.5 < angle && angle <= 157.5) return "Forward-Right";
    else if (angle > 157.5 || angle <= -157.5) return "Right";
    else if (-157.5 < angle && angle <= -112.5) return "Backward-Right";
    else if (-112.5 < angle && angle <= -67.5) return "Backward";
    else if (-67.5 < angle && angle <= -22.5) return "Backward-Left";
    else return "Unknown";
}
