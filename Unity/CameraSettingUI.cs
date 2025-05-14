using UnityEngine;
using TMPro;
using UnityEngine.UI;
using System.Collections.Generic;

public class CameraSettingUI : MonoBehaviour
{
    public TMP_Dropdown cameraDropdown;
    public TMP_InputField portValue;
    public Image checkMark;

    public Button grayscaleToggle;
    public TextMeshProUGUI grayscaleText;
    public Image grayscaleBackground;

    public Button calibrationToggle;
    public TextMeshProUGUI calibrationText;
    public Image calibrationBackground;

    private WebCamDevice[] connectedDevices;
    private bool isGrayscaleOn = true;
    private bool isCalibrationOn = false;

    private readonly Color32 onColor = new Color32(76, 175, 80, 255);     // 초록색
    private readonly Color32 offColor = new Color32(200, 200, 200, 255);  // 회색

    private void Start()
    {
        SetupCameraDropdown();

        cameraDropdown.onValueChanged.AddListener(OnCameraSelected);
        grayscaleToggle.onClick.AddListener(ToggleGrayscale);
        calibrationToggle.onClick.AddListener(ToggleCalibration);

        portValue.text = "Auto-populated";
        checkMark.color = offColor;
    }

    private void SetupCameraDropdown()
    {
        connectedDevices = WebCamTexture.devices;

        cameraDropdown.ClearOptions();
        var options = new List<string> { "InputCamera" };

        for (int i = 0; i < connectedDevices.Length; i++)
        {
            options.Add("Camera " + i);  // Camera 0, Camera 1, ...
        }

        cameraDropdown.AddOptions(options);
        cameraDropdown.value = 0; // 기본값: InputCamera
    }

    private void OnCameraSelected(int index)
    {
        if (index == 0)
        {
            portValue.text = "Auto-populated";
            checkMark.color = offColor;
        }
        else
        {
            int cameraPort = index - 1; // Camera 0 = 포트 0

            portValue.text = cameraPort.ToString();
            checkMark.color = onColor;

            string selectedCameraName = connectedDevices[cameraPort].name;
            Debug.Log($"선택된 카메라: {selectedCameraName} (포트 {cameraPort})");

            if (cameraPort >= 1)
            {
                Debug.Log("외장 카메라로 간주됨.");
                // 외장 카메라에 대한 추가 로직 작성 가능
            }
        }
    }

    private void ToggleGrayscale()
    {
        isGrayscaleOn = !isGrayscaleOn;
        grayscaleText.text = isGrayscaleOn ? "ON" : "OFF";
        grayscaleBackground.color = isGrayscaleOn ? onColor : offColor;
    }

    private void ToggleCalibration()
    {
        isCalibrationOn = !isCalibrationOn;
        calibrationText.text = isCalibrationOn ? "ON" : "OFF";
        calibrationBackground.color = isCalibrationOn ? onColor : offColor;
    }
}
