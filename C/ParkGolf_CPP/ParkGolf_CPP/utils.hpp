#pragma once
#include <opencv2/opencv.hpp>
#include <string>

// RGB → Grayscale 변환 (수식 기반)
cv::Mat toGrayscale(const cv::Mat& image);

// 두 좌표 사이 거리
double calcDistance(const cv::Point& p1, const cv::Point& p2);

// 중심점 리스트의 평균 좌표
cv::Point getAverageCenter(const std::vector<cv::Point>& positions);

// 두 점 사이 각도 (deg) - y축 기준 시계 반대 방향
double calcAngleDeg(const cv::Point& p1, const cv::Point& p2);

// 각도값에 따른 방향 텍스트
std::string getDirectionText(double angle);
