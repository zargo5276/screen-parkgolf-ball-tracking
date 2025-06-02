#include <iostream>
#include <Windows.h>

typedef int (*RunROIModeFunc)(const char*, const char*);

int main() {
    // DLL 로드
    HMODULE dllHandle = LoadLibraryA("BallTrackingDLL.dll");
    if (!dllHandle) {
        std::cerr << "❌ DLL 로드 실패\n";
        return -1;
    }

    // 함수 포인터 얻기
    RunROIModeFunc RunROIMode = (RunROIModeFunc)GetProcAddress(dllHandle, "RunROIMode");
    if (!RunROIMode) {
        std::cerr << "❌ 함수 불러오기 실패\n";
        FreeLibrary(dllHandle);
        return -1;
    }

    // 테스트 실행
    int result = RunROIMode("calib", "WithPerspective.txt");
    std::cout << "📌 실행 결과 코드: " << result << "\n";

    FreeLibrary(dllHandle);
    return 0;
}
