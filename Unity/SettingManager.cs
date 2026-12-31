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

    [Header("ROI 저장 파일명")]
    public string roiSavePath = "RoiWithPerspective.txt";

    private bool isGrayscaleOn = false;
    private bool isCalibrationOn = false;
    private bool isPerspectiveTransformOn = false;

    private readonly Color32 onColor = new Color32(76, 175, 80, 255);   // 초록색 (ON)
    private readonly Color32 offColor = new Color32(200, 200, 200, 255); // 회색 (OFF)

    private List<Vector2> roiPoints = new List<Vector2>();  // ROI 좌표 4개 저장용

    void Start()
    {
        // 버튼 이벤트 등록
        saveButton.onClick.AddListener(OnClickSave);
        cancelButton.onClick.AddListener(OnClickCancel);
        grayscaleButton.onClick.AddListener(ToggleGrayscale);
        calibrationButton.onClick.AddListener(ToggleCalibration);
        perspectiveTransformButton.onClick.AddListener(TogglePerspectiveTransform);

        LoadSettings(); // PlayerPrefs 로드
    }

    // ROI 설정 스크립트에서 ROI 좌표 4개를 받아 저장
    public void SetROIPoints(List<Vector2> points)
    {
        roiPoints = new List<Vector2>(points);
    }

    // 저장 버튼 클릭 시 설정 저장 + ROI 좌표 저장
    void OnClickSave()
    {
        PlayerPrefs.SetInt("CameraIndex", cameraDropdown.value);
        PlayerPrefs.SetString("Port", portInput.text);
        PlayerPrefs.SetInt("Grayscale", isGrayscaleOn ? 1 : 0);
        PlayerPrefs.SetInt("Calibration", isCalibrationOn ? 1 : 0);
        PlayerPrefs.SetInt("PerspectiveTransform", isPerspectiveTransformOn ? 1 : 0);

        string fullPath = Path.Combine(Application.streamingAssetsPath, roiSavePath);

        if (roiPoints.Count == 4)
        {
            SavePerspectivePointsToFile(fullPath);
            Debug.Log("ROI 4점 좌표 저장 완료");
        }
        else
        {
            Debug.Log("ROI 좌표가 4개가 아님 → 저장 생략");
        }

        Debug.Log("설정 저장 완료");
    }

    // ROI 좌표를 텍스트 파일로 저장
    void SavePerspectivePointsToFile(string path)
    {
        string[] lines = new string[4];
        for (int i = 0; i < 4; i++)
        {
            lines[i] = $"{roiPoints[i].x} {roiPoints[i].y}";
        }

        File.WriteAllLines(path, lines);
        Debug.Log("ROI 저장 경로: " + path);
    }

    // 취소 버튼 클릭 시 메인 씬으로 이동
    void OnClickCancel()
    {
        Debug.Log("설정 취소 → 메인 씬 이동");
        SceneManager.LoadScene("MainScene");
    }

    // 회색 <-> 초록 토글 처리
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

    // 저장된 설정 불러오기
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
}
