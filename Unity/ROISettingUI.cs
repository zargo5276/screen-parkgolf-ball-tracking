using UnityEngine;
using UnityEngine.UI;
using TMPro;
using System.Collections.Generic;
using System.IO;

public class ROISettingUI : MonoBehaviour
{
    [Header("UI Elements")]
    public TextMeshProUGUI roiStatusText;
    public Image roiStatusImage;
    public Button newSetButton;

    public Button PerspectiveTransformToggle;
    public TextMeshProUGUI PerspectiveTransformText;
    public Image PerspectiveTransformBackground;

    [Header("Color Settings")]
    public Color32 greenColor = new Color32(76, 175, 80, 255);  // 설정됨(초록)
    public Color32 grayColor = new Color32(200, 200, 200, 255); // 설정 안됨(회색)

    private bool isROISet = false;
    private bool isPerspectiveTransformOn = false;

    private string roiFilePath;
    public List<Vector2> roiPoints = new List<Vector2>(); // ROI 좌표 4개 저장

    private void Start()
    {
        // 수정된 경로: Assets/Plugins/x86_64/camSetResult/roiWithPerspective.txt
        roiFilePath = Path.Combine(Application.dataPath, "Plugins/x86_64/camSetResult/roiWithPerspective.txt");

        bool success = TryLoadROIFromFile(roiFilePath);
        SetROIState(success);

        newSetButton.onClick.AddListener(OnClickNewSet);
        PerspectiveTransformToggle.onClick.AddListener(OnClickPerspectiveTransform);
    }

    private void SetROIState(bool isSet)
    {
        isROISet = isSet;

        roiStatusText.text = isSet ? "Configured" : "Unconfigured";
        roiStatusImage.color = isSet ? greenColor : grayColor;
    }

    public bool TryLoadROIFromFile(string path)
    {
        if (!File.Exists(path))
        {
            Debug.LogWarning("ROI 설정 파일 없음: " + path);
            return false;
        }

        string[] lines = File.ReadAllLines(path);
        if (lines.Length != 4)
        {
            Debug.LogWarning("ROI 좌표 라인 수 오류 (4개가 아님)");
            return false;
        }

        roiPoints.Clear();

        foreach (string line in lines)
        {
            string[] parts = line.Split(' ');
            if (parts.Length == 2 &&
                float.TryParse(parts[0], out float x) &&
                float.TryParse(parts[1], out float y))
            {
                roiPoints.Add(new Vector2(x, y));
            }
            else
            {
                Debug.LogWarning("ROI 좌표 파싱 실패: " + line);
                return false;
            }
        }

        if (roiPoints.Count == 4)
        {
            Debug.Log("ROI 좌표 4개 로드 완료");
            return true;
        }

        return false;
    }

    private void OnClickNewSet()
    {
        Debug.Log("New Set 클릭됨 → ROI 초기화 및 재로드");
        SetROIState(false);

        bool reloaded = TryLoadROIFromFile(roiFilePath);
        SetROIState(reloaded);
    }

    private void OnClickPerspectiveTransform()
    {
        Debug.Log("PerspectiveTransform 버튼 클릭됨 - ROI DLL 실행");

        // 수정된 경로
        string calibPath = Path.Combine(Application.dataPath, "Plugins/x86_64/camSetResult"); // camera_matrix.txt, dist_coeffs.txt
        string savePath = roiFilePath; // roiWithPerspective.txt 저장 경로

        int result = ROIInterop.RunROIMode(calibPath, savePath);

        if (result == 0)
        {
            isPerspectiveTransformOn = true;
            PerspectiveTransformText.text = "ON";
            PerspectiveTransformBackground.color = greenColor;
            Debug.Log("✅ ROI 설정 성공 (DLL)");

            bool success = TryLoadROIFromFile(roiFilePath);
            SetROIState(success);
        }
        else
        {
            isPerspectiveTransformOn = false;
            PerspectiveTransformText.text = "OFF";
            PerspectiveTransformBackground.color = grayColor;
            Debug.LogWarning("❌ ROI 설정 실패 (DLL)");
        }
    }

    public List<Vector2> GetCurrentROI()
    {
        return roiPoints;
    }

    public bool IsPerspectiveTransformEnabled()
    {
        return isPerspectiveTransformOn;
    }
}
