#ifdef BALLTRACKING_EXPORTS
#define DLL_API __declspec(dllexport)
#else
#define DLL_API __declspec(dllimport)
#endif

extern "C" {
    DLL_API int TrackingReady();
    DLL_API int TrackingShot(float* speed, char* direction, int* ball_state);
}
