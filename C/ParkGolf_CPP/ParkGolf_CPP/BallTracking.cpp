#include "pch.h"
#include "BallTracking.hpp"
#include "calibration.hpp"
#include "vision.hpp"
#include "utils.hpp"

#include <opencv2/opencv.hpp>
#include <iostream>
#include <vector>
#include <string>
#include <deque>

static cv::Point g_readyCenter;
static int g_readyFrame = 0;
static bool g_readyCaptured = false;
static cv::Scalar g_hsvLower, g_hsvUpper;

extern "C" int TrackingReady() {
    std::string basePath = "./";
    std::string roiFile = basePath + "roiWithPerspective.txt";
    std::string camMatFile = basePath;

    cv::Mat cameraMatrix, distCoeffs, perspectiveMatrix;
    cv::Rect roi;

    if (!loadCalibrationTxt(camMatFile, cameraMatrix, distCoeffs)) return -1;
    if (!loadRoiAndPerspective(roiFile, perspectiveMatrix, roi)) return -1;

    cv::VideoCapture cap(0);
    if (!cap.isOpened()) {
        std::cerr << "[ERROR] 카메라 열기 실패\n";
        return -1;
    }

    const double readyTolerance = 10.0;
    const int maxReadyFrames = 30;

    std::deque<cv::Point> recentPositions;
    int frameCount = 0;

    while (true) {
        cv::Mat frame, undistorted, warped;
        cap >> frame;
        if (frame.empty()) break;

        cv::undistort(frame, undistorted, cameraMatrix, distCoeffs);
        cv::warpPerspective(undistorted, warped, perspectiveMatrix, roi.size());

        frameCount++;
        cv::Mat gray = toGrayscale(warped);

        cv::Point ballCenter;
        bool found = detectBallByShape(gray, ballCenter);

        if (found) {
            recentPositions.push_back(ballCenter);
            if (recentPositions.size() > maxReadyFrames) recentPositions.pop_front();

            if (recentPositions.size() == maxReadyFrames) {
                cv::Point avgCenter = getAverageCenter(std::vector<cv::Point>(recentPositions.begin(), recentPositions.end()));
                double deviationSum = 0.0;
                for (const auto& pt : recentPositions)
                    deviationSum += calcDistance(pt, avgCenter);
                double avgDeviation = deviationSum / maxReadyFrames;

                if (avgDeviation < readyTolerance) {
                    g_readyCenter = avgCenter;
                    g_readyFrame = frameCount;
                    getHsvRange(warped, ballCenter, g_hsvLower, g_hsvUpper);
                    g_readyCaptured = true;
                    cap.release();
                    cv::destroyAllWindows();
                    return 0; // Ready
                }
            }
        }
    }

    cap.release();
    cv::destroyAllWindows();
    return -1;
}

extern "C" int TrackingShot(float* speed, char* direction, int* ball_state) {
    if (!g_readyCaptured) return -1;

    std::string basePath = "./";
    std::string roiFile = basePath + "roiWithPerspective.txt";
    std::string camMatFile = basePath;

    cv::Mat cameraMatrix, distCoeffs, perspectiveMatrix;
    cv::Rect roi;

    if (!loadCalibrationTxt(camMatFile, cameraMatrix, distCoeffs)) return -1;
    if (!loadRoiAndPerspective(roiFile, perspectiveMatrix, roi)) return -1;

    cv::VideoCapture cap(0);
    if (!cap.isOpened()) {
        std::cerr << "[ERROR] 카메라 열기 실패\n";
        return -1;
    }

    const int shotThreshold = 30;
    int frameCount = 0, shotFrame = 0, notFoundCount = 0;
    cv::Point shotCenter;

    while (true) {
        cv::Mat frame, undistorted, warped;
        cap >> frame;
        if (frame.empty()) break;

        cv::undistort(frame, undistorted, cameraMatrix, distCoeffs);
        cv::warpPerspective(undistorted, warped, perspectiveMatrix, roi.size());

        frameCount++;
        cv::Point ballCenter;
        bool found = detectBall(warped, g_hsvLower, g_hsvUpper, ballCenter);

        if (found) {
            double dist = calcDistance(ballCenter, g_readyCenter);
            if (dist > shotThreshold) {
                shotCenter = ballCenter;
                shotFrame = frameCount;
                *ball_state = 1;
                break;
            }
        }
        else {
            notFoundCount++;
            if (notFoundCount >= 3) {
                *ball_state = -1;
                break;
            }
        }
    }

    cap.release();
    cv::destroyAllWindows();

    if (*ball_state == 1) {
        int frameDiff = shotFrame - g_readyFrame;
        double timeSec = frameDiff / 30.0;
        double distPx = calcDistance(g_readyCenter, shotCenter);
        *speed = static_cast<float>(distPx / timeSec);

        double angle = calcAngleDeg(g_readyCenter, shotCenter);
        std::string dirStr = getDirectionText(angle);
        strncpy_s(direction, 32, dirStr.c_str(), _TRUNCATE);

        return 0;
    }
    else {
        *speed = 0.0f;
        strncpy_s(direction, 32, "None", _TRUNCATE);
        return -1;
    }
}
