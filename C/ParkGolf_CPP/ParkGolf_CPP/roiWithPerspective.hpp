#include "pch.h"

#pragma once

#ifdef _WIN32
#define EXPORT_API __declspec(dllexport)
#else
#define EXPORT_API
#endif

extern "C" {
    EXPORT_API int RunROIMode(const char* calibDir, const char* savePath);
}