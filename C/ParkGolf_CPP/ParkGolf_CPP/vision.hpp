#pragma once
#include <opencv2/opencv.hpp>

// 원형 기반 공 탐지 (Grayscale 이미지 입력)
bool detectBallByShape(const cv::Mat& grayImg, cv::Point& centerOut);

// HSV 범위 추출 (입력: BGR 이미지, 중심 좌표)
void getHsvRange(const cv::Mat& bgrImg, const cv::Point& center, cv::Scalar& lower, cv::Scalar& upper, int size = 10);

// HSV 기반 공 탐지
bool detectBall(const cv::Mat& bgrImg, const cv::Scalar& lower, const cv::Scalar& upper, cv::Point& centerOut);
