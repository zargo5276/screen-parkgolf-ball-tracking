using UnityEngine;
using UnityEngine.UI;

public class SettingsTabManager : MonoBehaviour
{
    [Header("Tab Buttons")]
    public Button cameraTabButton;
    public Button roiTabButton;

    [Header("Tab Panels")]
    public GameObject cameraSettingPanel;
    public GameObject roiSettingPanel;

    [Header("Tab Colors")]
    public Color activeColor = new Color32(76, 175, 80, 255);     // 활성 탭: 초록색
    public Color inactiveColor = new Color32(200, 200, 200, 255); // 비활성 탭: 회색

    private void Start()
    {
        cameraTabButton.onClick.AddListener(ShowCameraTab);
        roiTabButton.onClick.AddListener(ShowROITab);

        ShowCameraTab(); // 기본 탭: Camera
    }

    private void ShowCameraTab()
    {
        cameraSettingPanel.SetActive(true);
        roiSettingPanel.SetActive(false);

        SetTabColor(cameraTabButton, true);
        SetTabColor(roiTabButton, false);
    }

    private void ShowROITab()
    {
        cameraSettingPanel.SetActive(false);
        roiSettingPanel.SetActive(true);

        SetTabColor(cameraTabButton, false);
        SetTabColor(roiTabButton, true);
    }

    private void SetTabColor(Button button, bool isActive)
    {
        var cb = button.colors;
        cb.normalColor = isActive ? activeColor : inactiveColor;
        cb.highlightedColor = cb.normalColor;
        cb.pressedColor = cb.normalColor;
        cb.selectedColor = cb.normalColor;
        button.colors = cb;
    }
}
