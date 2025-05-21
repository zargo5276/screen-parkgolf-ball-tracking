using UnityEngine;
using UnityEngine.UI;
using System.Collections;
using TMPro;

// 게임 상태 메시지 화면에 표시
public class UIManager : MonoBehaviour
{
    public static UIManager Instance;
    public TextMeshProUGUI stateText;
    public float fadeDuration = 1f;

    private void Awake()
    {
        if (Instance == null) Instance = this;
        else Destroy(gameObject);
    }

    // 상태 메시지를 텍스트로 표시
    public void ShowStateText(string message)
    {
        StopAllCoroutines();
        StartCoroutine(FadeText(message));
    }

    // 텍스트를 페이드 인/아웃으로 표시
    private IEnumerator FadeText(string message)
    {
        stateText.text = message;
        stateText.canvasRenderer.SetAlpha(0f);
        stateText.CrossFadeAlpha(1f, fadeDuration, false);

        yield return new WaitForSeconds(1.5f);

        stateText.CrossFadeAlpha(0f, fadeDuration, false);
    }
}
