using UnityEngine;
using UnityEngine.SceneManagement;
using TMPro;
using UnityEngine.UI;
using System.IO;
using System.Collections.Generic;

public class SettingsManager : MonoBehaviour
{
    [Header("Camera Settings")]
    public TMP_Dropdown cameraDropdown;
    public TMP_InputField portInput;

    [Header("Grayscale")]
    public Button grayscaleButton;
    public TextMeshProUGUI grayscaleText;
    public Image grayscaleBackground;

    [Header("Calibration")]
    public Button calibrationButton;
    public TextMeshProUGUI calibrationText;
    public Image calibrationBackground;

    [Header("Perspective Transform")]
    public Button perspectiveTransformButton;
    public TextMeshProUGUI perspectiveTransformText;
    public Image perspectiveTransformBackground;

    [Header("Buttons")]
    public Button saveButton;
    public Button cancelButton;

    [Header("ROI")]
    public string roiSavePath = "roiWithPerspective.txt";

    // 내부 상태 변수
    private bool isGrayscaleOn = false;
    private bool isCalibrationOn = false;
    private bool isPerspectiveTransformOn = false;

    private readonly Color32 onColor = new Color32(76, 175, 80, 255);   // 초록색 (ON)
    private readonly Color32 offColor = new Color32(200, 200, 200, 255); // 회색 (OFF)

    // 저장할 ROI 4점 좌표
    private List<Vector2> roiPoints = new List<Vector2>();

    void Start()
    {
        // 버튼 이벤트 등록
        saveButton.onClick.AddListener(OnClickSave);
        cancelButton.onClick.AddListener(OnClickCancel);
        grayscaleButton.onClick.AddListener(ToggleGrayscale);
        calibrationButton.onClick.AddListener(ToggleCalibration);
        perspectiveTransformButton.onClick.AddListener(TogglePerspectiveTransform);

        // 기존 저장된 설정 로드
        LoadSettings();
    }

    // 외부에서 ROI 좌표 4개를 전달받아 저장
    public void SetROIPoints(List<Vector2> points)
    {
        roiPoints = new List<Vector2>(points);
    }

    // 설정 저장 버튼 클릭 시 실행
    void OnClickSave()
    {
        // 기본 설정 저장
        PlayerPrefs.SetInt("CameraIndex", cameraDropdown.value);
        PlayerPrefs.SetString("Port", portInput.text);
        PlayerPrefs.SetInt("Grayscale", isGrayscaleOn ? 1 : 0);
        PlayerPrefs.SetInt("Calibration", isCalibrationOn ? 1 : 0);
        PlayerPrefs.SetInt("PerspectiveTransform", isPerspectiveTransformOn ? 1 : 0);

        // ROI 좌표 4개가 설정된 경우 저장
        string fullPath = Path.Combine(Application.dataPath, roiSavePath);
        if (roiPoints.Count == 4)
        {
            SavePerspectivePointsToFile(fullPath);
            Debug.Log("ROI 4점 좌표 저장됨.");
        }
        else
        {
            Debug.Log("ROI가 설정되지 않아 저장하지 않음.");
        }

        Debug.Log("설정 저장 완료");
    }

    // ROI 좌표 4개를 텍스트 파일로 저장
    void SavePerspectivePointsToFile(string path)
    {
        string[] lines = new string[4];
        for (int i = 0; i < 4; i++)
        {
            lines[i] = $"{roiPoints[i].x} {roiPoints[i].y}";
        }

        File.WriteAllLines(path, lines);
        Debug.Log("ROI 저장됨: " + path);
    }

    // 설정 취소 시 MainScene으로 복귀
    void OnClickCancel()
    {
        Debug.Log("설정 취소 → MainScene으로 이동");
        SceneManager.LoadScene("MainScene");
    }

    // 저장된 설정을 불러와 UI에 반영
    void LoadSettings()
    {
        cameraDropdown.value = PlayerPrefs.GetInt("CameraIndex", 0);
        portInput.text = PlayerPrefs.GetString("Port", "Auto-populated");

        isGrayscaleOn = PlayerPrefs.GetInt("Grayscale", 0) == 1;
        grayscaleText.text = isGrayscaleOn ? "ON" : "OFF";
        grayscaleBackground.color = isGrayscaleOn ? onColor : offColor;

        isCalibrationOn = PlayerPrefs.GetInt("Calibration", 0) == 1;
        calibrationText.text = isCalibrationOn ? "ON" : "OFF";
        calibrationBackground.color = isCalibrationOn ? onColor : offColor;

        isPerspectiveTransformOn = PlayerPrefs.GetInt("PerspectiveTransform", 0) == 1;
        perspectiveTransformText.text = isPerspectiveTransformOn ? "ON" : "OFF";
        perspectiveTransformBackground.color = isPerspectiveTransformOn ? onColor : offColor;
    }

    // 아래 세 토글 함수는 UI 상태만 변경합니다
    void ToggleGrayscale()
    {
        isGrayscaleOn = !isGrayscaleOn;
        grayscaleText.text = isGrayscaleOn ? "ON" : "OFF";
        grayscaleBackground.color = isGrayscaleOn ? onColor : offColor;
    }

    void ToggleCalibration()
    {
        isCalibrationOn = !isCalibrationOn;
        calibrationText.text = isCalibrationOn ? "ON" : "OFF";
        calibrationBackground.color = isCalibrationOn ? onColor : offColor;
    }

    void TogglePerspectiveTransform()
    {
        isPerspectiveTransformOn = !isPerspectiveTransformOn;
        perspectiveTransformText.text = isPerspectiveTransformOn ? "ON" : "OFF";
        perspectiveTransformBackground.color = isPerspectiveTransformOn ? onColor : offColor;
    }
}
