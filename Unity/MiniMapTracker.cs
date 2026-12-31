using UnityEngine;
using UnityEngine.UI;

public class MiniMapTracker : MonoBehaviour
{
    public RectTransform miniMapUI;         // RawImage의 RectTransform
    public Camera miniMapCamera;

    public Transform ballTarget;            // 현재 공 Transform
    public RectTransform ballMarkerUI;      // 공 마커 (UI 아이콘)

    public Transform flagTarget;            // 현재 플래그 Transform
    public RectTransform flagMarkerUI;      // 플래그 마커 (UI 아이콘)

    void Update()
    {
        UpdateMarker(ballTarget, ballMarkerUI);
        UpdateMarker(flagTarget, flagMarkerUI);
    }

    void UpdateMarker(Transform worldTarget, RectTransform uiMarker)
    {
        if (worldTarget == null || uiMarker == null) return;

        Vector3 viewportPos = miniMapCamera.WorldToViewportPoint(worldTarget.position);
        Vector2 size = miniMapUI.sizeDelta;

        // Viewport (0~1) → UI 위치 변환
        Vector2 anchoredPos = new Vector2(
            viewportPos.x * miniMapUI.rect.width,
            viewportPos.y * miniMapUI.rect.height
        );

        anchoredPos -= miniMapUI.rect.size / 2f;
        uiMarker.anchoredPosition = anchoredPos;



    }
}
