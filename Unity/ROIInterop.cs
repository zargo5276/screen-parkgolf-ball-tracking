using System.Runtime.InteropServices;

public static class ROIInterop
{
    // roiWithPerspective.dll의 RunROIMode 함수 호출
    [DllImport("ParkGolf_CPP")]
    public static extern int RunROIMode(
        [MarshalAs(UnmanagedType.LPStr)] string calibDir,
        [MarshalAs(UnmanagedType.LPStr)] string savePath);
}
