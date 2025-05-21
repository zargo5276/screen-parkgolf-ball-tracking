using UnityEngine;
using System.IO;
using System.Globalization;

// 외부 텍스트 파일에서 공의 상태(정지/타격)를 읽는 컴포넌트
public class BallStateReceiver : MonoBehaviour
{
    public string filePath = "Assets/StreamingAssets/ball_status.txt"; // 상태 파일 경로

    public string currentState; // 현재 공의 상태 ("0" 또는 "1")

    public bool ReadBallStatus() // 상태 파일에서 데이터를 읽고 currentState에 저장

    {
        if (!File.Exists(filePath))
            return false;

        try
        {
            string[] data = File.ReadAllText(filePath).Split(',');
            if (data.Length < 1) return false;

            currentState = data[0].Trim(); // 0 또는 1

            return true;
        }
        catch
        {
            return false;
        }
    }

}
