using UnityEngine;
using UnityEngine.SceneManagement;

public class MainMenu : MonoBehaviour
{
    // 시작 버튼: 골프 맵 씬 로드
    public void OnStartClicked()
    {
        SceneManager.LoadScene("ParkGolfMapScene");
    }

    // 설정 버튼: 설정 씬 로드
    public void OnSettingClicked()
    {
        SceneManager.LoadScene("SettingScene");
    }

    // 종료 버튼: 애플리케이션 종료 (에디터에서는 플레이 모드 종료)
    public void OnExitClicked()
    {
        Application.Quit();

#if UNITY_EDITOR
        UnityEditor.EditorApplication.isPlaying = false;
#endif
    }
}
