#include "pch.h"
#include "vision.hpp"
#include <numeric>

bool detectBallByShape(const cv::Mat& grayImg, cv::Point& centerOut) {
    cv::Mat blur;
    cv::GaussianBlur(grayImg, blur, cv::Size(5, 5), 1.5);

    std::vector<cv::Vec3f> circles;
    cv::HoughCircles(blur, circles, cv::HOUGH_GRADIENT, 1.2, 30, 100, 15, 8, 40);

    if (!circles.empty()) {
        centerOut = cv::Point(cvRound(circles[0][0]), cvRound(circles[0][1]));
        return true;
    }
    return false;
}

void getHsvRange(const cv::Mat& bgrImg, const cv::Point& center, cv::Scalar& lower, cv::Scalar& upper, int size) {
    cv::Mat hsvImg;
    cv::cvtColor(bgrImg, hsvImg, cv::COLOR_BGR2HSV);

    int x1 = std::max(center.x - size, 0);
    int y1 = std::max(center.y - size, 0);
    int x2 = std::min(center.x + size, bgrImg.cols - 1);
    int y2 = std::min(center.y + size, bgrImg.rows - 1);

    cv::Mat roi = hsvImg(cv::Rect(x1, y1, x2 - x1 + 1, y2 - y1 + 1));

    std::vector<cv::Mat> channels;
    cv::split(roi, channels);
    double hAvg = cv::mean(channels[0])[0];
    double sAvg = cv::mean(channels[1])[0];
    double vAvg = cv::mean(channels[2])[0];

    int h_margin = 10, s_margin = 60, v_margin = 60;

    lower = cv::Scalar(
        std::max(hAvg - h_margin, 0.0),
        std::max(sAvg - s_margin, 0.0),
        std::max(vAvg - v_margin, 0.0)
    );
    upper = cv::Scalar(
        std::min(hAvg + h_margin, 180.0),
        std::min(sAvg + s_margin, 255.0),
        std::min(vAvg + v_margin, 255.0)
    );
}

bool detectBall(const cv::Mat& bgrImg, const cv::Scalar& lower, const cv::Scalar& upper, cv::Point& centerOut) {
    cv::Mat hsv, mask;
    cv::cvtColor(bgrImg, hsv, cv::COLOR_BGR2HSV);
    cv::inRange(hsv, lower, upper, mask);

    cv::Mat kernel = cv::getStructuringElement(cv::MORPH_RECT, cv::Size(3, 3));
    cv::morphologyEx(mask, mask, cv::MORPH_OPEN, kernel, cv::Point(-1, -1), 2);

    std::vector<std::vector<cv::Point>> contours;
    cv::findContours(mask, contours, cv::RETR_EXTERNAL, cv::CHAIN_APPROX_SIMPLE);

    double bestScore = 0.0;
    cv::Point bestCenter;

    for (const auto& contour : contours) {
        double area = cv::contourArea(contour);
        if (area < 50) continue;

        cv::Point2f center;
        float radius;
        cv::minEnclosingCircle(contour, center, radius);

        if (radius < 10 || radius > 35) continue;

        double circleArea = CV_PI * radius * radius;
        double circularity = area / circleArea;
        if (circularity > 0.6 && circularity > bestScore) {
            bestScore = circularity;
            bestCenter = center;
        }
    }

    if (bestScore > 0.0) {
        centerOut = bestCenter;
        return true;
    }
    return false;
}
