#pragma once
#include <opencv2/opencv.hpp>
#include <string>

bool loadCalibrationTxt(const std::string& dir, cv::Mat& cameraMatrix, cv::Mat& distCoeffs);
bool loadRoiAndPerspective(const std::string& filePath, cv::Mat& matrix, cv::Rect& roi);
