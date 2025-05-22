using UnityEngine;
using UnityEngine.UI;

// 미니맵 UI에서 공과 깃발 표시
public class MiniMapTracker : MonoBehaviour
{
    public RectTransform miniMapUI;
    public Camera miniMapCamera;

    public Transform ballTarget; // 현재 공 Transform
    public RectTransform ballMarkerUI; // 공 마커 

    public Transform flagTarget; // 현재 깃발 Transform
    public RectTransform flagMarkerUI; // 깃발 마커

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

        uiMarker.anchoredPosition = new Vector2(
            (viewportPos.x - 0.5f) * size.x,
            (viewportPos.y - 0.5f) * size.y
        );
    }
}
