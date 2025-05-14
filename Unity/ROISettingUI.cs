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
    public Color32 greenColor = new Color32(76, 175, 80, 255); // 설정됨(초록)
    public Color32 grayColor = new Color32(200, 200, 200, 255); // 설정 안됨(회색)

    private bool isROISet = false;
    private bool isPerspectiveTransformOn = false;

    private string roiFilePath;

    private void Start()
    {
        roiFilePath = Application.dataPath + "/RoiWithPerspective.txt";

        // ROI 설정 파일 로드
        bool success = TryLoadROIFromFile(roiFilePath);
        SetROIState(success);

        // 버튼 클릭 이벤트 등록
        newSetButton.onClick.AddListener(OnClickNewSet);
        PerspectiveTransformToggle.onClick.AddListener(TogglePerspectiveTransform);
    }

    // ROI 설정 상태를 UI에 반영
    private void SetROIState(bool isSet)
    {
        isROISet = isSet;

        roiStatusText.text = isSet ? "Configured" : "Unconfigured";
        roiStatusImage.color = isSet ? greenColor : grayColor;
    }

    // ROI 설정 파일을 읽고 상태 설정
    public bool TryLoadROIFromFile(string path)
    {
        if (!File.Exists(path))
        {
            Debug.Log("ROI 설정 파일 없음: " + path);
            return false;
        }

        string[] lines = File.ReadAllLines(path);
        if (lines.Length != 4)
        {
            Debug.LogWarning("ROI 좌표 4개가 아님");
            return false;
        }

        List<Vector2> points = new List<Vector2>();
        foreach (string line in lines)
        {
            string[] parts = line.Split(' ');
            if (parts.Length == 2 &&
                float.TryParse(parts[0], out float x) &&
                float.TryParse(parts[1], out float y))
            {
                points.Add(new Vector2(x, y));
            }
        }

        if (points.Count == 4)
        {
            // ROI 좌표가 유효하다고 판단
            SetROIState(true);
            return true;
        }

        Debug.LogWarning("ROI 좌표 파싱 실패");
        return false;
    }

    // New Set 버튼 클릭 시 ROI 상태 초기화 및 재시도
    private void OnClickNewSet()
    {
        Debug.Log("New Set 클릭됨 → ROI 초기화 및 재설정");

        SetROIState(false);

        bool reloaded = TryLoadROIFromFile(roiFilePath);
        SetROIState(reloaded);
    }

    // 투시 변환 버튼 상태 토글
    private void TogglePerspectiveTransform()
    {
        isPerspectiveTransformOn = !isPerspectiveTransformOn;

        PerspectiveTransformText.text = isPerspectiveTransformOn ? "ON" : "OFF";
        PerspectiveTransformBackground.color = isPerspectiveTransformOn ? greenColor : grayColor;
    }
}
