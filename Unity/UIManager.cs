using UnityEngine;
using UnityEngine.UI;
using System.Collections;
using TMPro;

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

    public void ShowStateText(string message)
    {
        StopAllCoroutines();

        stateText.fontSize = 60f;

        StartCoroutine(FadeText(message));
    }

    private IEnumerator FadeText(string message)
    {
        stateText.text = message;
        stateText.canvasRenderer.SetAlpha(0f);
        stateText.CrossFadeAlpha(1f, fadeDuration, false);

        yield return new WaitForSeconds(1.5f);

        stateText.CrossFadeAlpha(0f, fadeDuration, false);
    }
}
